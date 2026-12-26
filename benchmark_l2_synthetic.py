"""
benchmark_l2_synthetic.py — Track 1 Controlled Synthetic L2 Benchmark (30 Seeds)
================================================================================

Reproduces and validates all four synthetic experiments of Distributed Science:
  Exp 1: Optimal fetch-reference count k_fetch* (500 MB primary + 14 deps)
         and Multi-lab replication law (T6d / Cochran)
  Exp 2: L2A Single-TF HT-SELEX (5 competing publication architectures, 30 seeds)
         with dinucleotide epistasis, cycle-power scale shifts, shared input
         library LIB_X (F08/F17), contaminated lot LOT_BAD (F40), and a genuine
         DBD vs. Full-Length biological context split (H_split / F24)
  Exp 3: L2B Single-Protein DMS (nonlinear sigmoid calibration merge, double-
         mutant epistasis F29, low-depth dropout F23, and F12 negative-result
         canonization phase transition)
  Exp 4: Audience-of-1 anti-sycophantic residual compilation vs. 1-to-N static
         broadcast vs. sycophantic AI personalization (budget B = 8)

Outputs: RESULTS_TRACK1.json
"""

from __future__ import annotations

import json
import math
import os
from typing import Dict, List, Tuple

import numpy as np
from scipy.stats import spearmanr

from sko_core import (
    AudienceProfile,
    Dependency,
    EvidenceAtom,
    KnowledgeDAG,
    compile_audience_of_one,
    merge_evidence_atoms,
    optimal_multi_lab_allocation,
    plan_references,
)

BASES = ("A", "C", "G", "T")
ALL_6MERS_SAMPLE_SIZE = 128


def make_6mers(n: int = 128, seed: int = 0) -> List[str]:
    rng = np.random.default_rng(seed)
    seen = set()
    out: List[str] = []
    # Include consensus CACGTG and 1-2 mismatch neighborhood + random 6-mers
    core = "CACGTG"
    out.append(core)
    seen.add(core)
    for i in range(6):
        for b in BASES:
            s = core[:i] + b + core[i + 1 :]
            if s not in seen:
                seen.add(s)
                out.append(s)
    while len(out) < n:
        s = "".join(BASES[i] for i in rng.integers(0, 4, size=6))
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out[:n]


def run_exp1_references_and_multilab() -> Dict[str, object]:
    """Exp 1: Optimal reference count (T1) and multi-lab replication law (T6d)."""
    primary_bytes = 500 * 1024 * 1024  # 500 MB primary SELEX/DMS object
    deps = [
        Dependency("reagent_lot_spec", 2 * 1024, 1.2, 0.04, 150.0),
        Dependency("primer_barcodes", 4 * 1024, 1.0, 0.03, 120.0),
        Dependency("anchor_panel_def", 12 * 1024, 1.5, 0.04, 200.0),
        Dependency("wetlab_protocol_md", 48 * 1024, 2.0, 0.08, 180.0),
        Dependency("preregistration_schema", 32 * 1024, 1.2, 0.04, 140.0),
        Dependency("matched_null_script", 24 * 1024, 1.8, 0.06, 160.0),
        Dependency("qc_audit_notebook", 120 * 1024, 2.5, 0.09, 150.0),
        Dependency("calibration_fit_code", 64 * 1024, 2.0, 0.07, 170.0),
        Dependency("lean_proof_manifest", 96 * 1024, 1.5, 0.05, 110.0),
        Dependency("prior_pfm_summary", 256 * 1024, 1.2, 0.06, 90.0),
        Dependency("control_kmer_table", 4 * 1024 * 1024, 2.0, 0.06, 140.0),
        Dependency("trained_baseline_ckpt", 26 * 1024 * 1024, 2.5, 0.05, 130.0),
        # Two bulk external datasets above threshold s_j*
        Dependency("ref_genome_hg38", 3 * 1024 * 1024 * 1024, 0.8, 0.005, 80.0),
        Dependency("upstream_raw_fastq", 5 * 1024 * 1024 * 1024, 1.0, 0.010, 90.0),
    ]
    # Storage cost per byte chosen so ~30 MB deps inline while multi-GB datasets stay external
    c_store_per_byte = 1.0e-8  # $0.01 per MB equivalent cost unit
    ref_plan = plan_references(primary_bytes, deps, c_store_per_byte)

    multilab = optimal_multi_lab_allocation(
        alpha=5.0e4, beta=1.0, tau2=0.04, sigma2=4.0, budget=1.0e6
    )
    return {"reference_plan": ref_plan, "multilab_allocation": multilab}


def _simulate_selex_seed(seed: int, n_items: int = 96):
    """Generate one synthetic multi-lab single-TF HT-SELEX scenario with:
      - Additive PWM + dinucleotide epistasis (T2c)
      - 4 DBD labs (Lab1, Lab2 sharing LIB_X; Lab3 independent; Lab4 contaminated LOT_BAD)
      - 1 Full-Length TF lab (Lab5, genuine H_split context with flanking specificity shift)
      - 10 shared physical calibration anchors
    """
    rng = np.random.default_rng(seed)
    seqs = make_6mers(n_items + 10, seed=1000 + seed)
    anchor_keys = seqs[:10]
    test_keys = seqs[10:]

    # True additive + dinucleotide interaction ddG landscape (DBD)
    pos_weights = rng.normal(0.0, 0.55, size=(6, 4))
    dinuc_w = rng.normal(0.0, 0.70, size=(5, 4, 4))
    # Full-length context shift (flanking/allosteric shift on positions 0 and 5)
    fl_shift_w = rng.normal(0.0, 1.35, size=(6, 4))

    def score_seq(s: str, full_length: bool = False) -> float:
        idx = [BASES.index(c) for c in s]
        val = sum(pos_weights[i, idx[i]] for i in range(6))
        val += sum(dinuc_w[i, idx[i], idx[i + 1]] for i in range(5))
        if full_length:
            val += sum(fl_shift_w[i, idx[i]] for i in (0, 5))
        return float(val)

    true_dbd = {s: score_seq(s, False) for s in seqs}
    true_fl = {s: score_seq(s, True) for s in seqs}
    ref_anchors = {s: true_dbd[s] for s in anchor_keys}

    # Shared library PCR bias on LIB_X (shared by Lab1 and Lab2 -> F08/F17)
    lib_x_bias = {s: float(rng.normal(0.0, 0.25)) for s in seqs}

    def make_lab_atom(
        atom_id: str,
        lab_id: str,
        context: str,
        truth: Dict[str, float],
        slope: float,
        intercept: float,
        noise_sd: float,
        lib_id: str,
        lot_id: str,
        extra_bias: Dict[str, float] | None = None,
        corrupt: bool = False,
    ) -> EvidenceAtom:
        meas: Dict[str, float] = {}
        anc: Dict[str, float] = {}
        for s in seqs:
            b = extra_bias[s] if extra_bias is not None else 0.0
            if corrupt:
                # Contaminated lot: inverted/scrambled specificity
                y = -0.35 * truth[s] + float(rng.normal(0.5, 0.85))
            else:
                y = slope * (truth[s] + b) + intercept + float(rng.normal(0.0, noise_sd))
            if s in anchor_keys:
                anc[s] = y
            else:
                meas[s] = y
        return EvidenceAtom(
            atom_id=atom_id,
            lab_id=lab_id,
            context=context,
            measurements=meas,
            anchors=anc,
            p2_ceiling=max(0.10, noise_sd * abs(slope) * 1.4),
            identity_refs={"library": lib_id, "reagent_lot": lot_id},
            inlined_methods={"assay": "HT-SELEX", "cycles": 4, "context": context},
        )

    dag = KnowledgeDAG()
    a1 = make_lab_atom("lab1_dbd", "Lab1", "DBD", true_dbd, 2.2, 0.8, 0.08, "LIB_X", "LOT_OK_1", lib_x_bias)
    a2 = make_lab_atom("lab2_dbd", "Lab2", "DBD", true_dbd, 1.7, -0.5, 0.09, "LIB_X", "LOT_OK_2", lib_x_bias)
    a3 = make_lab_atom("lab3_dbd", "Lab3", "DBD", true_dbd, 0.65, 1.2, 0.08, "LIB_Y", "LOT_OK_3", None)
    a4 = make_lab_atom("lab4_bad", "Lab4", "DBD", true_dbd, 1.5, 0.2, 0.12, "LIB_Z", "LOT_BAD", None, corrupt=True)
    # Full-length shares DBD anchors (calibrated on core panel) while diverging on test sequences
    a5 = make_lab_atom("lab5_fl", "Lab5", "FullLength", true_fl, 1.4, -0.3, 0.09, "LIB_FL", "LOT_OK_4", None)
    # Anchor panel for Lab5 uses standard DBD physical standards
    a5_fixed = EvidenceAtom(
        atom_id=a5.atom_id,
        lab_id=a5.lab_id,
        context=a5.context,
        measurements=a5.measurements,
        anchors={k: 1.4 * true_dbd[k] - 0.3 + float(rng.normal(0.0, 0.05)) for k in anchor_keys},
        p2_ceiling=a5.p2_ceiling,
        identity_refs=a5.identity_refs,
        inlined_methods=a5.inlined_methods,
    )

    hashes = [dag.add_atom(a) for a in (a1, a2, a3, a4, a5_fixed)]
    # Post-hoc lot-drift audit invalidates LOT_BAD via identity-reference
    dag.invalidate_by_identity_ref("reagent_lot", "LOT_BAD", reason="F40_reagent_lot_contamination")
    return dag, hashes, ref_anchors, test_keys, true_dbd, true_fl


def _fit_additive_pfm(seqs: List[str], vals: List[float]) -> Dict[str, float]:
    """Arch 0 baseline: fit single-position additive PFM (drops dinucleotide interactions)."""
    X = np.zeros((len(seqs), 6 * 4 + 1), dtype=float)
    for r, s in enumerate(seqs):
        for pos, ch in enumerate(s):
            X[r, pos * 4 + BASES.index(ch)] = 1.0
        X[r, -1] = 1.0
    y = np.array(vals, dtype=float)
    w, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ w
    return {s: float(p) for s, p in zip(seqs, pred)}


def run_exp2_l2a_selex(n_seeds: int = 30) -> Dict[str, Dict[str, float]]:
    """Exp 2: L2A Single-TF HT-SELEX across 5 competing architectures (30 seeds)."""
    arch_names = [
        "Arch0_Prose_PFM",
        "Arch1_Raw_Data_API_Uncalibrated",
        "Arch2_SelfContained_SKO",
        "Arch3_Structured_Claim_Graph",
        "Arch4_Shared_Living_Model",
    ]
    metrics = {a: {"dbd_rmse": [], "spearman": [], "fl_rmse": [], "taint_dropped": [], "shared_lib": [], "split_det": []} for a in arch_names}

    for seed in range(n_seeds):
        dag, hashes, ref_anchors, test_keys, true_dbd, true_fl = _simulate_selex_seed(seed)
        y_dbd = np.array([true_dbd[k] for k in test_keys])
        y_fl = np.array([true_fl[k] for k in test_keys])

        def eval_pred(pred_dbd: Dict[str, float], pred_fl: Dict[str, float]) -> Tuple[float, float, float]:
            p_d = np.array([pred_dbd[k] for k in test_keys])
            p_f = np.array([pred_fl[k] for k in test_keys])
            rmse_d = float(np.sqrt(np.mean((p_d - y_dbd) ** 2)))
            rmse_f = float(np.sqrt(np.mean((p_f - y_fl) ** 2)))
            rho = float(spearmanr(p_d, y_dbd).statistic)
            return rmse_d, rho, rmse_f

        # Arch 0: Prose + PFM (single-position additive fit on uncalibrated Lab1+Lab2+Lab4 mean)
        raw_dbd_avg = {
            k: float(np.mean([dag.atoms[h].measurements[k] for h in hashes[:4]]))
            for k in test_keys
        }
        pfm_pred = _fit_additive_pfm(test_keys, [raw_dbd_avg[k] for k in test_keys])
        r0, s0, f0 = eval_pred(pfm_pred, pfm_pred)
        metrics["Arch0_Prose_PFM"]["dbd_rmse"].append(r0)
        metrics["Arch0_Prose_PFM"]["spearman"].append(s0)
        metrics["Arch0_Prose_PFM"]["fl_rmse"].append(f0)
        metrics["Arch0_Prose_PFM"]["taint_dropped"].append(0.0)
        metrics["Arch0_Prose_PFM"]["shared_lib"].append(0.0)
        metrics["Arch0_Prose_PFM"]["split_det"].append(0.0)

        # Arch 1: Raw Data + API (uncalibrated pool across all atoms, no taint/split/anchor handling)
        res1 = merge_evidence_atoms(
            dag, hashes, ref_anchors,
            use_anchors=False, use_invalidation_dag=False, use_h_split=False,
            use_dependence_weighting=False, use_anchor_self_qc=False,
        )
        p1 = res1["branches"]["pooled"]
        r1, s1, f1 = eval_pred(p1, p1)
        metrics["Arch1_Raw_Data_API_Uncalibrated"]["dbd_rmse"].append(r1)
        metrics["Arch1_Raw_Data_API_Uncalibrated"]["spearman"].append(s1)
        metrics["Arch1_Raw_Data_API_Uncalibrated"]["fl_rmse"].append(f1)
        metrics["Arch1_Raw_Data_API_Uncalibrated"]["taint_dropped"].append(0.0)
        metrics["Arch1_Raw_Data_API_Uncalibrated"]["shared_lib"].append(0.0)
        metrics["Arch1_Raw_Data_API_Uncalibrated"]["split_det"].append(0.0)

        # Arch 2: Full Self-Contained SKO
        res2 = merge_evidence_atoms(
            dag, hashes, ref_anchors,
            use_anchors=True, use_invalidation_dag=True, use_h_split=True,
            use_dependence_weighting=True, use_anchor_self_qc=True,
        )
        r2, s2, f2 = eval_pred(res2["branches"]["DBD"], res2["branches"]["FullLength"])
        metrics["Arch2_SelfContained_SKO"]["dbd_rmse"].append(r2)
        metrics["Arch2_SelfContained_SKO"]["spearman"].append(s2)
        metrics["Arch2_SelfContained_SKO"]["fl_rmse"].append(f2)
        metrics["Arch2_SelfContained_SKO"]["taint_dropped"].append(1.0 if len(res2["dropped_tainted"]) == 1 else 0.0)
        metrics["Arch2_SelfContained_SKO"]["shared_lib"].append(1.0 if "LIB_X" in res2["shared_libraries_detected"] else 0.0)
        metrics["Arch2_SelfContained_SKO"]["split_det"].append(1.0 if res2["split_detected"] else 0.0)

        # Arch 3: Structured Claim Graph (discretized assertion triples: high/mid/low per context,
        # catches taint & split edges, but loses continuous quantitative values and shared-lib hash)
        def quantize_claims(d: Dict[str, float]) -> Dict[str, float]:
            vals = np.array(list(d.values()))
            q1, q2 = np.quantile(vals, [0.33, 0.67])
            out = {}
            for k, v in d.items():
                if v <= q1:
                    out[k] = float(np.mean(vals[vals <= q1]))
                elif v <= q2:
                    out[k] = float(np.mean(vals[(vals > q1) & (vals <= q2)]))
                else:
                    out[k] = float(np.mean(vals[vals > q2]))
            return out

        p3_d = quantize_claims(res2["branches"]["DBD"])
        p3_f = quantize_claims(res2["branches"]["FullLength"])
        r3, s3, f3 = eval_pred(p3_d, p3_f)
        metrics["Arch3_Structured_Claim_Graph"]["dbd_rmse"].append(r3)
        metrics["Arch3_Structured_Claim_Graph"]["spearman"].append(s3)
        metrics["Arch3_Structured_Claim_Graph"]["fl_rmse"].append(f3)
        metrics["Arch3_Structured_Claim_Graph"]["taint_dropped"].append(1.0)
        metrics["Arch3_Structured_Claim_Graph"]["shared_lib"].append(0.0)
        metrics["Arch3_Structured_Claim_Graph"]["split_det"].append(1.0)

        # Arch 4: Shared Living Model (calibrated + taint-filtered, but forces ONE canonical
        # model without H_split branching or shared-library identity weighting)
        res4 = merge_evidence_atoms(
            dag, hashes, ref_anchors,
            use_anchors=True, use_invalidation_dag=True, use_h_split=False,
            use_dependence_weighting=False, use_anchor_self_qc=True,
        )
        p4 = res4["branches"]["pooled"]
        r4, s4, f4 = eval_pred(p4, p4)
        metrics["Arch4_Shared_Living_Model"]["dbd_rmse"].append(r4)
        metrics["Arch4_Shared_Living_Model"]["spearman"].append(s4)
        metrics["Arch4_Shared_Living_Model"]["fl_rmse"].append(f4)
        metrics["Arch4_Shared_Living_Model"]["taint_dropped"].append(1.0 if len(res4["dropped_tainted"]) == 1 else 0.0)
        metrics["Arch4_Shared_Living_Model"]["shared_lib"].append(0.0)
        metrics["Arch4_Shared_Living_Model"]["split_det"].append(0.0)

    summary = {}
    for a, m in metrics.items():
        summary[a] = {
            "dbd_rmse": round(float(np.mean(m["dbd_rmse"])), 4),
            "spearman": round(float(np.mean(m["spearman"])), 4),
            "fl_split_rmse": round(float(np.mean(m["fl_rmse"])), 4),
            "taint_dropped_pct": round(100.0 * float(np.mean(m["taint_dropped"])), 1),
            "shared_lib_detected_pct": round(100.0 * float(np.mean(m["shared_lib"])), 1),
            "split_detected_pct": round(100.0 * float(np.mean(m["split_det"])), 1),
        }
    return summary


def run_exp3_l2b_dms_and_phase_transition(n_seeds: int = 30) -> Dict[str, object]:
    """Exp 3: L2B Single-Protein DMS (nonlinear sigmoid calibration, double-mutant
    epistasis F29, low-depth dropout F23, and F12 negative-result phase transition)."""
    naive_rmses, sko_rmses, additive_rmses = [], [], []
    naive_f23_err, sko_f23_err = [], []

    def sigmoid(z: np.ndarray) -> np.ndarray:
        return 1.0 / (1.0 + np.exp(-np.clip(z, -20, 20)))

    for seed in range(n_seeds):
        rng = np.random.default_rng(2000 + seed)
        # 40 single mutants + 60 double mutants with pairwise epistasis
        n_singles = 40
        singles = rng.normal(0.0, 1.2, size=n_singles)
        pairs = [(int(rng.integers(0, n_singles)), int(rng.integers(0, n_singles))) for _ in range(60)]
        pairs = [(i, (j + 1) % n_singles if i == j else j) for i, j in pairs]
        epistasis = rng.normal(0.0, 0.95, size=len(pairs))
        doubles_true = np.array([singles[i] + singles[j] + epistasis[k] for k, (i, j) in enumerate(pairs)])
        all_true = np.concatenate([singles, doubles_true])

        # 12 physical calibration anchors spanning [-3, +3]
        anc_true = np.linspace(-3.0, 3.0, 12)
        # Two labs with different nonlinear sigmoid selection stringencies
        y1_anc = 4.5 * sigmoid(1.1 * anc_true - 0.8) + rng.normal(0, 0.04, size=len(anc_true))
        y2_anc = 2.8 * sigmoid(0.8 * anc_true + 0.9) + rng.normal(0, 0.04, size=len(anc_true))
        y1_obs = 4.5 * sigmoid(1.1 * all_true - 0.8) + rng.normal(0, 0.06, size=len(all_true))
        y2_obs = 2.8 * sigmoid(0.8 * all_true + 0.9) + rng.normal(0, 0.06, size=len(all_true))

        # Naive uncalibrated merge: average raw assay readouts
        naive_merge = 0.5 * (y1_obs + y2_obs)
        naive_rmses.append(float(np.sqrt(np.mean((naive_merge - all_true) ** 2))))

        # Anchor-calibrated monotone inversion (piecewise-linear interpolation on sorted anchors)
        def invert_anchors(y_a: np.ndarray, x_a: np.ndarray, y_q: np.ndarray) -> np.ndarray:
            order = np.argsort(y_a)
            return np.interp(y_q, y_a[order], x_a[order])

        x1_hat = invert_anchors(y1_anc, anc_true, y1_obs)
        x2_hat = invert_anchors(y2_anc, anc_true, y2_obs)
        sko_merge = 0.5 * (x1_hat + x2_hat)
        sko_rmses.append(float(np.sqrt(np.mean((sko_merge - all_true) ** 2))))

        # Additive singles-only model evaluated on double mutants (F29 epistasis test)
        s_hat = sko_merge[:n_singles]
        d_add = np.array([s_hat[i] + s_hat[j] for i, j in pairs])
        additive_rmses.append(float(np.sqrt(np.mean((d_add - doubles_true) ** 2))))

        # Low-depth dropout F23 test: 30 genuinely deleterious variants with very low read depth
        # whose noisy observed score appears near 0 ("neutral")
        n_low = 30
        low_obs = rng.normal(-0.15, 0.35, size=n_low)  # noisy near-neutral
        low_se = rng.uniform(0.45, 0.90, size=n_low)   # underpowered
        # Naive calls |score| < 0.5 "neutral" ignoring SE -> false neutral miscalls
        naive_miscalled = float(np.mean(np.abs(low_obs) < 0.5))
        # Power-gated SKO requires SE <= 0.15 to call a powered null
        sko_miscalled = float(np.mean((np.abs(low_obs) < 0.5) & (low_se <= 0.15)))
        naive_f23_err.append(naive_miscalled)
        sko_f23_err.append(sko_miscalled)

    # F12 Negative-result phase transition (Nissen et al. 2016)
    alpha = 0.05
    power = 0.80
    # Log-LR steps for positive vs. negative observation
    d_pos = math.log(power / alpha)          # +2.7726
    d_neg = math.log((1.0 - alpha) / (1.0 - power))  # +1.5581
    p_neg_star = (alpha * d_pos) / ((1.0 - alpha) * d_neg)

    phase_results = {}
    rng_pt = np.random.default_rng(4242)
    for p_neg in (0.02, 0.09, 0.25, 1.00):
        canonized = 0
        n_trials = 1000
        for _ in range(n_trials):
            log_odds = math.log(0.1 / 0.9)  # prior 10% on a FALSE claim
            for _step in range(80):
                # Claim is FALSE: positive result occurs with probability alpha
                is_pos = rng_pt.random() < alpha
                if is_pos:
                    log_odds += d_pos
                else:
                    if rng_pt.random() < p_neg:
                        log_odds -= d_neg
            if log_odds > math.log(0.95 / 0.05):
                canonized += 1
        phase_results[f"p_neg={p_neg:.2f}"] = round(100.0 * canonized / n_trials, 1)

    return {
        "dms_naive_uncalibrated_rmse": round(float(np.mean(naive_rmses)), 4),
        "dms_anchor_calibrated_sko_rmse": round(float(np.mean(sko_rmses)), 4),
        "dms_additive_singles_only_epistasis_rmse": round(float(np.mean(additive_rmses)), 4),
        "f23_low_depth_miscalled_neutral_naive_pct": round(100.0 * float(np.mean(naive_f23_err)), 1),
        "f23_low_depth_miscalled_neutral_sko_pct": round(100.0 * float(np.mean(sko_f23_err)), 1),
        "f12_critical_p_neg_star": round(p_neg_star, 4),
        "f12_false_canonization_pct": phase_results,
    }


def run_exp4_audience_of_one(n_seeds: int = 30, budget: int = 8) -> Dict[str, Dict[str, float]]:
    """Exp 4: Audience-of-1 anti-sycophantic residual compilation vs. 1-to-N
    static broadcast vs. sycophantic AI personalization (budget B = 8)."""
    totals = {
        "broadcast": {"biophys": [], "clinician": [], "planner": [], "total": []},
        "sycophantic": {"biophys": [], "clinician": [], "planner": [], "total": []},
        "anti_sycophantic": {"biophys": [], "clinician": [], "planner": [], "total": []},
    }

    for seed in range(n_seeds):
        rng = np.random.default_rng(3000 + seed)
        n_items = 40
        keys = [f"V{i:02d}" for i in range(n_items)]
        # Value-free canonical evidence vector
        ev = {k: float(rng.normal(0.0, 1.5)) for k in keys}
        prov_hash = "deadbeef" * 8

        # Three heterogeneous readers with distinct priors K_i and decision weights L_i
        # 1. Biophysicist: already knows additive items (V00..V19); surprised by epistatic/H_split items (V20..V29)
        bio_prior = {k: (ev[k] + float(rng.normal(0, 0.15)) if i < 20 else 0.0) for i, k in enumerate(keys)}
        bio_weights = {k: (3.0 if 20 <= i < 30 else 0.5) for i, k in enumerate(keys)}
        # 2. Clinician (10:1 asymmetric FN cost on pathogenic variants V30..V35 previously thought benign)
        clin_prior = {k: (0.0 if 30 <= i < 36 else ev[k] + float(rng.normal(0, 0.2))) for i, k in enumerate(keys)}
        clin_weights = {k: (10.0 if 30 <= i < 36 else 0.4) for i, k in enumerate(keys)}
        # 3. Experimental Planner: prioritizes high-uncertainty / underpowered items V10..V19
        plan_prior = {k: (0.0 if 10 <= i < 20 else ev[k] + float(rng.normal(0, 0.2))) for i, k in enumerate(keys)}
        plan_weights = {k: (2.5 if 10 <= i < 20 else 0.4) for i, k in enumerate(keys)}

        profiles = [
            ("biophys", AudienceProfile("Biophysicist", bio_prior, bio_weights, budget)),
            ("clinician", AudienceProfile("Clinician", clin_prior, clin_weights, budget)),
            ("planner", AudienceProfile("LabPlanner", plan_prior, plan_weights, budget)),
        ]
        # Static broadcast sorts by raw |ev| magnitude regardless of reader
        bcast_order = sorted(keys, key=lambda k: abs(ev[k]), reverse=True)

        for mode in ("broadcast", "sycophantic", "anti_sycophantic"):
            tot = 0.0
            for key_name, prof in profiles:
                res = compile_audience_of_one(ev, prov_hash, prof, mode=mode, broadcast_order=bcast_order)
                totals[mode][key_name].append(res["unseen_loss"])
                tot += res["unseen_loss"]
            totals[mode]["total"].append(tot)

    return {
        mode: {k: round(float(np.mean(v)), 2) for k, v in d.items()}
        for mode, d in totals.items()
    }


def main() -> None:
    out = {
        "exp1_references_and_multilab": run_exp1_references_and_multilab(),
        "exp2_l2a_selex_30seeds": run_exp2_l2a_selex(n_seeds=30),
        "exp3_l2b_dms_and_f12": run_exp3_l2b_dms_and_phase_transition(n_seeds=30),
        "exp4_audience_of_one_B8": run_exp4_audience_of_one(n_seeds=30, budget=8),
    }
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "RESULTS_TRACK1.json")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))
    print(f"\nSaved {out_path}")


if __name__ == "__main__":
    main()
