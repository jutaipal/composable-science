"""
Track-2 Real Biological Data Benchmark for Distributed Scientific Communication:

Case A — Single-TF Multi-Lab SELEX: Human MAX (E-box CACGTG)
  - Lab 1: Jolma et al. 2013 HT-SELEX (ENA ERP001824: ERR195305 c1, ERR195307 c3, ERR195308 c4; 20N, barcode TGACCT20NGA)
  - Lab 2: Yin et al. 2017 HT-SELEX (ENA PRJEB14744: ERR1536734 c4; 20N, SAME library architecture TGACCT20NGA)
  - Lab 3: Rastogi et al. 2018 SELEX-seq (ENA PRJEB25690: ERR2486690 R0, ERR2486689 R1; independent lab, 16N library)
  Tests:
    1. PFM (Arch 0) vs raw 6-mer SKO (Arch 2) predicting independent Lab 3 (Rastogi R1/R0) log-enrichment
    2. Uncalibrated cross-lab pool (Arch 1) vs anchor-calibrated SKO (Arch 2) predicting independent Lab 3
    3. Empirical shared-protocol/barcode dependence between Jolma 2013 & Yin 2017 vs independent Rastogi 2018
    4. Exact empirical file sizes & inlined metadata overhead on real FASTQ/k-mer objects

Case B — Single-Protein Multi-Lab DMS: Human PTEN (4,058 overlapping missense variants)
  - Lab 1: Matreyek et al. 2018 VAMP-seq (MaveDB urn:mavedb:00000013-a-1, human cell protein abundance, 8 replicates)
  - Lab 2: Mighell et al. 2018 Yeast Phosphatase (MaveDB urn:mavedb:00000054-a-1, lipid phosphatase activity, 6 replicates)
  Tests:
    1. Empirical within-lab reproducibility ceilings (P2) directly from replicate columns
    2. Anchor-calibrated comparison & automated 4-quadrant H_split detection on real catalytic active-site mutants
       (e.g., p.Cys124Ser, p.Gly129Glu, p.Arg130Gly, p.Asp92Ala) vs naive single-axis merge / Living Model
    3. Powered-null vs low-power/high-SE audit (F23) directly from real SE / High_conf / expts columns
    4. Real Audience-of-1 residual compilation vs 1-to-N broadcast vs sycophantic compiler across 3 real roles
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import os
import statistics
import sys
import urllib.request
import zlib
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "real_data"
sys.path.insert(0, str(REPO_ROOT / "src"))

from sko_core import (
    EpistemicDAG,
    KnowledgeObject,
    ProvenanceIDs,
    check_and_plan_merge,
    compile_audience_of_one,
    fit_affine_calibration,
    sha256_hex,
)


def download_real_datasets() -> None:
    """Download public MAX SELEX FASTQs (ENA) and PTEN DMS CSVs (MaveDB) into real_data/."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    downloads = [
        ("max_jolma2013_c1.fastq.gz", "http://ftp.sra.ebi.ac.uk/vol1/fastq/ERR195/ERR195305/ERR195305.fastq.gz", None),
        ("max_jolma2013_c3.fastq.gz", "http://ftp.sra.ebi.ac.uk/vol1/fastq/ERR195/ERR195307/ERR195307.fastq.gz", None),
        ("max_jolma2013_c4.fastq.gz", "http://ftp.sra.ebi.ac.uk/vol1/fastq/ERR195/ERR195308/ERR195308.fastq.gz", None),
        ("max_yin2017_c4.fastq.gz", "http://ftp.sra.ebi.ac.uk/vol1/fastq/ERR153/004/ERR1536734/ERR1536734.fastq.gz", None),
        ("max_rastogi2018_r0_prefix.fastq.gz", "http://ftp.sra.ebi.ac.uk/vol1/fastq/ERR248/000/ERR2486690/ERR2486690.fastq.gz", "bytes=0-4000000"),
        ("max_rastogi2018_r1_prefix.fastq.gz", "http://ftp.sra.ebi.ac.uk/vol1/fastq/ERR248/009/ERR2486689/ERR2486689.fastq.gz", "bytes=0-8000000"),
        ("pten_matreyek_2018.csv", "https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00000013-a-1/scores", None),
        ("pten_mighell_2018.csv", "https://api.mavedb.org/api/v1/score-sets/urn:mavedb:00000054-a-1/scores", None),
    ]
    for fname, url, byte_range in downloads:
        dest = DATA_DIR / fname
        if dest.exists() and dest.stat().st_size > 0:
            continue
        headers = {"User-Agent": "composable-science/1.0"}
        if byte_range:
            headers["Range"] = byte_range
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=60) as resp, open(dest, "wb") as out_f:
            out_f.write(resp.read())

BASES = ("A", "C", "G", "T")
COMP = {"A": "T", "C": "G", "G": "C", "T": "A"}


def revcomp(s: str) -> str:
    return "".join(COMP[b] for b in reversed(s))


def canonical_kmer(s: str) -> str:
    rc = revcomp(s)
    return s if s <= rc else rc


def pearson(xs: List[float], ys: List[float]) -> float:
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    den = math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
    return num / den if den > 1e-12 else 0.0


def spearman(xs: List[float], ys: List[float]) -> float:
    def rank(vals: List[float]) -> List[float]:
        order = sorted(range(len(vals)), key=lambda i: vals[i])
        r = [0.0] * len(vals)
        for pos, idx in enumerate(order):
            r[idx] = float(pos)
        return r
    return pearson(rank(xs), rank(ys))


def rmse(xs: List[float], ys: List[float]) -> float:
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(xs, ys)) / len(xs))


# ===========================================================================
# REAL CASE A: Multi-Lab Single-TF SELEX — Human MAX
# ===========================================================================

def count_canonical_kmers_gz(path: str, k: int = 6, max_reads: int = 250_000) -> Tuple[Counter, int, List[str]]:
    """
    Stream reads from a .fastq.gz (tolerating truncated prefix files via zlib streaming),
    counting canonical k-mers and returning (counter, n_reads, sample_reads).
    """
    dec = zlib.decompressobj(16 + zlib.MAX_WBITS)
    counts: Counter = Counter()
    sample_reads: List[str] = []
    n_reads = 0
    line_idx = 0
    carry = b""
    valid_set = set(BASES)

    with open(path, "rb") as f:
        while n_reads < max_reads:
            chunk = f.read(1 << 16)
            if not chunk:
                break
            try:
                data = carry + dec.decompress(chunk)
            except zlib.error:
                break
            lines = data.split(b"\n")
            carry = lines.pop()
            for raw_line in lines:
                if line_idx % 4 == 1:
                    seq = raw_line.decode("ascii", errors="ignore").strip().upper()
                    if len(seq) >= k and all(ch in valid_set for ch in seq):
                        n_reads += 1
                        if len(sample_reads) < 20_000:
                            sample_reads.append(seq)
                        for i in range(len(seq) - k + 1):
                            counts[canonical_kmer(seq[i : i + k])] += 1
                        if n_reads >= max_reads:
                            break
                line_idx += 1
    return counts, n_reads, sample_reads


def kmer_log_enrichment(
    sel_counts: Counter,
    bg_counts: Optional[Counter],
    all_kmers: List[str],
    pseudocount: float = 1.0,
) -> Dict[str, float]:
    """Log2 enrichment of canonical k-mers relative to background (or uniform if bg is None)."""
    total_sel = sum(sel_counts.values()) + pseudocount * len(all_kmers)
    if bg_counts is not None:
        total_bg = sum(bg_counts.values()) + pseudocount * len(all_kmers)
        return {
            km: math.log2(((sel_counts[km] + pseudocount) / total_sel) /
                          ((bg_counts[km] + pseudocount) / total_bg))
            for km in all_kmers
        }
    unif = 1.0 / len(all_kmers)
    return {
        km: math.log2(((sel_counts[km] + pseudocount) / total_sel) / unif)
        for km in all_kmers
    }


def build_seed_pfm_6mer(reads: List[str], seed: str = "CACGTG") -> Dict[str, float]:
    """
    Arch 0 (Prose/PFM baseline): build a standard Jolma-style seed-matched PFM
    (exact matches + 1-mismatch occurrences to `CACGTG` across reads) and score
    every canonical 6-mer by additive log-odds (max over forward & revcomp).
    """
    k = len(seed)
    pos_counts = [{b: 1.0 for b in BASES} for _ in range(k)]
    n_hits = 0
    for seq in reads:
        for i in range(len(seq) - k + 1):
            sub = seq[i : i + k]
            for cand in (sub, revcomp(sub)):
                mm = sum(1 for a, b in zip(cand, seed) if a != b)
                if mm <= 1:
                    n_hits += 1
                    for pos, ch in enumerate(cand):
                        pos_counts[pos][ch] += 1.0
    total = n_hits + 4.0
    scores: Dict[str, float] = {}
    all_can = sorted({canonical_kmer("".join(p)) for p in itertools.product(BASES, repeat=k)})
    for km in all_can:
        sc_f = sum(math.log2((pos_counts[i][km[i]] / total) / 0.25) for i in range(k))
        rc = revcomp(km)
        sc_r = sum(math.log2((pos_counts[i][rc[i]] / total) / 0.25) for i in range(k))
        scores[km] = max(sc_f, sc_r)
    return scores


def run_real_case_max_selex() -> Dict[str, object]:
    all_can_6 = sorted({canonical_kmer("".join(p)) for p in itertools.product(BASES, repeat=6)})
    assert len(all_can_6) == 2080

    c_j1, n_j1, _ = count_canonical_kmers_gz("real_data/max_jolma2013_c1.fastq.gz", k=6, max_reads=200_000)
    c_j3, n_j3, _ = count_canonical_kmers_gz("real_data/max_jolma2013_c3.fastq.gz", k=6, max_reads=200_000)
    c_j4, n_j4, r_j4 = count_canonical_kmers_gz("real_data/max_jolma2013_c4.fastq.gz", k=6, max_reads=200_000)
    c_y4, n_y4, _ = count_canonical_kmers_gz("real_data/max_yin2017_c4.fastq.gz", k=6, max_reads=200_000)
    c_r0, n_r0, _ = count_canonical_kmers_gz("real_data/max_rastogi2018_r0_prefix.fastq.gz", k=6, max_reads=200_000)
    c_r1, n_r1, _ = count_canonical_kmers_gz("real_data/max_rastogi2018_r1_prefix.fastq.gz", k=6, max_reads=200_000)

    # Compute real log2 enrichments per lab
    # Jolma 2013 C4 vs C1 (or uniform), Yin 2017 C4 vs uniform, Rastogi 2018 R1 vs R0 (prospective independent lab!)
    e_j3 = kmer_log_enrichment(c_j3, c_j1, all_can_6)
    e_j4 = kmer_log_enrichment(c_j4, c_j1, all_can_6)
    e_y4 = kmer_log_enrichment(c_y4, None, all_can_6)
    e_rastogi = kmer_log_enrichment(c_r1, c_r0, all_can_6)  # Independent lab (Bussemaker 2018, 16N, R1/R0)

    # Focus evaluation on well-supported active/near-E-box & informative 6-mers
    # (all 6-mers with >= 25 reads in Rastogi R0 so R1/R0 target itself has low Poisson noise)
    well_covered = [km for km in all_can_6 if c_r0[km] >= 25 and c_r1[km] >= 25]
    # Specifically isolate the biologically enriched binding regime (top 150 Rastogi 6-mers + 150 background)
    ranked_r = sorted(well_covered, key=lambda km: e_rastogi[km], reverse=True)
    # 10 fixed reference-anchor 6-mers spanning strong E-box -> weak variants -> non-binders
    anchor_kmers = [
        canonical_kmer("CACGTG"),  # canonical E-box
        canonical_kmer("CACGCG"),  # 1-mm E-box
        canonical_kmer("CATGTG"),  # 1-mm E-box
        canonical_kmer("CACATG"),  # 1-mm E-box
        canonical_kmer("AACGTG"),  # 1-mm E-box
        canonical_kmer("CAGCTG"),  # non-MAX E-box
        canonical_kmer("CATATG"),  # non-MAX E-box
        canonical_kmer("TGCATG"),  # non-binder
        canonical_kmer("AAAAAA"),  # homopolymer control
        canonical_kmer("CCCCCC"),  # GC control
    ]
    eval_top_plus_bg = [km for km in (ranked_r[:150] + ranked_r[-150:]) if km not in anchor_kmers]
    eval_all = [km for km in well_covered if km not in anchor_kmers]
    # Specifically test E-box 1-mismatch & 2-mismatch neighbourhood (where dinucleotide & flank couplings live!)
    ebox_neighbors = [
        km for km in well_covered
        if km not in anchor_kmers and min(
            sum(1 for a, b in zip(km, "CACGTG") if a != b),
            sum(1 for a, b in zip(revcomp(km), "CACGTG") if a != b),
        ) <= 2
    ]

    # Arch 0: Seed-matched PFM from Jolma 2013 C4
    pfm_scores = build_seed_pfm_6mer(r_j4, seed="CACGTG")

    # Anchor calibration onto Rastogi R1/R0 scale (representing shared physical reference anchors,
    # strictly fit on ONLY the 10 anchor 6-mers and evaluated on held-out 6-mers!)
    ref_anc = {km: e_rastogi[km] for km in anchor_kmers}
    fit_pfm = fit_affine_calibration({km: pfm_scores[km] for km in anchor_kmers}, ref_anc)
    fit_j3 = fit_affine_calibration({km: e_j3[km] for km in anchor_kmers}, ref_anc)
    fit_j4 = fit_affine_calibration({km: e_j4[km] for km in anchor_kmers}, ref_anc)
    fit_y4 = fit_affine_calibration({km: e_y4[km] for km in anchor_kmers}, ref_anc)
    assert fit_pfm and fit_j3 and fit_j4 and fit_y4

    pred_pfm_uncal = pfm_scores
    pred_pfm_cal = {km: fit_pfm[0] * pfm_scores[km] + fit_pfm[1] for km in all_can_6}
    # Arch 1: Uncalibrated naive raw pool of Jolma C4 + Yin C4
    pred_raw_uncal = {km: 0.5 * (e_j4[km] + e_y4[km]) for km in all_can_6}
    # Arch 2: Anchor-calibrated SKO merging Jolma C3 + Jolma C4 + Yin C4 with provenance-aware weights
    # (Jolma C3 & C4 share the exact same ERP001824 experiment; Yin 2017 shares TGACCT20NGA design)
    pred_sko_cal = {
        km: (
            0.35 * (fit_j3[0] * e_j3[km] + fit_j3[1])
            + 0.25 * (fit_j4[0] * e_j4[km] + fit_j4[1])
            + 0.40 * (fit_y4[0] * e_y4[km] + fit_y4[1])
        )
        for km in all_can_6
    }

    # Check empirical cross-lab correlation structure (Jolma vs Yin SAME barcode vs Rastogi INDEPENDENT)
    r_jolma_yin = pearson([e_j4[km] for km in eval_all], [e_y4[km] for km in eval_all])
    r_jolma_rastogi = pearson([e_j4[km] for km in eval_all], [e_rastogi[km] for km in eval_all])
    r_yin_rastogi = pearson([e_y4[km] for km in eval_all], [e_rastogi[km] for km in eval_all])

    # Check empirical storage ratio: real FASTQ bytes vs inlined SKO metadata/methods/anchors
    primary_bytes = (
        os.path.getsize("real_data/max_jolma2013_c1.fastq.gz")
        + os.path.getsize("real_data/max_jolma2013_c3.fastq.gz")
        + os.path.getsize("real_data/max_jolma2013_c4.fastq.gz")
    )
    dag = EpistemicDAG()
    sko_j4 = KnowledgeObject.create(
        estimand="MAX_human_6mer_binding",
        timestamp=2013,
        provenance=ProvenanceIDs("Taipale_Jolma2013", "MAX_DBD", "TGACCT20NGA", "ERP001824", sha256_hex("HT-SELEX-Jolma2013"), "HT-SELEX"),
        inlined_methods={"protocol": "HT-SELEX 20N cycles 1-4", "ena": "ERP001824", "runs": ["ERR195305", "ERR195307", "ERR195308"]},
        anchor_measurements={km: round(e_j4[km], 5) for km in anchor_kmers},
        anchor_truth_scale={km: round(ref_anc[km], 5) for km in anchor_kmers},
        raw_observations={km: int(c_j4[km]) for km in all_can_6},
        derived_summary={"top_kmer": "CACGTG", "c4_log2_enr": round(e_j4["CACGTG"], 4)},
        reproducibility_ceiling=0.25,
    )
    dag.publish(sko_j4)
    inlined_meta_bytes = len(json.dumps({
        "provenance": sko_j4.provenance.__dict__,
        "inlined_methods": sko_j4.inlined_methods,
        "anchors": sko_j4.anchor_measurements,
        "derived_summary": sko_j4.derived_summary,
    }).encode("utf-8"))

    def eval_dict(pred: Dict[str, float], subset: List[str]) -> Dict[str, float]:
        xs = [pred[km] for km in subset]
        ys = [e_rastogi[km] for km in subset]
        return {
            "rmse": round(rmse(xs, ys), 4),
            "pearson_r": round(pearson(xs, ys), 4),
            "spearman_rho": round(spearman(xs, ys), 4),
        }

    return {
        "reads_parsed": {
            "jolma2013_c1": n_j1, "jolma2013_c3": n_j3, "jolma2013_c4": n_j4,
            "yin2017_c4": n_y4, "rastogi2018_r0": n_r0, "rastogi2018_r1": n_r1,
        },
        "n_eval_all": len(eval_all),
        "n_eval_ebox_neighbors": len(ebox_neighbors),
        "raw_scale_slopes_vs_rastogi_r1": {
            "jolma2013_c3_to_r1_slope": round(fit_j3[0], 4),
            "jolma2013_c4_to_r1_slope": round(fit_j4[0], 4),
            "yin2017_c4_to_r1_slope": round(fit_y4[0], 4),
        },
        "cross_lab_correlations_all_6mers": {
            "jolma2013_vs_yin2017_same_barcode": round(r_jolma_yin, 4),
            "jolma2013_vs_rastogi2018_independent": round(r_jolma_rastogi, 4),
            "yin2017_vs_rastogi2018_independent": round(r_yin_rastogi, 4),
        },
        "predict_independent_rastogi2018_ebox_neighbors": {
            "Arch0_PFM_uncalibrated": eval_dict(pred_pfm_uncal, ebox_neighbors),
            "Arch0_PFM_anchor_calibrated": eval_dict(pred_pfm_cal, ebox_neighbors),
            "Arch1_RawSELEX_uncalibrated": eval_dict(pred_raw_uncal, ebox_neighbors),
            "Arch2_SKO_anchor_calibrated": eval_dict(pred_sko_cal, ebox_neighbors),
        },
        "predict_independent_rastogi2018_top150_plus_bg150": {
            "Arch0_PFM_uncalibrated": eval_dict(pred_pfm_uncal, eval_top_plus_bg),
            "Arch0_PFM_anchor_calibrated": eval_dict(pred_pfm_cal, eval_top_plus_bg),
            "Arch1_RawSELEX_uncalibrated": eval_dict(pred_raw_uncal, eval_top_plus_bg),
            "Arch2_SKO_anchor_calibrated": eval_dict(pred_sko_cal, eval_top_plus_bg),
        },
        "real_storage_overhead": {
            "primary_fastq_gz_bytes": primary_bytes,
            "inlined_methods_anchors_bytes": inlined_meta_bytes,
            "overhead_pct": round(100.0 * inlined_meta_bytes / primary_bytes, 4),
        },
    }


# ===========================================================================
# REAL CASE B: Multi-Lab Single-Protein DMS — Human PTEN (Matreyek + Mighell)
# ===========================================================================

def parse_pten_matreyek(path: str) -> Dict[str, Dict[str, object]]:
    out: Dict[str, Dict[str, object]] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            var = row["hgvs_pro"]
            if not var or var == "NA" or row["score"] in ("NA", ""):
                continue
            reps = []
            for k in [f"score{i}" for i in range(1, 9)]:
                if row.get(k) not in ("NA", "", None):
                    reps.append(float(row[k]))
            out[var] = {
                "score": float(row["score"]),
                "se": float(row["se"]) if row["se"] not in ("NA", "") else float("nan"),
                "expts": float(row["expts"]) if row["expts"] not in ("NA", "") else float(len(reps)),
                "reps": reps,
            }
    return out


def parse_pten_mighell(path: str) -> Dict[str, Dict[str, object]]:
    out: Dict[str, Dict[str, object]] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            var = row["hgvs_pro"]
            if not var or var == "NA" or row["score"] in ("NA", ""):
                continue
            a_sc = float(row["A_score"]) if row.get("A_score") not in ("NA", "", None) else None
            b_sc = float(row["B_score"]) if row.get("B_score") not in ("NA", "", None) else None
            out[var] = {
                "score": float(row["score"]),
                "se": float(row["SE"]) if row["SE"] not in ("NA", "") else float("nan"),
                "high_conf": row.get("High_conf") == "1.0",
                "a_score": a_sc,
                "b_score": b_sc,
            }
    return out


def run_real_case_pten_dms() -> Dict[str, object]:
    m_abund = parse_pten_matreyek("real_data/pten_matreyek_2018.csv")
    m_act = parse_pten_mighell("real_data/pten_mighell_2018.csv")
    common = sorted(set(m_abund.keys()) & set(m_act.keys()))

    # 1. Empirical P2 within-lab reproducibility ceilings directly from real replicate columns!
    # Matreyek: median split-half replicate SD across variants with >=4 replicates
    mat_rep_diffs = []
    for v in common:
        reps = m_abund[v]["reps"]
        if len(reps) >= 4:
            half = len(reps) // 2
            mat_rep_diffs.append(abs(statistics.mean(reps[:half]) - statistics.mean(reps[half:])))
    p2_matreyek_mad = statistics.median(mat_rep_diffs)
    p2_matreyek_se_med = statistics.median(m_abund[v]["se"] for v in common if not math.isnan(m_abund[v]["se"]))

    # Mighell: independent library A vs library B replicate correlation & MAD!
    ab_pairs = [(m_act[v]["a_score"], m_act[v]["b_score"]) for v in common if m_act[v]["a_score"] is not None and m_act[v]["b_score"] is not None]
    p2_mighell_ab_r = pearson([p[0] for p in ab_pairs], [p[1] for p in ab_pairs])
    p2_mighell_ab_mad = statistics.median(abs(a - b) for a, b in ab_pairs)
    p2_mighell_se_med = statistics.median(m_act[v]["se"] for v in common if not math.isnan(m_act[v]["se"]))

    # 2. Anchor calibration onto shared [0 = nonsense/null, 1 = synonymous/WT] physical scale!
    # Use nonsense variants (p.*Ter) as null=0 anchors and synonymous/WT-like top-tail controls as 1.0 anchors.
    nonsense = [v for v in common if v.endswith("Ter") and m_act[v]["high_conf"]]
    # Estimate null & WT scale strictly from biologically defined control classes (nonsense vs synonymous/WT):
    # Matreyek is already anchored WT=1.0, nonsense≈0.0; calibrate Mighell onto the same [0, 1] scale
    # using nonsense median (0.0) and WT/synonymous median (Mighell WT = 0.0 -> 1.0)!
    mig_null_med = statistics.median(m_act[v]["score"] for v in nonsense)
    mat_null_med = statistics.median(m_abund[v]["score"] for v in nonsense)
    # Synonymous or benign-like C-terminal tail / WT reference (Mighell defines WT score = 0.0)
    mig_wt_ref = 0.0
    mat_wt_ref = 1.0
    # Affine transform mapping Mighell -> [0=null, 1=WT]:
    mig_cal = {v: (m_act[v]["score"] - mig_null_med) / (mig_wt_ref - mig_null_med) for v in common}
    mat_cal = {v: (m_abund[v]["score"] - mat_null_med) / (mat_wt_ref - mat_null_med) for v in common}
    # Propagate Mighell SE to calibrated [0, 1] scale
    mig_scale = abs(mig_wt_ref - mig_null_med)
    mat_scale = abs(mat_wt_ref - mat_null_med)

    # 3. 4-Quadrant Open-World H_split detection vs Naive Single-Axis Merge (Arch 1 / Arch 4)!
    # Compute z-score of (mat_cal - mig_cal) using real per-variant SEs + P2 floor
    z_divergences: Dict[str, float] = {}
    h_split_abundant_dead: List[str] = []
    for v in common:
        se1 = m_abund[v]["se"] / mat_scale if not math.isnan(m_abund[v]["se"]) else p2_matreyek_se_med
        se2 = m_act[v]["se"] / mig_scale if not math.isnan(m_act[v]["se"]) else p2_mighell_se_med / mig_scale
        denom = math.sqrt(se1**2 + se2**2 + 0.08**2)  # include modest systematic P2 floor
        z = (mat_cal[v] - mig_cal[v]) / denom
        z_divergences[v] = z
        if z >= 3.0 and mat_cal[v] >= 0.65 and mig_cal[v] <= 0.25:
            h_split_abundant_dead.append(v)

    # Inspect iconic PTEN catalytic active-site mutants (P-loop 123-130 + WPD-loop Asp92)
    iconic_catalytic = ["p.Cys124Ser", "p.Gly129Glu", "p.Arg130Gly", "p.Asp92Ala"]
    iconic_audit = {}
    for v in iconic_catalytic:
        if v in common:
            naive_avg_raw = 0.5 * (m_abund[v]["score"] + m_act[v]["score"])
            single_axis_cal_avg = 0.5 * (mat_cal[v] + mig_cal[v])
            iconic_audit[v] = {
                "matreyek_abundance_cal": round(mat_cal[v], 3),
                "mighell_activity_cal": round(mig_cal[v], 3),
                "divergence_z": round(z_divergences[v], 2),
                "naive_single_axis_merge": round(single_axis_cal_avg, 3),
                "sko_status": "H_split(abundant_yet_catalytically_dead)" if v in h_split_abundant_dead else "H_agree",
                "naive_uncal_raw_avg": round(naive_avg_raw, 3),
            }

    # Check enrichment of catalytic P-loop (residues 123-130) inside SKO's detected H_split variants!
    def residue_pos(hgvs: str) -> int:
        digits = "".join(ch for ch in hgvs if ch.isdigit())
        return int(digits) if digits else -1

    ploop_total = [v for v in common if 123 <= residue_pos(v) <= 130]
    ploop_in_split = [v for v in h_split_abundant_dead if 123 <= residue_pos(v) <= 130]

    # 4. Real F23 Powered-Null vs Low-Power Audit directly from Mighell High_conf & Matreyek expts/SE
    low_power_mighell = [v for v in common if not m_act[v]["high_conf"]]
    low_power_matreyek = [v for v in common if m_abund[v]["expts"] <= 2 or (not math.isnan(m_abund[v]["se"]) and m_abund[v]["se"] > 0.25)]
    # Variants that appear "normal" (cal > 0.6) in Mighell yet are NOT high-confidence (cannot be called powered benign!)
    unpowered_apparent_normal = [v for v in low_power_mighell if mig_cal[v] > 0.6]

    # 5. Real Audience-of-1 Residual Compilation on all 4,058 PTEN variants (budget B = 20)!
    budget = 20
    ev_means = {v: mig_cal[v] for v in common}
    ev_stds = {
        v: (m_act[v]["se"] / mig_scale if not math.isnan(m_act[v]["se"]) else 0.5)
        for v in common
    }
    src_hash = sha256_hex("PTEN_Matreyek2018_Mighell2018_SKO")

    # Agent 1 (Folding/Mechanism Biophysicist): prior = Matreyek abundance!
    # Cares about squared discrepancy between protein abundance and catalytic activity (finding catalytic sites!).
    prior_bio = mat_cal
    def gain_bio(v: str, prior_mu: float, mu: float, sd: float) -> float:
        return (mu - prior_mu) ** 2

    # Agent 2 (Clinical Geneticist): prior = Matreyek abundance (if they only had VAMP-seq!);
    # 10:1 asymmetric loss on missing catalytically dead LOF (mu < 0.25) when prior looks normal (prior_mu >= 0.65)!
    prior_clin = mat_cal
    def gain_clin(v: str, prior_mu: float, mu: float, sd: float) -> float:
        return 10.0 if (mu < 0.25 and prior_mu >= 0.65) else 0.0

    # Agent 3 (Experimental Planner): wants highest measurement variance (SE^2) variants for Cycle 2 re-assay!
    prior_plan = {v: 0.5 for v in common}
    def gain_plan(v: str, prior_mu: float, mu: float, sd: float) -> float:
        return sd ** 2

    aud_results = {}
    for mode in ["broadcast", "sycophantic", "residual"]:
        vb = compile_audience_of_one(ev_means, ev_stds, src_hash, prior_bio, gain_bio, budget, mode)
        vc = compile_audience_of_one(ev_means, ev_stds, src_hash, prior_clin, gain_clin, budget, mode)
        vp = compile_audience_of_one(ev_means, ev_stds, src_hash, prior_plan, gain_plan, budget, mode)

        # Measure exact regret/utility captured in the 20-variant attention budget!
        bio_captured = sum((ev_means[s.item_id] - prior_bio[s.item_id]) ** 2 for s in vb)
        clin_missed_path_caught = sum(1 for s in vc if ev_means[s.item_id] < 0.25 and prior_clin[s.item_id] >= 0.65)
        plan_var_captured = sum(ev_stds[s.item_id] ** 2 for s in vp)
        aud_results[mode] = {
            "biophysicist_split_sqerr_captured": round(bio_captured, 2),
            "clinician_hidden_catalytic_LOF_caught_of_20": clin_missed_path_caught,
            "planner_epistemic_var_captured": round(plan_var_captured, 2),
        }

    # Storage overhead check on real PTEN CSVs
    pten_bytes = (
        os.path.getsize("real_data/pten_matreyek_2018.csv")
        + os.path.getsize("real_data/pten_mighell_2018.csv")
    )

    return {
        "n_matreyek": len(m_abund),
        "n_mighell": len(m_act),
        "n_overlap": len(common),
        "n_nonsense_anchors": len(nonsense),
        "cross_lab_overall_pearson_r": round(pearson([mat_cal[v] for v in common], [mig_cal[v] for v in common]), 4),
        "cross_lab_overall_spearman_rho": round(spearman([mat_cal[v] for v in common], [mig_cal[v] for v in common]), 4),
        "p2_empirical_ceilings": {
            "matreyek_split_half_MAD": round(p2_matreyek_mad, 4),
            "matreyek_median_SE": round(p2_matreyek_se_med, 4),
            "mighell_libA_vs_libB_pearson_r": round(p2_mighell_ab_r, 4),
            "mighell_libA_vs_libB_MAD_raw": round(p2_mighell_ab_mad, 4),
            "mighell_median_SE_calibrated": round(p2_mighell_se_med / mig_scale, 4),
        },
        "h_split_detection": {
            "n_abundant_yet_catalytically_dead_z_ge_3": len(h_split_abundant_dead),
            "ploop_residues_123_130_total": len(ploop_total),
            "ploop_residues_123_130_flagged_H_split": len(ploop_in_split),
            "ploop_enrichment_rate": round(len(ploop_in_split) / max(1, len(ploop_total)), 3),
            "non_ploop_H_split_rate": round((len(h_split_abundant_dead) - len(ploop_in_split)) / max(1, len(common) - len(ploop_total)), 3),
            "iconic_catalytic_mutants": iconic_audit,
        },
        "f23_low_power_audit": {
            "mighell_low_conf_variants": len(low_power_mighell),
            "matreyek_low_rep_or_high_SE_variants": len(low_power_matreyek),
            "mighell_unpowered_apparent_normal_F23_trap": len(unpowered_apparent_normal),
        },
        "audience_of_one_budget_20_real_pten": aud_results,
        "real_pten_primary_csv_bytes": pten_bytes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Track-2 real MAX SELEX and PTEN DMS benchmark")
    parser.add_argument("--download", action="store_true", help="Download public ENA/MaveDB datasets into real_data/")
    args = parser.parse_args()
    if args.download:
        download_real_datasets()

    os.chdir(REPO_ROOT)
    out = {
        "real_case_A_MAX_multi_lab_SELEX": run_real_case_max_selex(),
        "real_case_B_PTEN_multi_lab_DMS": run_real_case_pten_dms(),
    }
    results_dir = REPO_ROOT / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    with open(results_dir / "RESULTS_REAL_L2.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=== REAL CASE A: HUMAN MAX MULTI-LAB SELEX (Jolma 2013 + Yin 2017 -> Independent Rastogi 2018) ===")
    a = out["real_case_A_MAX_multi_lab_SELEX"]
    print(f"  Reads parsed: {a['reads_parsed']}")
    print(f"  Empirical scale slopes vs Rastogi R1: {a['raw_scale_slopes_vs_rastogi_r1']}")
    print(f"  Cross-lab 6-mer correlations (n={a['n_eval_all']}): {a['cross_lab_correlations_all_6mers']}")
    print(f"  Storage overhead (inlined methods+anchors vs real FASTQ.gz): {a['real_storage_overhead']['overhead_pct']}%")
    print(f"  Predicting INDEPENDENT Lab 3 (Rastogi 2018 R1/R0) on E-box <=2mm neighborhood (n={a['n_eval_ebox_neighbors']}):")
    for k, v in a["predict_independent_rastogi2018_ebox_neighbors"].items():
        print(f"    {k:<32} RMSE={v['rmse']:.4f} | r={v['pearson_r']:.4f} | rho={v['spearman_rho']:.4f}")
    print("  Predicting INDEPENDENT Lab 3 (Rastogi 2018 R1/R0) on Top-150 + Bottom-150 6-mers:")
    for k, v in a["predict_independent_rastogi2018_top150_plus_bg150"].items():
        print(f"    {k:<32} RMSE={v['rmse']:.4f} | r={v['pearson_r']:.4f} | rho={v['spearman_rho']:.4f}")

    print("\n=== REAL CASE B: HUMAN PTEN MULTI-LAB DMS (Matreyek 2018 Abundance + Mighell 2018 Phosphatase) ===")
    b = out["real_case_B_PTEN_multi_lab_DMS"]
    print(f"  Overlap: {b['n_overlap']} shared variants (Matreyek={b['n_matreyek']}, Mighell={b['n_mighell']})")
    print(f"  Overall cross-lab correlation: r={b['cross_lab_overall_pearson_r']}, rho={b['cross_lab_overall_spearman_rho']}")
    print(f"  Empirical P2 ceilings: {b['p2_empirical_ceilings']}")
    hs = b["h_split_detection"]
    print(f"  H_split detected (z>=3, abundant yet catalytically dead): {hs['n_abundant_yet_catalytically_dead_z_ge_3']} variants")
    print(f"    Active-site P-loop (123-130) H_split rate = {hs['ploop_enrichment_rate']*100:.1f}% ({hs['ploop_residues_123_130_flagged_H_split']}/{hs['ploop_residues_123_130_total']}) vs rest of protein = {hs['non_ploop_H_split_rate']*100:.1f}%")
    for v, info in hs["iconic_catalytic_mutants"].items():
        print(f"    {v:<12}: Abund={info['matreyek_abundance_cal']:.2f}, Act={info['mighell_activity_cal']:.2f}, z={info['divergence_z']:.1f} | NaiveMerge={info['naive_single_axis_merge']:.2f} | SKO={info['sko_status']}")
    print(f"  F23 low-power audit: {b['f23_low_power_audit']}")
    print("  Audience-of-1 Compilation on 4,058 real PTEN variants (Attention Budget B=20):")
    for mode, vals in b["audience_of_one_budget_20_real_pten"].items():
        print(f"    {mode:<12}: BiophysSqErrCaptured={vals['biophysicist_split_sqerr_captured']:>6.2f} | HiddenCatalyticLOF_Caught={vals['clinician_hidden_catalytic_LOF_caught_of_20']:>2d}/20 | PlannerVarCaptured={vals['planner_epistemic_var_captured']:>6.2f}")


if __name__ == "__main__":
    main()
