"""
Core executable primitives for Self-Contained Scientific Knowledge Objects (SKOs):
- Content-addressed SHA-256 storage & canonical serialization
- Optimal inline-vs-fetch reference planner (minimising fetch hops while retaining 100% identity hashes)
- Append-only Merkle Transparency Log (timestamped prospective proof of existence)
- Dual references: pinned cryptographic hash + typed inheritance edges (`refines`, `invalidates`, `contradicts`)
- Deterministic `unroll()` and provenance/anchor-checked `merge()` with 4-quadrant open-world conflict detection
- Anti-sycophantic Audience-of-1 residual compiler
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Set, Tuple


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)


def sha256_hex(payload: Any) -> str:
    if isinstance(payload, bytes):
        raw = payload
    elif isinstance(payload, str):
        raw = payload.encode("utf-8")
    else:
        raw = canonical_json(payload).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


# ---------------------------------------------------------------------------
# 1. Optimal Reference Count Engine (Fetch-References vs Identity-References)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class DependencySpec:
    name: str
    kind: str  # e.g. 'protocol', 'code', 'anchors', 'external_dataset'
    size_bytes: int
    deref_cost: float  # verification/alignment cost per reader (gamma_j)
    rot_prob: float  # link-rot or silent-drift probability (p_j)
    identity_hash: str


@dataclass(frozen=True)
class ReferencePlan:
    inlined: List[DependencySpec]
    fetch_refs: List[DependencySpec]
    identity_refs: List[str]  # ALWAYS 100% of dependencies (32 bytes each)
    total_cost: float
    inlined_bytes: int
    overhead_fraction: float
    survival_prob: float


def plan_optimal_references(
    primary_data_bytes: int,
    deps: List[DependencySpec],
    store_cost_per_byte: float,
    failure_loss: float,
    force_fetch_count: Optional[int] = None,
) -> ReferencePlan:
    """
    Compute either the threshold-optimal reference plan (when force_fetch_count is None)
    or a constrained plan keeping the `force_fetch_count` largest dependencies as external
    fetch-references, so we can sweep k = 0..len(deps) empirically.
    """
    if force_fetch_count is None:
        inlined: List[DependencySpec] = []
        fetch_refs: List[DependencySpec] = []
        for d in deps:
            inline_c = store_cost_per_byte * d.size_bytes
            fetch_c = d.deref_cost + failure_loss * d.rot_prob
            if fetch_c < inline_c:
                fetch_refs.append(d)
            else:
                inlined.append(d)
    else:
        # Sort descending by size; largest k kept as fetch-refs, rest inlined
        ordered = sorted(deps, key=lambda d: d.size_bytes, reverse=True)
        fetch_refs = ordered[:force_fetch_count]
        inlined = ordered[force_fetch_count:]

    inlined_bytes = sum(d.size_bytes for d in inlined)
    # 32 bytes per identity hash for ALL dependencies
    id_hash_bytes = 32 * len(deps)
    total_cost = (
        store_cost_per_byte * (inlined_bytes + id_hash_bytes)
        + sum(d.deref_cost + failure_loss * d.rot_prob for d in fetch_refs)
    )
    survival = 1.0
    for d in fetch_refs:
        survival *= (1.0 - d.rot_prob)
    overhead_frac = (inlined_bytes + id_hash_bytes) / max(1, primary_data_bytes)
    return ReferencePlan(
        inlined=inlined,
        fetch_refs=fetch_refs,
        identity_refs=[d.identity_hash for d in deps],
        total_cost=total_cost,
        inlined_bytes=inlined_bytes,
        overhead_fraction=overhead_frac,
        survival_prob=survival,
    )


# ---------------------------------------------------------------------------
# 2. Append-Only Merkle Transparency Log (Prospective Timestamps, No Tokens)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class LogEntry:
    index: int
    timestamp: int
    object_hash: str
    entry_type: str  # 'evidence_atom', 'derivation', 'edge', 'prediction'
    signer: str


class MerkleTransparencyLog:
    """Append-only cryptographic transparency log proving existence before test time."""

    def __init__(self) -> None:
        self.entries: List[LogEntry] = []

    def append(self, object_hash: str, entry_type: str, signer: str, timestamp: int) -> LogEntry:
        if self.entries and timestamp < self.entries[-1].timestamp:
            raise ValueError("Transparency log timestamps must be non-decreasing")
        entry = LogEntry(
            index=len(self.entries),
            timestamp=timestamp,
            object_hash=object_hash,
            entry_type=entry_type,
            signer=signer,
        )
        self.entries.append(entry)
        return entry

    def merkle_root(self) -> str:
        if not self.entries:
            return sha256_hex("EMPTY_LOG")
        layer = [sha256_hex(e.__dict__) for e in self.entries]
        while len(layer) > 1:
            nxt: List[str] = []
            for i in range(0, len(layer), 2):
                left = layer[i]
                right = layer[i + 1] if i + 1 < len(layer) else left
                nxt.append(sha256_hex(left + right))
            layer = nxt
        return layer[0]

    def timestamp_of(self, object_hash: str) -> Optional[int]:
        for e in self.entries:
            if e.object_hash == object_hash:
                return e.timestamp
        return None

    def verify_prospective(self, prediction_hash: str, test_atom_hash: str) -> bool:
        t_pred = self.timestamp_of(prediction_hash)
        t_test = self.timestamp_of(test_atom_hash)
        return t_pred is not None and t_test is not None and t_pred < t_test


# ---------------------------------------------------------------------------
# 3. Immutable Knowledge Object + Typed Inheritance DAG
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ProvenanceIDs:
    lab_id: str
    construct_id: str  # e.g. 'DBD_only' vs 'Full_length'
    input_library_id: str  # detects F08/F17 shared library
    reagent_lot_id: str  # enables F40 lot-level invalidation
    protocol_hash: str  # identity hash of inlined protocol
    assay_type: str  # 'HT-SELEX', 'DMS', etc.


@dataclass(frozen=True)
class KnowledgeObject:
    """
    Immutable, content-addressed Scientific Knowledge Object:
    - Primary evidence sits unencrypted/open at the core (never hidden behind code)
    - Methods, anchors, and matched-null specs are inlined below s*
    - 100% of shared entity identity hashes are preserved in `provenance`
    """
    object_id: str
    estimand: str
    timestamp: int
    provenance: ProvenanceIDs
    inlined_methods: Dict[str, Any]
    anchor_measurements: Dict[str, float]  # shared physical calibration anchors
    anchor_truth_scale: Dict[str, float]   # known reference anchor values (if available)
    raw_observations: Dict[str, Any]       # primary data (~90% of object)
    derived_summary: Dict[str, Any]        # deterministic derivation + uncertainty
    reproducibility_ceiling: float         # P2 nuisance-varied sigma_rep
    parent_hashes: Tuple[str, ...] = ()

    @staticmethod
    def create(
        estimand: str,
        timestamp: int,
        provenance: ProvenanceIDs,
        inlined_methods: Dict[str, Any],
        anchor_measurements: Dict[str, float],
        anchor_truth_scale: Dict[str, float],
        raw_observations: Dict[str, Any],
        derived_summary: Dict[str, Any],
        reproducibility_ceiling: float,
        parent_hashes: Tuple[str, ...] = (),
    ) -> "KnowledgeObject":
        body = {
            "estimand": estimand,
            "timestamp": timestamp,
            "provenance": provenance.__dict__,
            "inlined_methods": inlined_methods,
            "anchor_measurements": anchor_measurements,
            "anchor_truth_scale": anchor_truth_scale,
            "raw_observations": raw_observations,
            "derived_summary": derived_summary,
            "reproducibility_ceiling": reproducibility_ceiling,
            "parent_hashes": list(parent_hashes),
        }
        oid = sha256_hex(body)
        return KnowledgeObject(
            object_id=oid,
            estimand=estimand,
            timestamp=timestamp,
            provenance=provenance,
            inlined_methods=inlined_methods,
            anchor_measurements=anchor_measurements,
            anchor_truth_scale=anchor_truth_scale,
            raw_observations=raw_observations,
            derived_summary=derived_summary,
            reproducibility_ceiling=reproducibility_ceiling,
            parent_hashes=parent_hashes,
        )


@dataclass(frozen=True)
class InheritanceEdge:
    edge_id: str
    edge_type: str  # 'refines', 'invalidates', 'contradicts', 'composes'
    source_hash: str
    target_hash: str  # can also target a reagent_lot_id or protocol_hash!
    reason: str
    timestamp: int


class EpistemicDAG:
    """
    Append-only immutable DAG with dual references:
    - Nodes are never mutated or deleted (preserves full calibration history).
    - Typed edges propagate invalidation and track conflicts without a central oracle.
    """

    def __init__(self) -> None:
        self.objects: Dict[str, KnowledgeObject] = {}
        self.edges: List[InheritanceEdge] = []
        self.log = MerkleTransparencyLog()

    def publish(self, obj: KnowledgeObject) -> str:
        self.objects[obj.object_id] = obj
        self.log.append(obj.object_id, "evidence_atom", obj.provenance.lab_id, obj.timestamp)
        return obj.object_id

    def add_edge(
        self,
        edge_type: str,
        source_hash: str,
        target_hash: str,
        reason: str,
        timestamp: int,
        signer: str = "auditor",
    ) -> InheritanceEdge:
        eid = sha256_hex({
            "edge_type": edge_type,
            "source_hash": source_hash,
            "target_hash": target_hash,
            "reason": reason,
            "timestamp": timestamp,
        })
        edge = InheritanceEdge(
            edge_id=eid,
            edge_type=edge_type,
            source_hash=source_hash,
            target_hash=target_hash,
            reason=reason,
            timestamp=timestamp,
        )
        self.edges.append(edge)
        self.log.append(eid, "edge", signer, timestamp)
        return edge

    def invalidated_targets(self) -> Set[str]:
        return {e.target_hash for e in self.edges if e.edge_type == "invalidates"}

    def is_tainted(self, object_id: str) -> Tuple[bool, List[str]]:
        """
        Transitively check whether `object_id`, any of its identity references
        (reagent lot, protocol, input library), or any upstream parent hash has
        been invalidated.
        """
        bad = self.invalidated_targets()
        reasons: List[str] = []
        visited: Set[str] = set()
        stack = [object_id]
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            if cur in bad:
                reasons.append(f"direct_invalidation:{cur[:8]}")
            obj = self.objects.get(cur)
            if obj is None:
                continue
            for tag_name, tag_val in [
                ("reagent_lot", obj.provenance.reagent_lot_id),
                ("protocol", obj.provenance.protocol_hash),
                ("input_library", obj.provenance.input_library_id),
            ]:
                if tag_val in bad:
                    reasons.append(f"{tag_name}_invalidated:{tag_val}")
            for p in obj.parent_hashes:
                stack.append(p)
        return (len(reasons) > 0, reasons)

    def unroll(self, object_id: str) -> Dict[str, Any]:
        """Deterministically unroll an object back to its raw observations, methods, and taint status."""
        obj = self.objects[object_id]
        tainted, taint_reasons = self.is_tainted(object_id)
        return {
            "object_id": obj.object_id,
            "timestamp": obj.timestamp,
            "estimand": obj.estimand,
            "provenance": obj.provenance.__dict__,
            "inlined_methods": obj.inlined_methods,
            "tainted": tainted,
            "taint_reasons": taint_reasons,
            "n_anchors": len(obj.anchor_measurements),
            "n_raw_entries": len(obj.raw_observations),
            "parents": [self.unroll(p) for p in obj.parent_hashes if p in self.objects],
        }

    def resolve_active_objects(self, estimand: str) -> List[KnowledgeObject]:
        """Policy-resolved inheritance: return all non-tainted objects for `estimand`."""
        active: List[KnowledgeObject] = []
        for oid, obj in self.objects.items():
            if obj.estimand != estimand:
                continue
            tainted, _ = self.is_tainted(oid)
            if not tainted:
                active.append(obj)
        return active


# ---------------------------------------------------------------------------
# 4. Provenance- & Anchor-Checked Merge + 4-Quadrant Open-World Diagnostic
# ---------------------------------------------------------------------------

def fit_affine_calibration(
    obs_anchors: Dict[str, float],
    ref_anchors: Dict[str, float],
) -> Optional[Tuple[float, float, float]]:
    """
    Fit `ref = a * obs + b` on shared physical anchors via OLS.
    Returns `(a, b, rms_residual)` or `None` if fewer than 2 shared anchors exist.
    """
    keys = sorted(set(obs_anchors.keys()) & set(ref_anchors.keys()))
    if len(keys) < 2:
        return None
    xs = [obs_anchors[k] for k in keys]
    ys = [ref_anchors[k] for k in keys]
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx < 1e-12:
        return None
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    a = sxy / sxx
    b = my - a * mx
    resid = math.sqrt(sum((a * x + b - y) ** 2 for x, y in zip(xs, ys)) / len(keys))
    return (a, b, resid)


@dataclass
class MergeReport:
    status: str  # 'merged_calibrated', 'split_context', 'refused_unanchored', 'refused_tainted'
    quadrant: str  # 'H_agree', 'H_split', 'H_1_or_2_biased', 'H_uncalibratable'
    shared_dependence_warnings: List[str]
    effective_independent_labs: float
    calibration_params: Dict[str, Tuple[float, float]]
    context_groups: Dict[str, List[str]]  # construct_id -> list of object_ids


def check_and_plan_merge(
    dag: EpistemicDAG,
    object_ids: List[str],
    conflict_z_threshold: float = 2.5,
) -> MergeReport:
    """
    Provenance-checked, anchor-calibrated merge planner with 4-quadrant open-world detection:
    1. Rejects tainted objects (automatic invalidation propagation).
    2. Checks cryptographic identity_refs for shared input libraries / reagent lots (F08/F17).
    3. Verifies shared physical calibration anchors (P7) before pooling scales.
    4. Detects construct/context mismatches or residual discrepancies beyond reproducibility
       ceiling and emits `H_split` rather than silently averaging incompatible contexts (F24).
    """
    valid_objs: List[KnowledgeObject] = []
    for oid in object_ids:
        tainted, _ = dag.is_tainted(oid)
        if not tainted:
            valid_objs.append(dag.objects[oid])

    if not valid_objs:
        return MergeReport(
            status="refused_tainted",
            quadrant="H_1_or_2_biased",
            shared_dependence_warnings=["all_objects_tainted"],
            effective_independent_labs=0.0,
            calibration_params={},
            context_groups={},
        )

    # 1. Dependence / leakage check via identity-references (F08, F13, F17)
    dep_warnings: List[str] = []
    seen_libs: Dict[str, List[str]] = {}
    seen_lots: Dict[str, List[str]] = {}
    for obj in valid_objs:
        seen_libs.setdefault(obj.provenance.input_library_id, []).append(obj.object_id[:8])
        seen_lots.setdefault(obj.provenance.reagent_lot_id, []).append(obj.object_id[:8])
    for lib_id, oids in seen_libs.items():
        if len(oids) > 1:
            dep_warnings.append(f"shared_input_library:{lib_id}({','.join(oids)})")
    for lot_id, oids in seen_lots.items():
        if len(oids) > 1:
            dep_warnings.append(f"shared_reagent_lot:{lot_id}({','.join(oids)})")

    # Effective independent labs discounted by shared input libraries
    eff_labs = float(len(seen_libs))

    # 2. Calibration check via shared physical anchors (P7)
    cal_params: Dict[str, Tuple[float, float]] = {}
    for obj in valid_objs:
        fit = fit_affine_calibration(obj.anchor_measurements, obj.anchor_truth_scale)
        if fit is None:
            return MergeReport(
                status="refused_unanchored",
                quadrant="H_uncalibratable",
                shared_dependence_warnings=dep_warnings,
                effective_independent_labs=eff_labs,
                calibration_params=cal_params,
                context_groups={},
            )
        cal_params[obj.object_id] = (fit[0], fit[1])

    # 3. Context / construct stratification + residual conflict check (4-quadrant open-world)
    context_groups: Dict[str, List[str]] = {}
    for obj in valid_objs:
        context_groups.setdefault(obj.provenance.construct_id, []).append(obj.object_id)

    if len(context_groups) > 1:
        # Check whether calibrated scores across contexts actually diverge beyond reproducibility ceiling
        group_names = list(context_groups.keys())
        o1 = dag.objects[context_groups[group_names[0]][0]]
        o2 = dag.objects[context_groups[group_names[1]][0]]
        a1, b1 = cal_params[o1.object_id]
        a2, b2 = cal_params[o2.object_id]
        s1 = o1.derived_summary.get("calibrated_scores", {})
        s2 = o2.derived_summary.get("calibrated_scores", {})
        common = set(s1.keys()) & set(s2.keys())
        if common:
            diffs = [abs((a1 * s1[k] + b1) - (a2 * s2[k] + b2)) for k in common]
            max_z = max(diffs) / max(1e-6, math.sqrt(o1.reproducibility_ceiling**2 + o2.reproducibility_ceiling**2))
            if max_z >= conflict_z_threshold:
                return MergeReport(
                    status="split_context",
                    quadrant="H_split",
                    shared_dependence_warnings=dep_warnings,
                    effective_independent_labs=eff_labs,
                    calibration_params=cal_params,
                    context_groups=context_groups,
                )

    return MergeReport(
        status="merged_calibrated",
        quadrant="H_agree",
        shared_dependence_warnings=dep_warnings,
        effective_independent_labs=eff_labs,
        calibration_params=cal_params,
        context_groups=context_groups,
    )


# ---------------------------------------------------------------------------
# 5. Audience-of-1 Residual Compiler vs Static 1-to-N Broadcast vs Sycophancy
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CompiledStatement:
    item_id: str
    value: float
    uncertainty: float
    expected_regret_reduction: float
    source_object_hash: str  # cryptographic anchor for unroll()


def compile_audience_of_one(
    evidence_means: Dict[str, float],
    evidence_stds: Dict[str, float],
    source_hash: str,
    reader_prior_means: Dict[str, float],
    regret_fn: Callable[[str, float, float, float], float],
    attention_budget: int,
    mode: str = "residual",  # 'residual' (optimal), 'sycophantic', 'broadcast'
) -> List[CompiledStatement]:
    """
    Compile an attention-bounded view of length `attention_budget`:
    - `residual`: ranks items by expected decision regret reduction relative to `reader_prior_means`
      (anti-sycophantic: spends attention budget strictly on high-value surprises).
    - `sycophantic`: ranks items by closest agreement with `reader_prior_means` (confirmation bias F30).
    - `broadcast`: ranks items by raw global effect magnitude ignoring the reader's prior and loss.
    """
    scored: List[Tuple[float, CompiledStatement]] = []
    for k, mu in evidence_means.items():
        sd = evidence_stds[k]
        prior_mu = reader_prior_means.get(k, 0.0)
        gain = regret_fn(k, prior_mu, mu, sd)
        stmt = CompiledStatement(
            item_id=k,
            value=mu,
            uncertainty=sd,
            expected_regret_reduction=gain,
            source_object_hash=source_hash,
        )
        if mode == "residual":
            score = gain
        elif mode == "sycophantic":
            score = -abs(mu - prior_mu)
        elif mode == "broadcast":
            score = abs(mu)
        else:
            raise ValueError(f"Unknown compiler mode: {mode}")
        scored.append((score, stmt))

    scored.sort(key=lambda t: t[0], reverse=True)
    return [stmt for _, stmt in scored[:attention_budget]]
