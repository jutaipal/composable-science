"""
sko_core.py — Executable Core Engine for Distributed / Composable Science
=========================================================================

Implements the inverted 4-layer Scientific Knowledge Object (SKO) protocol:
  - Content-addressed SHA-256 hashing (canonical JSON)
  - Optimal fetch-reference vs. identity-reference planner (T1: k_fetch*)
  - Append-only Merkle Transparency Log with inclusion proof verification
  - Immutable Evidence Atoms + Dual-Reference DAG (`refines`, `invalidates`,
    `contradicts`/`H_split`) with transitive taint propagation and `unroll()`
  - Provenance- & anchor-checked `merge()` with:
      * Shared-provenance identity-hash dependence detection (F08/F17)
      * Physical calibration anchor alignment (P7) + zero-oracle silent
        contamination detection (slope <= 0 or high anchor RMS)
      * 4-quadrant open-world context split detection (`H_split` against P2)
      * Low-power dropout separation (`F23`)
  - Audience-of-1 residual compiler (`broadcast`, `sycophantic`,
    `anti_sycophantic`) with cryptographic provenance bindings
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np


# ---------------------------------------------------------------------------
# 1. Canonical Content Addressing (SHA-256)
# ---------------------------------------------------------------------------

def canonical_json(obj: Any) -> bytes:
    """Deterministic UTF-8 JSON serialization for cryptographic hashing."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def content_hash(obj: Any) -> str:
    """Return 64-char hex SHA-256 content address of any JSON-serializable object."""
    return hashlib.sha256(canonical_json(obj)).hexdigest()


def hash_pair(left_hex: str, right_hex: str) -> str:
    return hashlib.sha256((left_hex + right_hex).encode("ascii")).hexdigest()


# ---------------------------------------------------------------------------
# 2. Optimal Reference Count Planner (Theorem T1)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Dependency:
    name: str
    size_bytes: int
    deref_cost: float
    fail_prob: float
    fail_loss: float
    identity_hash: str = ""

    def __post_init__(self):
        if not self.identity_hash:
            object.__setattr__(self, "identity_hash", content_hash({"dep": self.name, "bytes": self.size_bytes}))


def plan_references(
    primary_bytes: int,
    dependencies: Sequence[Dependency],
    c_store_per_byte: float,
) -> Dict[str, Any]:
    """Compute exact optimal inline-vs-fetch partition (T1) and compare against
    all-fetch (k = d) and all-inline (k = 0) baselines."""
    inlined: List[str] = []
    fetched: List[str] = []
    opt_cost = 0.0
    all_fetch_cost = 0.0
    all_inline_cost = 0.0
    opt_survival = 1.0
    all_fetch_survival = 1.0
    inlined_bytes = 0

    for dep in dependencies:
        cost_inline = c_store_per_byte * dep.size_bytes
        cost_fetch = dep.deref_cost + dep.fail_loss * dep.fail_prob
        all_inline_cost += cost_inline
        all_fetch_cost += cost_fetch
        all_fetch_survival *= (1.0 - dep.fail_prob)
        if cost_inline < cost_fetch:
            inlined.append(dep.name)
            inlined_bytes += dep.size_bytes
            opt_cost += cost_inline
        else:
            fetched.append(dep.name)
            opt_cost += cost_fetch
            opt_survival *= (1.0 - dep.fail_prob)

    return {
        "primary_bytes": primary_bytes,
        "n_deps": len(dependencies),
        "k_fetch_star": len(fetched),
        "n_inlined": len(inlined),
        "inlined_names": inlined,
        "fetched_names": fetched,
        "inlined_bytes": inlined_bytes,
        "overhead_pct": 100.0 * inlined_bytes / max(1, primary_bytes),
        "identity_refs_retained": len(dependencies),  # always 100% (32 bytes each)
        "identity_refs_bytes": 32 * len(dependencies),
        "cost_optimal": opt_cost,
        "cost_all_fetch": all_fetch_cost,
        "cost_all_inline": all_inline_cost,
        "survival_optimal": opt_survival,
        "survival_all_fetch": all_fetch_survival,
        "survival_all_inline": 1.0,
    }


def optimal_multi_lab_allocation(
    alpha: float, beta: float, tau2: float, sigma2: float, budget: float
) -> Dict[str, float]:
    """Closed-form Cochran / T6d optimal number of labs M* and per-lab width w_lab*."""
    w_star = math.sqrt((alpha / beta) * (sigma2 / tau2))
    m_star = budget / (alpha + beta * w_star)
    b_star = m_star * w_star
    mse_opt = tau2 / m_star + sigma2 / b_star
    # Best integer M in [1, floor(budget/alpha) - 1]
    max_m = max(1, int(budget // alpha))
    best_int_m = 1
    best_int_mse = float("inf")
    for m in range(1, max_m + 1):
        b = (budget - alpha * m) / beta
        if b <= 0:
            continue
        mse = tau2 / m + sigma2 / b
        if mse < best_int_mse:
            best_int_mse = mse
            best_int_m = m
    b_single = max(1e-9, (budget - alpha) / beta)
    mse_single = tau2 + sigma2 / b_single
    return {
        "w_lab_star": w_star,
        "M_star_continuous": m_star,
        "B_star_continuous": b_star,
        "mse_continuous": mse_opt,
        "M_star_integer": float(best_int_m),
        "mse_integer": best_int_mse,
        "mse_single_lab": mse_single,
        "improvement_vs_single_lab": mse_single / best_int_mse,
    }


# ---------------------------------------------------------------------------
# 3. Append-Only Merkle Transparency Log (RFC 6962-style, no blockchain)
# ---------------------------------------------------------------------------

class MerkleTransparencyLog:
    """Cryptographic append-only transparency log for prospective timestamping
    and tamper-evident commitment of Evidence Atoms and pre-registrations."""

    def __init__(self) -> None:
        self.entries: List[Dict[str, Any]] = []
        self.leaves: List[str] = []

    def append(self, object_hash: str, timestamp_utc: str, kind: str = "evidence_atom") -> int:
        idx = len(self.entries)
        leaf_payload = {"index": idx, "object_hash": object_hash, "timestamp_utc": timestamp_utc, "kind": kind}
        leaf_h = content_hash(leaf_payload)
        self.entries.append(leaf_payload)
        self.leaves.append(leaf_h)
        return idx

    def root(self) -> str:
        if not self.leaves:
            return content_hash({"empty_log": True})
        level = list(self.leaves)
        while len(level) > 1:
            nxt: List[str] = []
            for i in range(0, len(level), 2):
                left = level[i]
                right = level[i + 1] if i + 1 < len(level) else left
                nxt.append(hash_pair(left, right))
            level = nxt
        return level[0]

    def inclusion_proof(self, index: int) -> List[Tuple[str, str]]:
        """Return list of (direction, sibling_hash) from leaf `index` to root."""
        if index < 0 or index >= len(self.leaves):
            raise IndexError(f"Log index {index} out of bounds")
        proof: List[Tuple[str, str]] = []
        level = list(self.leaves)
        idx = index
        while len(level) > 1:
            if idx % 2 == 0:
                sib = level[idx + 1] if idx + 1 < len(level) else level[idx]
                proof.append(("R", sib))
            else:
                sib = level[idx - 1]
                proof.append(("L", sib))
            nxt: List[str] = []
            for i in range(0, len(level), 2):
                left = level[i]
                right = level[i + 1] if i + 1 < len(level) else left
                nxt.append(hash_pair(left, right))
            level = nxt
            idx //= 2
        return proof

    @staticmethod
    def verify_inclusion(leaf_hash: str, proof: Sequence[Tuple[str, str]], expected_root: str) -> bool:
        cur = leaf_hash
        for direction, sibling in proof:
            if direction == "R":
                cur = hash_pair(cur, sibling)
            elif direction == "L":
                cur = hash_pair(sibling, cur)
            else:
                return False
        return cur == expected_root


# ---------------------------------------------------------------------------
# 4. Immutable Evidence Atom & Dual-Reference DAG (Theorem T6a)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class EvidenceAtom:
    """Layer I immutable Evidence Atom (strictly value-free)."""
    atom_id: str
    lab_id: str
    context: str
    measurements: Dict[str, float]
    anchors: Dict[str, float]
    se_by_item: Dict[str, float] = field(default_factory=dict)
    p2_ceiling: float = 0.15
    identity_refs: Dict[str, str] = field(default_factory=dict)  # e.g., {"library": "LIB_X", "reagent_lot": "LOT_1"}
    inlined_methods: Dict[str, Any] = field(default_factory=dict)
    powered_mask: Dict[str, bool] = field(default_factory=dict)

    def digest(self) -> str:
        return content_hash({
            "atom_id": self.atom_id,
            "lab_id": self.lab_id,
            "context": self.context,
            "measurements": self.measurements,
            "anchors": self.anchors,
            "se_by_item": self.se_by_item,
            "p2_ceiling": self.p2_ceiling,
            "identity_refs": self.identity_refs,
            "inlined_methods": self.inlined_methods,
            "powered_mask": self.powered_mask,
        })


@dataclass(frozen=True)
class TypedEdge:
    src_hash: str
    dst_hash: str
    edge_type: str  # "refines" | "invalidates" | "contradicts" | "derived_from"
    reason: str = ""


class KnowledgeDAG:
    """Append-only DAG of immutable Evidence Atoms and Derivations with
    typed inheritance edges (no in-place mutation, no central oracle)."""

    def __init__(self) -> None:
        self.atoms: Dict[str, EvidenceAtom] = {}
        self.derivations: Dict[str, Dict[str, Any]] = {}
        self.edges: List[TypedEdge] = []
        self.log = MerkleTransparencyLog()

    def add_atom(self, atom: EvidenceAtom, timestamp_utc: str = "2026-12-26T00:00:00Z") -> str:
        h = atom.digest()
        if h not in self.atoms:
            self.atoms[h] = atom
            self.log.append(h, timestamp_utc=timestamp_utc, kind="evidence_atom")
        return h

    def add_derivation(
        self,
        name: str,
        parent_hashes: Sequence[str],
        payload: Dict[str, Any],
        timestamp_utc: str = "2026-12-26T00:00:00Z",
    ) -> str:
        record = {"name": name, "parents": list(parent_hashes), "payload": payload}
        h = content_hash(record)
        if h not in self.derivations:
            self.derivations[h] = record
            self.log.append(h, timestamp_utc=timestamp_utc, kind="derivation")
            for ph in parent_hashes:
                self.edges.append(TypedEdge(src_hash=h, dst_hash=ph, edge_type="derived_from"))
        return h

    def add_edge(self, src_hash: str, dst_hash: str, edge_type: str, reason: str = "") -> None:
        if edge_type not in {"refines", "invalidates", "contradicts", "derived_from"}:
            raise ValueError(f"Unknown edge_type: {edge_type}")
        self.edges.append(TypedEdge(src_hash=src_hash, dst_hash=dst_hash, edge_type=edge_type, reason=reason))

    def invalidate_by_identity_ref(self, ref_key: str, ref_value: str, reason: str) -> List[str]:
        """Append an `invalidates` edge targeting every atom carrying a tainted
        identity-reference (e.g., reagent_lot = LOT_BAD, F40)."""
        audit_node = self.add_derivation(
            name=f"audit_invalidate_{ref_key}_{ref_value}",
            parent_hashes=[],
            payload={"ref_key": ref_key, "ref_value": ref_value, "reason": reason},
        )
        tainted: List[str] = []
        for h, atom in self.atoms.items():
            if atom.identity_refs.get(ref_key) == ref_value:
                self.add_edge(audit_node, h, "invalidates", reason=reason)
                tainted.append(h)
        return tainted

    def direct_invalidations(self) -> Set[str]:
        return {e.dst_hash for e in self.edges if e.edge_type == "invalidates"}

    def unroll(self, node_hash: str) -> Set[str]:
        """Deterministically unroll any derivation or atom down to its bedrock
        Layer-I Evidence Atom hashes."""
        visited: Set[str] = set()
        bedrock: Set[str] = set()
        stack = [node_hash]
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            if cur in self.atoms:
                bedrock.add(cur)
            elif cur in self.derivations:
                for p in self.derivations[cur]["parents"]:
                    stack.append(p)
        return bedrock

    def is_tainted(self, node_hash: str) -> bool:
        """Transitive taint propagation: a node is tainted if it or any ancestor
        Evidence Atom has an incoming `invalidates` edge."""
        inv = self.direct_invalidations()
        if node_hash in inv:
            return True
        return any(bh in inv for bh in self.unroll(node_hash))

    def resolve_lineage(self, start_hash: str) -> Dict[str, Any]:
        """Dual-reference resolver: returns pinned hash plus active non-tainted
        descendants via `refines` edges and flags any live `contradicts` branches."""
        inv = self.direct_invalidations()
        # Walk forward along `refines` edges (child --refines--> parent)
        frontier = [start_hash]
        seen = {start_hash}
        latest: List[str] = []
        conflicts: List[Tuple[str, str, str]] = []
        while frontier:
            cur = frontier.pop()
            refiners = [e.src_hash for e in self.edges if e.edge_type == "refines" and e.dst_hash == cur]
            for e in self.edges:
                if e.edge_type == "contradicts" and (e.src_hash == cur or e.dst_hash == cur):
                    conflicts.append((e.src_hash, e.dst_hash, e.reason))
            valid_refiners = [r for r in refiners if r not in inv and not self.is_tainted(r)]
            if not valid_refiners:
                if cur not in inv and not self.is_tainted(cur):
                    latest.append(cur)
            else:
                for r in valid_refiners:
                    if r not in seen:
                        seen.add(r)
                        frontier.append(r)
        return {
            "pinned": start_hash,
            "pinned_tainted": self.is_tainted(start_hash),
            "resolved_heads": latest,
            "live_conflicts": conflicts,
        }


# ---------------------------------------------------------------------------
# 5. Provenance- & Anchor-Checked merge() (Theorem T5)
# ---------------------------------------------------------------------------

def fit_affine_calibration(
    obs_anchors: Dict[str, float],
    ref_anchors: Dict[str, float],
) -> Tuple[float, float, float]:
    """Fit y_obs ≈ a * x_ref + b on shared physical calibration anchors.
    Returns (slope a, intercept b, anchor_rms_in_ref_units)."""
    shared = sorted(set(obs_anchors.keys()) & set(ref_anchors.keys()))
    if len(shared) < 2:
        raise ValueError("At least 2 shared physical calibration anchors required")
    x = np.array([ref_anchors[k] for k in shared], dtype=float)
    y = np.array([obs_anchors[k] for k in shared], dtype=float)
    x_mean, y_mean = x.mean(), y.mean()
    denom = float(np.sum((x - x_mean) ** 2))
    if denom <= 1e-12:
        raise ValueError("Degenerate anchor reference spread")
    slope = float(np.sum((x - x_mean) * (y - y_mean)) / denom)
    intercept = float(y_mean - slope * x_mean)
    if slope <= 1e-9:
        rms = float("inf")
    else:
        x_hat = (y - intercept) / slope
        rms = float(np.sqrt(np.mean((x_hat - x) ** 2)))
    return slope, intercept, rms


def merge_evidence_atoms(
    dag: KnowledgeDAG,
    atom_hashes: Sequence[str],
    ref_anchors: Dict[str, float],
    use_anchors: bool = True,
    use_invalidation_dag: bool = True,
    use_h_split: bool = True,
    use_dependence_weighting: bool = True,
    use_anchor_self_qc: bool = True,
    use_power_gating: bool = True,
    anchor_rms_limit: float = 0.65,
    split_z_threshold: float = 3.0,
) -> Dict[str, Any]:
    """Provenance-checked, anchor-calibrated merge across multiple Evidence Atoms.

    Supports toggle flags for clean factorised ablations (test_and_ablate.py).
    """
    accepted: List[Tuple[str, EvidenceAtom, Dict[str, float], float]] = []
    dropped_tainted: List[str] = []
    dropped_anchor_qc: List[str] = []

    for h in atom_hashes:
        atom = dag.atoms[h]
        if use_invalidation_dag and dag.is_tainted(h):
            dropped_tainted.append(h)
            continue

        if use_anchors:
            slope, intercept, anchor_rms = fit_affine_calibration(atom.anchors, ref_anchors)
            if use_anchor_self_qc and (slope <= 0.05 or anchor_rms > anchor_rms_limit):
                dropped_anchor_qc.append(h)
                continue
            # Invert affine readout onto physical reference scale
            cal_vals = {k: (v - intercept) / slope for k, v in atom.measurements.items()}
            # Scale P2 ceiling onto reference units
            eff_p2 = atom.p2_ceiling / max(abs(slope), 0.1)
        else:
            cal_vals = dict(atom.measurements)
            eff_p2 = atom.p2_ceiling

        accepted.append((h, atom, cal_vals, eff_p2))

    # Shared-provenance dependence detection via 32-byte identity_refs (F08/F17)
    lib_counts: Dict[str, int] = {}
    for _, atom, _, _ in accepted:
        lib_id = atom.identity_refs.get("library", atom.atom_id)
        lib_counts[lib_id] = lib_counts.get(lib_id, 0) + 1
    shared_libraries = {lib for lib, c in lib_counts.items() if c > 1}

    # Group or pool depending on H_split test
    # First check pairwise context divergence on overlapping items
    contexts = sorted({atom.context for _, atom, _, _ in accepted})
    split_detected = False
    split_items: List[str] = []

    if use_h_split and len(contexts) > 1:
        by_ctx: Dict[str, List[Tuple[EvidenceAtom, Dict[str, float], float]]] = {c: [] for c in contexts}
        for _, atom, cal_vals, eff_p2 in accepted:
            by_ctx[atom.context].append((atom, cal_vals, eff_p2))
        c0 = contexts[0]
        for c_other in contexts[1:]:
            keys0 = set.intersection(*(set(v.keys()) for _, v, _ in by_ctx[c0])) if by_ctx[c0] else set()
            keys1 = set.intersection(*(set(v.keys()) for _, v, _ in by_ctx[c_other])) if by_ctx[c_other] else set()
            common = sorted(keys0 & keys1)
            z_scores = []
            for k in common:
                m0 = float(np.mean([v[k] for _, v, _ in by_ctx[c0]]))
                m1 = float(np.mean([v[k] for _, v, _ in by_ctx[c_other]]))
                p2_0 = float(np.mean([p2 for _, _, p2 in by_ctx[c0]]))
                p2_1 = float(np.mean([p2 for _, _, p2 in by_ctx[c_other]]))
                denom = math.sqrt(p2_0 ** 2 + p2_1 ** 2 + 1e-8)
                z = abs(m1 - m0) / denom
                z_scores.append(z)
                if z >= split_z_threshold:
                    split_items.append(k)
            if z_scores and (max(z_scores) >= split_z_threshold or float(np.mean(z_scores)) >= 2.0):
                split_detected = True

    def pool_group(group: List[Tuple[str, EvidenceAtom, Dict[str, float], float]]) -> Tuple[Dict[str, float], Dict[str, bool]]:
        all_keys = sorted({k for _, _, cv, _ in group for k in cv.keys()})
        pooled: Dict[str, float] = {}
        powered: Dict[str, bool] = {}
        # Recompute library cluster sizes within this group
        grp_lib_counts: Dict[str, int] = {}
        for _, atom, _, _ in group:
            lid = atom.identity_refs.get("library", atom.atom_id)
            grp_lib_counts[lid] = grp_lib_counts.get(lid, 0) + 1

        for k in all_keys:
            num = 0.0
            den = 0.0
            any_powered = False
            for _, atom, cv, _ in group:
                if k not in cv:
                    continue
                is_pow = atom.powered_mask.get(k, True)
                if use_power_gating and not is_pow:
                    continue
                if is_pow:
                    any_powered = True
                lid = atom.identity_refs.get("library", atom.atom_id)
                w = (1.0 / grp_lib_counts[lid]) if use_dependence_weighting else 1.0
                num += w * cv[k]
                den += w
            if den > 0:
                pooled[k] = num / den
                powered[k] = any_powered
            else:
                pooled[k] = float("nan")
                powered[k] = False
        return pooled, powered

    branches: Dict[str, Dict[str, float]] = {}
    branches_powered: Dict[str, Dict[str, bool]] = {}
    if split_detected:
        for ctx in contexts:
            grp = [x for x in accepted if x[1].context == ctx]
            vals, pows = pool_group(grp)
            branches[ctx] = vals
            branches_powered[ctx] = pows
    else:
        vals, pows = pool_group(accepted)
        branches["pooled"] = vals
        branches_powered["pooled"] = pows

    return {
        "n_input": len(atom_hashes),
        "n_accepted": len(accepted),
        "dropped_tainted": dropped_tainted,
        "dropped_anchor_qc": dropped_anchor_qc,
        "shared_libraries_detected": sorted(shared_libraries),
        "split_detected": split_detected,
        "n_split_items": len(split_items),
        "branches": branches,
        "branches_powered": branches_powered,
    }


# ---------------------------------------------------------------------------
# 6. Audience-of-1 Anti-Sycophantic Residual Compiler (Theorem T3)
# ---------------------------------------------------------------------------

@dataclass
class AudienceProfile:
    name: str
    prior_belief: Dict[str, float]
    item_weights: Dict[str, float]  # decision-loss weight per item (external values!)
    attention_budget: int


def compile_audience_of_one(
    evidence_values: Dict[str, float],
    provenance_hash: str,
    profile: AudienceProfile,
    mode: str = "anti_sycophantic",
    broadcast_order: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Compile a finite-budget Audience-of-1 view from value-free evidence.

    Modes:
      - 'anti_sycophantic': rank strictly by decision-relevant surprise
        weight_k * |evidence_k - prior_k| (maximizes residual decision value).
      - 'sycophantic': rank by prior agreement (smallest |evidence_k - prior_k|),
        confirming reader comfort (F30).
      - 'broadcast': ignore reader prior/loss; emit fixed 1-to-N top-B items.
    """
    keys = sorted(evidence_values.keys())
    B = min(profile.attention_budget, len(keys))

    if mode == "broadcast":
        if broadcast_order is None:
            ranked = sorted(keys, key=lambda k: abs(evidence_values[k]), reverse=True)
        else:
            ranked = [k for k in broadcast_order if k in evidence_values]
    elif mode == "anti_sycophantic":
        ranked = sorted(
            keys,
            key=lambda k: profile.item_weights.get(k, 1.0) * abs(evidence_values[k] - profile.prior_belief.get(k, 0.0)),
            reverse=True,
        )
    elif mode == "sycophantic":
        # Prior-confirming: prefers items matching reader's prior belief
        ranked = sorted(
            keys,
            key=lambda k: abs(evidence_values[k] - profile.prior_belief.get(k, 0.0)),
        )
    else:
        raise ValueError(f"Unknown compiler mode: {mode}")

    selected = ranked[:B]
    selected_set = set(selected)
    # Unseen decision loss: remaining weighted surprise on items omitted from view
    unseen_loss = sum(
        profile.item_weights.get(k, 1.0) * abs(evidence_values[k] - profile.prior_belief.get(k, 0.0))
        for k in keys
        if k not in selected_set
    )
    captured_value = sum(
        profile.item_weights.get(k, 1.0) * abs(evidence_values[k] - profile.prior_belief.get(k, 0.0))
        for k in selected
    )
    return {
        "reader": profile.name,
        "mode": mode,
        "budget": B,
        "selected": [
            {
                "item": k,
                "value": evidence_values[k],
                "prior": profile.prior_belief.get(k, 0.0),
                "residual": evidence_values[k] - profile.prior_belief.get(k, 0.0),
                "provenance_anchor": f"sha256:{provenance_hash[:16]}#{k}",
            }
            for k in selected
        ],
        "unseen_loss": unseen_loss,
        "captured_value": captured_value,
    }
