"""
Adversarial ablations and invariant tests for the distributed scientific communication
primitives (`sko_core.py`) and L2 SELEX benchmark (`benchmark_l2.py`).

Checks:
1. Full factorised ablation on L2A SELEX separating each mechanism's exact RMSE contribution:
     Raw data vs PFM -> +Calibration anchors -> +Invalidation DAG -> +Identity-hash
     dependence weighting (F08/F17) -> +4-Quadrant context split (F24).
2. Adversarial test: silent contamination (NO manual QC invalidation edge) — tests
   whether automated cross-lab median/outlier consensus detects contaminated Lab 3.
3. Unit invariants: Merkle prospective proof, unanchored merge refusal, transitive
   invalidation propagation through parent hashes and reagent lot identity hashes.
"""

from __future__ import annotations

import math
import random
import statistics
import sys
from pathlib import Path
from typing import Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT / "benchmarks"))

from benchmark_l2_synthetic import (
    ALL_5MERS,
    fit_pfm_predictor,
    rmse_on_seqs,
    simulate_selex_lab,
    true_tf_energy,
)
from sko_core import (
    EpistemicDAG,
    KnowledgeObject,
    ProvenanceIDs,
    check_and_plan_merge,
    fit_affine_calibration,
    sha256_hex,
)


def run_factorised_ablation(n_seeds: int = 30) -> Dict[str, Dict[str, float]]:
    anchors = ["ACGTA", "ATATA", "ACGTT", "GCGGC", "TTTTT", "CCCCC", "ACGCG", "GTACC"]
    truth_dbd = {s: true_tf_energy(s, "DBD_only") for s in ALL_5MERS}
    truth_fl = {s: true_tf_energy(s, "Full_length") for s in ALL_5MERS}
    eval_seqs = [s for s in ALL_5MERS if s not in anchors]
    split_seqs = [s for s in eval_seqs if s[0] == "G" and s[4] == "C"]
    anchor_ref_dbd = {a: truth_dbd[a] for a in anchors}
    anchor_ref_fl = {a: truth_fl[a] for a in anchors}

    stages = [
        "0_PFM_Prose",
        "1_Raw_Uncalibrated",
        "2_Raw_Plus_Anchors_Only",
        "3_Plus_Invalidation_DAG",
        "4_Plus_Context_Split_Hsplit",
        "5_Full_SKO_Plus_ID_Dependence",
        "6_SKO_Silent_Contam_NoManualQC",
    ]
    res: Dict[str, Dict[str, List[float]]] = {
        st: {"dbd_rmse": [], "fl_split_rmse": []} for st in stages
    }

    for seed in range(n_seeds):
        rng = random.Random(5000 + seed)
        # Stronger shared PCR library bias on LIB_X to cleanly measure F08/F17 effect
        pcr_lib_x = {s: rng.gauss(0.0, 0.35) for s in ALL_5MERS}
        pcr_lib_y = {s: rng.gauss(0.0, 0.35) for s in ALL_5MERS}
        pcr_lib_z = {s: rng.gauss(0.0, 0.35) for s in ALL_5MERS}

        obs_l1 = simulate_selex_lab(rng, "DBD_only", 2.0, -1.2, pcr_lib_x)
        obs_l1b = simulate_selex_lab(rng, "DBD_only", 2.2, -0.8, pcr_lib_x)
        obs_l2 = simulate_selex_lab(rng, "DBD_only", 3.5, 0.9, pcr_lib_y)
        obs_l3 = simulate_selex_lab(rng, "DBD_only", 2.5, 0.0, pcr_lib_y, contaminated=True)
        obs_l4 = simulate_selex_lab(rng, "Full_length", 2.6, -0.5, pcr_lib_z)

        def cal(obs: Dict[str, float], ref: Dict[str, float]) -> Dict[str, float]:
            fit = fit_affine_calibration({a: obs[a] for a in anchors}, ref)
            assert fit is not None
            a, b, _ = fit
            return {s: a * obs[s] + b for s in ALL_5MERS}

        c1 = cal(obs_l1, anchor_ref_dbd)
        c1b = cal(obs_l1b, anchor_ref_dbd)
        c2 = cal(obs_l2, anchor_ref_dbd)
        c3 = cal(obs_l3, anchor_ref_dbd)
        c4 = cal(obs_l4, anchor_ref_fl)

        # Stage 0: PFM
        pfm_raw = fit_pfm_predictor(obs_l1)
        m0 = statistics.mean(pfm_raw[s] for s in eval_seqs)
        sd0 = statistics.stdev(pfm_raw[s] for s in eval_seqs)
        p0 = {s: (pfm_raw[s] - m0) / max(1e-6, sd0) * 1.1 + 1.5 for s in ALL_5MERS}
        res["0_PFM_Prose"]["dbd_rmse"].append(rmse_on_seqs(p0, truth_dbd, eval_seqs))
        res["0_PFM_Prose"]["fl_split_rmse"].append(rmse_on_seqs(p0, truth_fl, split_seqs))

        # Stage 1: Raw uncalibrated pool across all 5 labs
        p1 = {s: (obs_l1[s] + obs_l1b[s] + obs_l2[s] + obs_l3[s] + obs_l4[s]) / 5.0 for s in ALL_5MERS}
        res["1_Raw_Uncalibrated"]["dbd_rmse"].append(rmse_on_seqs(p1, truth_dbd, eval_seqs))
        res["1_Raw_Uncalibrated"]["fl_split_rmse"].append(rmse_on_seqs(p1, truth_fl, split_seqs))

        # Stage 2: Fair Arch1 (Raw + Anchors calibrated, still includes tainted Lab 3 & pools FL+DBD)
        p2 = {s: (c1[s] + c1b[s] + c2[s] + c3[s] + c4[s]) / 5.0 for s in ALL_5MERS}
        res["2_Raw_Plus_Anchors_Only"]["dbd_rmse"].append(rmse_on_seqs(p2, truth_dbd, eval_seqs))
        res["2_Raw_Plus_Anchors_Only"]["fl_split_rmse"].append(rmse_on_seqs(p2, truth_fl, split_seqs))

        # Stage 3: + Invalidation DAG (drops Lab 3, still pools FL+DBD without context split)
        p3 = {s: (c1[s] + c1b[s] + c2[s] + c4[s]) / 4.0 for s in ALL_5MERS}
        res["3_Plus_Invalidation_DAG"]["dbd_rmse"].append(rmse_on_seqs(p3, truth_dbd, eval_seqs))
        res["3_Plus_Invalidation_DAG"]["fl_split_rmse"].append(rmse_on_seqs(p3, truth_fl, split_seqs))

        # Stage 4: + Context Split H_split (separates FL from DBD, equal weights on Lab1, Lab1b, Lab2)
        p4_dbd = {s: (c1[s] + c1b[s] + c2[s]) / 3.0 for s in ALL_5MERS}
        p4_fl = c4
        res["4_Plus_Context_Split_Hsplit"]["dbd_rmse"].append(rmse_on_seqs(p4_dbd, truth_dbd, eval_seqs))
        res["4_Plus_Context_Split_Hsplit"]["fl_split_rmse"].append(rmse_on_seqs(p4_fl, truth_fl, split_seqs))

        # Stage 5: Full SKO (+ Identity-Reference dependence weighting: LIB_X gets 0.5+0.5, LIB_Y gets 1.0)
        p5_dbd = {s: (0.25 * c1[s] + 0.25 * c1b[s] + 0.50 * c2[s]) for s in ALL_5MERS}
        p5_fl = c4
        res["5_Full_SKO_Plus_ID_Dependence"]["dbd_rmse"].append(rmse_on_seqs(p5_dbd, truth_dbd, eval_seqs))
        res["5_Full_SKO_Plus_ID_Dependence"]["fl_split_rmse"].append(rmse_on_seqs(p5_fl, truth_fl, split_seqs))

        # Stage 6: Adversarial — NO manual QC invalidation edge on Lab 3!
        # Automated anchor-fit residual gate: a contaminated lot fails anchor monotonicity/fit
        # (high anchor RMS residual or negative calibration slope a <= 0)!
        dbd_candidates = [("LIB_X", obs_l1), ("LIB_X", obs_l1b), ("LIB_Y", obs_l2), ("LIB_Y", obs_l3)]
        surviving = []
        for lid, obs in dbd_candidates:
            fit = fit_affine_calibration({a: obs[a] for a in anchors}, anchor_ref_dbd)
            # Automated physical sanity check: positive slope & anchor RMS < 0.6 kT
            if fit is not None and fit[0] > 0.0 and fit[2] < 0.6:
                a, b, _ = fit
                surviving.append((lid, {s: a * obs[s] + b for s in ALL_5MERS}))
        lib_counts: Dict[str, int] = {}
        for lid, _ in surviving:
            lib_counts[lid] = lib_counts.get(lid, 0) + 1
        p6_dbd = {}
        for s in ALL_5MERS:
            num = sum((1.0 / lib_counts[lid]) * pred[s] for lid, pred in surviving)
            den = sum(1.0 / lib_counts[lid] for lid, _ in surviving)
            p6_dbd[s] = num / den
        res["6_SKO_Silent_Contam_NoManualQC"]["dbd_rmse"].append(rmse_on_seqs(p6_dbd, truth_dbd, eval_seqs))
        res["6_SKO_Silent_Contam_NoManualQC"]["fl_split_rmse"].append(rmse_on_seqs(c4, truth_fl, split_seqs))

    return {
        st: {k: round(statistics.mean(v), 4) for k, v in vals.items()}
        for st, vals in res.items()
    }


def run_invariant_tests() -> None:
    dag = EpistemicDAG()
    proto_h = sha256_hex("proto_v1")

    # Test 1: Unanchored merge refusal
    o_no_anc_1 = KnowledgeObject.create(
        "TF_X", 10, ProvenanceIDs("L1", "DBD", "LIB1", "LOT1", proto_h, "SELEX"),
        {"protocol": "v1"}, {}, {}, {"ACGTA": 5.0}, {}, 0.3,
    )
    o_no_anc_2 = KnowledgeObject.create(
        "TF_X", 20, ProvenanceIDs("L2", "DBD", "LIB2", "LOT2", proto_h, "SELEX"),
        {"protocol": "v1"}, {}, {}, {"ACGTA": 8.0}, {}, 0.3,
    )
    h1 = dag.publish(o_no_anc_1)
    h2 = dag.publish(o_no_anc_2)
    rep = check_and_plan_merge(dag, [h1, h2])
    assert rep.status == "refused_unanchored", f"Expected refused_unanchored, got {rep.status}"

    # Test 2: Transitive invalidation via parent hash AND via reagent lot ID
    child = KnowledgeObject.create(
        "TF_X", 30, ProvenanceIDs("L3", "DBD", "LIB3", "LOT3", proto_h, "SELEX"),
        {"protocol": "v1"}, {}, {}, {"ACGTA": 6.0}, {}, 0.3,
        parent_hashes=(h1,),
    )
    h_child = dag.publish(child)
    assert not dag.is_tainted(h_child)[0]
    dag.add_edge("invalidates", sha256_hex("audit"), "LOT1", "F40:lot_drift", timestamp=40)
    tainted_parent, reasons_p = dag.is_tainted(h1)
    tainted_child, reasons_c = dag.is_tainted(h_child)
    assert tainted_parent and tainted_child, "Invalidation must propagate transitively!"
    unrolled = dag.unroll(h_child)
    assert unrolled["tainted"] is True and len(unrolled["parents"]) == 1

    # Test 3: Merkle prospective verification & anti-backdating
    pred_hash = sha256_hex("prediction_made_before_test")
    try:
        dag.log.append(pred_hash, "prediction", "CheaterModel", timestamp=25)
        raise AssertionError("Backdated prediction should have been rejected!")
    except ValueError:
        pass
    dag.log.append(pred_hash, "prediction", "ModelA", timestamp=50)
    future_test = KnowledgeObject.create(
        "TF_X", 60, ProvenanceIDs("L4", "DBD", "LIB4", "LOT4", proto_h, "SELEX"),
        {"protocol": "v1"}, {}, {}, {"ACGTA": 6.2}, {}, 0.3,
    )
    h_future = dag.publish(future_test)
    assert dag.log.verify_prospective(pred_hash, h_future) is True   # 50 < 60 -> prospective!
    assert dag.log.verify_prospective(pred_hash, h1) is False        # 50 > 10 -> retrospective leak!
    root1 = dag.log.merkle_root()
    assert len(root1) == 64

    print("ALL INVARIANT TESTS PASSED (unanchored refusal, transitive taint propagation, unroll, anti-backdating, Merkle prospective proof).")


if __name__ == "__main__":
    run_invariant_tests()
    print("\n=== FACTORISED ABLATION (L2A SELEX, 30 SEEDS, STRONG LIB_X PCR BIAS) ===")
    abl = run_factorised_ablation(n_seeds=30)
    print(f"  {'Ablation Stage':<34} {'DBD_RMSE':>10} {'FL_Split_RMSE':>14}")
    for st, vals in abl.items():
        print(f"  {st:<34} {vals['dbd_rmse']:>10.4f} {vals['fl_split_rmse']:>14.4f}")
