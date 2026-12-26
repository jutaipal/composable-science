"""
benchmark_real_l2.py — Track 2 Real Public L2 Biological Benchmark
==================================================================

Tests Distributed Science protocols on real public multi-lab L2 datasets:
  Case A — Multi-Lab Single-TF SELEX: Human MAX
    - Lab 1: Jolma et al. 2013 HT-SELEX (ENA ERP001824: ERR195305/307/308, TGACCT20NGA)
    - Lab 2: Yin et al. 2017 HT-SELEX (ENA PRJEB14744: ERR1536734, same TGACCT20NGA)
    - Lab 3 (prospective independent target): Rastogi et al. 2018 SELEX-seq
      (ENA PRJEB25690: ERR2486690 R0 & ERR2486689 R1, independent Bussemaker lab, 16N)

  Case B — Multi-Lab Single-Protein DMS: Human PTEN
    - Lab 1: Matreyek et al. 2018 VAMP-seq protein abundance (MaveDB urn:mavedb:00000013-a-1)
    - Lab 2: Mighell et al. 2018 lipid phosphatase activity (MaveDB urn:mavedb:00000054-a-1)

Usage:
  python3 benchmark_real_l2.py --download
"""

from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import math
import os
import re
from collections import Counter
from typing import Dict, List, Tuple

import numpy as np
import requests
from scipy.stats import pearsonr, spearmanr

from sko_core import AudienceProfile, compile_audience_of_one, fit_affine_calibration

COMP = str.maketrans("ACGT", "TGCA")
BASES = ("A", "C", "G", "T")

ENA_FILES = {
    "jolma_c1": ("ERR195305.fastq.gz", "http://ftp.sra.ebi.ac.uk/vol1/fastq/ERR195/ERR195305/ERR195305.fastq.gz", None),
    "jolma_c3": ("ERR195307.fastq.gz", "http://ftp.sra.ebi.ac.uk/vol1/fastq/ERR195/ERR195307/ERR195307.fastq.gz", None),
    "jolma_c4": ("ERR195308.fastq.gz", "http://ftp.sra.ebi.ac.uk/vol1/fastq/ERR195/ERR195308/ERR195308.fastq.gz", None),
    "yin_c4": ("ERR1536734.fastq.gz", "http://ftp.sra.ebi.ac.uk/vol1/fastq/ERR153/004/ERR1536734/ERR1536734.fastq.gz", 250_000),
    "rastogi_r0": ("ERR2486690_sub.fastq.gz", "http://ftp.sra.ebi.ac.uk/vol1/fastq/ERR248/000/ERR2486690/ERR2486690.fastq.gz", 250_000),
    "rastogi_r1": ("ERR2486689_sub.fastq.gz", "http://ftp.sra.ebi.ac.uk/vol1/fastq/ERR248/009/ERR2486689/ERR2486689.fastq.gz", 250_000),
}

MAVEDB_URNS = {
    "matreyek": "urn:mavedb:00000013-a-1",
    "mighell": "urn:mavedb:00000054-a-1",
}


def canon_6mer(kmer: str) -> str:
    rc = kmer.translate(COMP)[::-1]
    return kmer if kmer <= rc else rc


def hamming(a: str, b: str) -> int:
    return sum(x != y for x, y in zip(a, b))


def stream_or_download_fastq_kmers(
    cache_dir: str,
    fname: str,
    url: str,
    max_reads: int | None,
    download: bool,
) -> Tuple[Counter, int, int]:
    """Count canonical 6-mers from a gzipped FASTQ (caching counts & byte size)."""
    os.makedirs(cache_dir, exist_ok=True)
    counts_path = os.path.join(cache_dir, fname + ".6mers.json")
    raw_path = os.path.join(cache_dir, fname)

    if os.path.exists(counts_path):
        with open(counts_path) as f:
            d = json.load(f)
        return Counter(d["counts"]), int(d["n_reads"]), int(d["bytes_read"])

    if not download and not os.path.exists(raw_path):
        raise FileNotFoundError(f"Missing {counts_path}; re-run with --download")

    counts: Counter = Counter()
    n_reads = 0
    bytes_read = 0

    headers = {"User-Agent": "Mozilla/5.0 (compatible; composable-science/1.0)"}
    resp = None
    if max_reads is None:
        if not os.path.exists(raw_path):
            print(f"  Downloading full {fname} from ENA...", flush=True)
            r = requests.get(url, headers=headers, timeout=60)
            r.raise_for_status()
            with open(raw_path, "wb") as out_f:
                out_f.write(r.content)
        bytes_read = os.path.getsize(raw_path)
        fh = gzip.open(raw_path, "rt", encoding="ascii", errors="ignore")
    else:
        print(f"  Streaming first {max_reads:,} reads of {fname} from ENA...", flush=True)
        resp = requests.get(url, headers=headers, stream=True, timeout=60)
        resp.raise_for_status()
        resp.raw.decode_content = False
        fh = gzip.GzipFile(fileobj=resp.raw)

    try:
        line_idx = 0
        for raw_line in fh:
            line = raw_line.decode("ascii", errors="ignore") if isinstance(raw_line, bytes) else raw_line
            if line_idx % 4 == 1:
                seq = line.strip().upper()
                L = len(seq)
                for i in range(L - 5):
                    k = seq[i : i + 6]
                    if "N" not in k:
                        counts[canon_6mer(k)] += 1
                n_reads += 1
                if max_reads is not None and n_reads >= max_reads:
                    break
            line_idx += 1
    finally:
        fh.close()
        if resp is not None:
            resp.close()

    with open(counts_path, "w") as f:
        json.dump({"counts": dict(counts), "n_reads": n_reads, "bytes_read": bytes_read}, f)
    return counts, n_reads, bytes_read


def run_real_max_selex(cache_dir: str, download: bool) -> Dict[str, object]:
    print("\n=== Track 2A: Real Multi-Lab Human MAX SELEX (Jolma 2013 / Yin 2017 / Rastogi 2018) ===")
    data = {}
    for key, (fname, url, cap) in ENA_FILES.items():
        data[key] = stream_or_download_fastq_kmers(cache_dir, fname, url, cap, download)

    # Overhead of complete inlined methods + ENA provenance + anchors vs Jolma FASTQ.gz bytes
    jolma_bytes = data["jolma_c1"][2] + data["jolma_c3"][2] + data["jolma_c4"][2]
    inlined_meta = json.dumps({
        "tf": "MAX",
        "studies": ["ERP001824", "PRJEB14744", "PRJEB25690"],
        "library_barcode": "TGACCT20NGA",
        "anchors": ["CACGTG", "CACGCG", "CACGAG", "CATGTG", "AACGTG", "CGCGTG", "CACATG", "CCGGTG", "CAGCTG", "AAAAAA"],
        "protocol": "HT-SELEX 20N cycles 1/3/4 vs SELEX-seq 16N R0/R1",
    }).encode("utf-8")

    # Canonical 6-mer frequencies across all 2080 canonical 6-mers
    def freqs(cnt: Counter) -> Dict[str, float]:
        tot = sum(cnt.values()) + 2080.0
        return {k: (cnt.get(k, 0) + 1.0) / tot for k in all_canon}

    all_canon = sorted({canon_6mer(a + b + c + d + e + f) for a in BASES for b in BASES for c in BASES for d in BASES for e in BASES for f in BASES})
    f_j1 = freqs(data["jolma_c1"][0])
    f_j4 = freqs(data["jolma_c4"][0])
    f_y4 = freqs(data["yin_c4"][0])
    f_r0 = freqs(data["rastogi_r0"][0])
    f_r1 = freqs(data["rastogi_r1"][0])

    # Log-enrichment scores
    j_enr = {k: math.log(f_j4[k] / f_j1[k]) for k in all_canon}
    y_enr = {k: math.log(f_y4[k] / f_j1[k]) for k in all_canon}
    r_enr = {k: math.log(f_r1[k] / f_r0[k]) for k in all_canon}

    # Shared-provenance correlation check across all canonical 6-mers
    common = [k for k in all_canon if data["jolma_c4"][0][k] > 0 and data["yin_c4"][0][k] > 0 and data["rastogi_r1"][0][k] > 0]
    r_jy = float(pearsonr([j_enr[k] for k in common], [y_enr[k] for k in common]).statistic)
    r_jr = float(pearsonr([j_enr[k] for k in common], [r_enr[k] for k in common]).statistic)
    r_yr = float(pearsonr([y_enr[k] for k in common], [r_enr[k] for k in common]).statistic)

    # E-box (CACGTG) <= 2-mismatch 6-mers
    ebox = "CACGTG"
    ebox_nb = [k for k in all_canon if min(hamming(k, ebox), hamming(k.translate(COMP)[::-1], ebox)) <= 2]
    # Split cleanly into 10 calibration anchors (stratified across Rastogi R1/R0 range) and held-out test 6-mers
    sorted_nb = sorted(ebox_nb, key=lambda k: r_enr[k])
    anc_idx = np.linspace(0, len(sorted_nb) - 1, 10, dtype=int)
    anchors = [sorted_nb[i] for i in anc_idx]
    anchor_set = set(anchors)
    held_out = [k for k in sorted_nb if k not in anchor_set]

    # Arch 0: Seed-matched single-frame 6-mer PFM built from Jolma C4 counts on <=1 mismatch to CACGTG
    pfm = np.ones((6, 4), dtype=float)
    for k in all_canon:
        for orient in (k, k.translate(COMP)[::-1]):
            if hamming(orient, ebox) <= 1:
                c = data["jolma_c4"][0][k]
                for pos, ch in enumerate(orient):
                    pfm[pos, BASES.index(ch)] += c
    pfm = pfm / pfm.sum(axis=1, keepdims=True)
    log_pfm = np.log(pfm / 0.25)

    def pfm_score(k: str) -> float:
        s1 = sum(log_pfm[i, BASES.index(ch)] for i, ch in enumerate(k))
        rc = k.translate(COMP)[::-1]
        s2 = sum(log_pfm[i, BASES.index(ch)] for i, ch in enumerate(rc))
        return float(max(s1, s2))

    pfm_raw = {k: pfm_score(k) for k in ebox_nb}
    ref_anc = {k: r_enr[k] for k in anchors}

    # Fit affine calibration on the 10 anchor 6-mers ONLY
    sl_p, ic_p, _ = fit_affine_calibration({k: pfm_raw[k] for k in anchors}, ref_anc)
    pfm_cal = {k: (pfm_raw[k] - ic_p) / sl_p for k in held_out}

    sl_j, ic_j, _ = fit_affine_calibration({k: j_enr[k] for k in anchors}, ref_anc)
    sl_y, ic_y, _ = fit_affine_calibration({k: y_enr[k] for k in anchors}, ref_anc)

    raw_pool = {k: 0.5 * (j_enr[k] + y_enr[k]) for k in held_out}
    sko_cal = {k: 0.5 * ((j_enr[k] - ic_j) / sl_j + (y_enr[k] - ic_y) / sl_y) for k in held_out}

    y_true = np.array([r_enr[k] for k in held_out])

    def eval_dict(d: Dict[str, float]) -> Dict[str, float]:
        p = np.array([d[k] for k in held_out])
        return {
            "rmse": round(float(np.sqrt(np.mean((p - y_true) ** 2))), 4),
            "pearson_r": round(float(pearsonr(p, y_true).statistic), 4),
            "spearman_rho": round(float(spearmanr(p, y_true).statistic), 4),
        }

    return {
        "jolma_fastq_bytes": jolma_bytes,
        "inlined_metadata_bytes": len(inlined_meta),
        "metadata_overhead_pct": round(100.0 * len(inlined_meta) / max(1, jolma_bytes), 4),
        "n_common_canonical_6mers": len(common),
        "shared_lineage_corr_jolma_vs_yin": round(r_jy, 4),
        "cross_lab_corr_jolma_vs_rastogi": round(r_jr, 4),
        "cross_lab_corr_yin_vs_rastogi": round(r_yr, 4),
        "n_anchors": len(anchors),
        "n_held_out_ebox_6mers": len(held_out),
        "jolma_anchor_slope": round(sl_j, 4),
        "yin_anchor_slope": round(sl_y, 4),
        "arch0_pfm_uncalibrated": eval_dict({k: pfm_raw[k] for k in held_out}),
        "arch0_pfm_anchored": eval_dict(pfm_cal),
        "arch1_raw_selex_uncalibrated": eval_dict(raw_pool),
        "arch2_anchor_calibrated_sko": eval_dict(sko_cal),
    }


def download_mavedb(cache_dir: str, name: str, urn: str, download: bool) -> Tuple[str, str]:
    os.makedirs(cache_dir, exist_ok=True)
    meta_path = os.path.join(cache_dir, f"{name}_meta.json")
    csv_path = os.path.join(cache_dir, f"{name}_scores.csv")
    if not (os.path.exists(meta_path) and os.path.exists(csv_path)):
        if not download:
            raise FileNotFoundError(f"Missing MaveDB cache for {urn}; re-run with --download")
        print(f"  Downloading MaveDB {urn} ({name})...", flush=True)
        headers = {"User-Agent": "Mozilla/5.0 (compatible; composable-science/1.0)"}
        rm = requests.get(f"https://api.mavedb.org/api/v1/score-sets/{urn}", headers=headers, timeout=60)
        rm.raise_for_status()
        with open(meta_path, "wb") as f:
            f.write(rm.content)
        rc = requests.get(f"https://api.mavedb.org/api/v1/score-sets/{urn}/scores", headers=headers, timeout=60)
        rc.raise_for_status()
        with open(csv_path, "wb") as f:
            f.write(rc.content)
    return meta_path, csv_path


def run_real_pten_dms(cache_dir: str, download: bool) -> Dict[str, object]:
    print("\n=== Track 2B: Real Multi-Lab Human PTEN DMS (Matreyek 2018 vs. Mighell 2018) ===")
    m1_meta, m1_csv = download_mavedb(cache_dir, "matreyek_pten", MAVEDB_URNS["matreyek"], download)
    m2_meta, m2_csv = download_mavedb(cache_dir, "mighell_pten", MAVEDB_URNS["mighell"], download)

    def parse_csv(path: str) -> Dict[str, Dict[str, str]]:
        rows: Dict[str, Dict[str, str]] = {}
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                hgvs = (row.get("hgvs_pro") or "").strip()
                if hgvs and hgvs != "p.=" and row.get("score") not in (None, "", "NA", "nan"):
                    rows[hgvs] = row
        return rows

    mat = parse_csv(m1_csv)
    mig = parse_csv(m2_csv)
    overlap = sorted(set(mat.keys()) & set(mig.keys()))

    def get_float(row: Dict[str, str], keys: Tuple[str, ...], default: float = float("nan")) -> float:
        for k in keys:
            v = row.get(k)
            if v not in (None, "", "NA", "nan", "NaN"):
                try:
                    return float(v)
                except ValueError:
                    pass
        return default

    # Anchor calibration of Mighell activity onto Matreyek's [0=nonsense, 1=WT] scale
    # Physical anchors: early nonsense variants (Ter in residues 1..350 -> 0) and WT (0.0 -> 1)
    pos_re = re.compile(r"p\.[A-Za-z]{3}(\d+)([A-Za-z*]+)")
    mig_nonsense = []
    mat_nonsense = []
    for v, row in mig.items():
        m = pos_re.match(v)
        if m and m.group(2) in ("Ter", "*") and int(m.group(1)) <= 350:
            val = get_float(row, ("score",))
            if not math.isnan(val):
                mig_nonsense.append(val)
    for v, row in mat.items():
        m = pos_re.match(v)
        if m and m.group(2) in ("Ter", "*") and int(m.group(1)) <= 350:
            val = get_float(row, ("score",))
            if not math.isnan(val):
                mat_nonsense.append(val)
    mig_null_anchor = float(np.median(mig_nonsense))
    mig_wt_anchor = 0.0  # Mighell log-enrichment WT reference = 0.0
    mig_scale = mig_wt_anchor - mig_null_anchor  # > 0

    ab_scores, act_raw_scores, act_cal_scores, ab_se, act_se_cal = [], [], [], [], []
    valid_vars: List[str] = []
    lib_a_vals, lib_b_vals = [], []
    low_conf_normal = 0

    for v in overlap:
        s_ab = get_float(mat[v], ("score",))
        s_act_raw = get_float(mig[v], ("score",))
        if math.isnan(s_ab) or math.isnan(s_act_raw):
            continue
        se_ab = get_float(mat[v], ("se", "SE", "sd"), 0.074)
        se_act_raw = get_float(mig[v], ("SE", "se", "sd"), 0.20)
        if math.isnan(se_ab) or se_ab <= 0:
            se_ab = 0.074
        if math.isnan(se_act_raw) or se_act_raw <= 0:
            se_act_raw = 0.20

        s_act_cal = (s_act_raw - mig_null_anchor) / mig_scale
        se_act = se_act_raw / mig_scale

        valid_vars.append(v)
        ab_scores.append(s_ab)
        act_raw_scores.append(s_act_raw)
        act_cal_scores.append(s_act_cal)
        ab_se.append(se_ab)
        act_se_cal.append(se_act)

        la = get_float(mig[v], ("A_score",))
        lb = get_float(mig[v], ("B_score",))
        if not (math.isnan(la) or math.isnan(lb)):
            lib_a_vals.append(la)
            lib_b_vals.append(lb)

        # F23 low-confidence yet normal-looking (> 0.6 calibrated) activity score
        hc = str(mig[v].get("High_conf", "")).strip().lower()
        if hc in ("0", "0.0", "false", "na", "") and s_act_cal > 0.6:
            low_conf_normal += 1

    ab_arr = np.array(ab_scores)
    act_arr = np.array(act_cal_scores)
    se_ab_arr = np.array(ab_se)
    se_act_arr = np.array(act_se_cal)

    # Calibrated z-divergence against empirical P2 ceilings (abundant yet catalytically impaired)
    # Use a conservative P2 floor (median SE per assay) alongside per-variant SE
    p2_ab = float(np.median(se_ab_arr))
    p2_act = float(np.median(se_act_arr))
    z_div = (ab_arr - act_arr) / np.sqrt(np.maximum(se_ab_arr, p2_ab) ** 2 + np.maximum(se_act_arr, p2_act) ** 2)

    # Identify catalytic P-loop (residues 123..130)
    in_ploop = np.array([
        (123 <= int(m.group(1)) <= 130) if (m := pos_re.match(v)) else False
        for v in valid_vars
    ])

    # Unsupervised H_split: z >= 3.0 AND abundant (ab >= 0.65)
    h_split_mask = (z_div >= 3.0) & (ab_arr >= 0.65)
    ploop_hit_rate = float(np.mean(h_split_mask[in_ploop])) if np.any(in_ploop) else 0.0
    non_ploop_hit_rate = float(np.mean(h_split_mask[~in_ploop])) if np.any(~in_ploop) else 0.0
    enrichment = ploop_hit_rate / max(non_ploop_hit_rate, 1e-9)

    # Inspect canonical catalytic residues
    spotlights = {}
    for target in ("p.Cys124Ser", "p.Asp92Ala", "p.Gly129Glu", "p.Arg130Gly"):
        if target in valid_vars:
            i = valid_vars.index(target)
            spotlights[target] = {
                "abundance": round(float(ab_arr[i]), 3),
                "activity_calibrated": round(float(act_arr[i]), 3),
                "naive_calibrated_mean": round(float(0.5 * (ab_arr[i] + act_arr[i])), 3),
                "z_divergence": round(float(z_div[i]), 2),
                "h_split_flagged": bool(h_split_mask[i]),
            }

    # Audience-of-1 residual compilation on all overlapping PTEN variants (budget B = 20)
    B = 20
    idx_map = {v: i for i, v in enumerate(valid_vars)}
    ev_z = {v: float(z_div[i]) for i, v in enumerate(valid_vars)}
    # Static 1-to-N broadcast ranks by largest extreme deviation from WT=1.0 in naive mean
    bcast_order = sorted(valid_vars, key=lambda v: abs(0.5 * (ab_arr[idx_map[v]] + act_arr[idx_map[v]]) - 1.0), reverse=True)

    # Hidden catalytic LOF: abundant (ab > 0.7) yet catalytically impaired (act_cal < 0.25)
    hidden_lof = {v: (1.0 if (ab_arr[i] > 0.7 and act_arr[i] < 0.25) else 0.0) for i, v in enumerate(valid_vars)}
    var_uncert = {v: float(se_ab_arr[i] ** 2 + se_act_arr[i] ** 2) for i, v in enumerate(valid_vars)}

    bio_prof = AudienceProfile(
        "Biophysicist",
        prior_belief={v: 0.0 for v in valid_vars},
        item_weights={v: 1.0 for v in valid_vars},
        attention_budget=B,
    )
    clin_prof = AudienceProfile(
        "Clinician",
        prior_belief={v: float(ab_arr[idx_map[v]]) for v in valid_vars},
        item_weights={v: (10.0 if (ab_arr[idx_map[v]] > 0.7 and act_arr[idx_map[v]] < 0.25) else 0.2) for v in valid_vars},
        attention_budget=B,
    )
    plan_prof = AudienceProfile(
        "LabPlanner",
        prior_belief={v: 0.0 for v in valid_vars},
        item_weights={v: 1.0 for v in valid_vars},
        attention_budget=B,
    )

    aud_summary = {}
    for mode in ("broadcast", "sycophantic", "anti_sycophantic"):
        r_bio = compile_audience_of_one(ev_z, "pten_dag_root", bio_prof, mode=mode, broadcast_order=bcast_order)
        r_clin = compile_audience_of_one({v: float(act_arr[i]) for i, v in enumerate(valid_vars)}, "pten_dag_root", clin_prof, mode=mode, broadcast_order=bcast_order)
        r_plan = compile_audience_of_one(var_uncert, "pten_dag_root", plan_prof, mode=mode, broadcast_order=bcast_order)

        bio_sel = [x["item"] for x in r_bio["selected"]]
        clin_sel = [x["item"] for x in r_clin["selected"]]
        plan_sel = [x["item"] for x in r_plan["selected"]]
        aud_summary[mode] = {
            "biophys_h_split_z_sum": round(float(sum(max(0.0, ev_z[v]) for v in bio_sel)), 2),
            "clinician_hidden_lof_caught": int(sum(hidden_lof[v] for v in clin_sel)),
            "planner_variance_captured": round(float(sum(var_uncert[v] for v in plan_sel)), 3),
        }

    return {
        "n_overlapping_variants": len(valid_vars),
        "matreyek_csv_bytes": os.path.getsize(m1_csv),
        "matreyek_meta_bytes": os.path.getsize(m1_meta),
        "mighell_csv_bytes": os.path.getsize(m2_csv),
        "mighell_meta_bytes": os.path.getsize(m2_meta),
        "mighell_metadata_overhead_pct": round(100.0 * os.path.getsize(m2_meta) / max(1, os.path.getsize(m2_csv)), 2),
        "mighell_nonsense_anchor_raw": round(mig_null_anchor, 4),
        "cross_lab_pearson_r": round(float(pearsonr(ab_arr, act_arr).statistic), 4),
        "mighell_replicate_pearson_r": round(float(pearsonr(lib_a_vals, lib_b_vals).statistic), 4) if len(lib_a_vals) > 10 else None,
        "matreyek_median_se": round(p2_ab, 4),
        "mighell_calibrated_median_se": round(p2_act, 4),
        "n_h_split_flagged": int(np.sum(h_split_mask)),
        "ploop_n_variants": int(np.sum(in_ploop)),
        "ploop_h_split_hits": int(np.sum(h_split_mask & in_ploop)),
        "ploop_hit_rate_pct": round(100.0 * ploop_hit_rate, 1),
        "non_ploop_hit_rate_pct": round(100.0 * non_ploop_hit_rate, 1),
        "ploop_enrichment_fold": round(enrichment, 2),
        "f23_low_conf_normal_count": low_conf_normal,
        "spotlights": spotlights,
        "audience_of_one_B20": aud_summary,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", action="store_true", help="Download real ENA & MaveDB files if not cached")
    ap.add_argument("--cache-dir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".data_cache"))
    args = ap.parse_args()

    out = {
        "case_a_max_selex": run_real_max_selex(args.cache_dir, args.download),
        "case_b_pten_dms": run_real_pten_dms(args.cache_dir, args.download),
    }
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "RESULTS_REAL_L2.json")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)
    print("\n" + json.dumps(out, indent=2))
    print(f"\nSaved {out_path}")


if __name__ == "__main__":
    main()
