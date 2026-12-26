# Distributed Science (`jutaipal/composable-science`)

> **Branch note (`recovered-backup`):** This branch is a complete, independently re-executed and compiler-verified backup reconstruction of `jutaipal/composable-science` recovered from the verbatim transcript of paused remote session `e29ce0a5-fd42-4581-8aef-a9604331e65d` (*"Review optimal scientific..."*). See [`RECOVERY_NOTE.md`](RECOVERY_NOTE.md). `main` is deliberately left untouched so the original unpushed remote commit (`56318ea`) can still be pushed after the remote-agent daily reset; all 16 verbatim user prompts are archived on the `prompts` branch (`0472c56`).

**Distributed Science** investigates and builds formally validated communication, verification, and evidence-composition protocols for heterogeneous scientific agents (humans, AI models, and automated laboratories) operating without a central oracle.

This is **not** an LLM chat-swarm orchestration harness. It treats scientific publishing as the inter-agent communication protocol of science: a **strictly value-free, content-addressed, anchor-calibrated, composable Evidence & Derivation DAG**, with **Audience-of-1 anti-sycophantic residual compilation** and explicit values/loss functions pushed strictly to the query and allocation boundary.

---

## Repository Contents

- [`DOCTRINE.md`](DOCTRINE.md) — Levels 0–6 architecture, strict fact–value separation, inverted 4-layer Knowledge Object (`PureTransforms(ImmutableData + Provenance)`), dual references, and borrowed-analogy limits.
- [`PROBLEMS.md`](PROBLEMS.md) — Structural claims (`S1`–`S6`), binding falsifiers, explicit scope boundaries (`L3–L5` fog, `L7` clinical privacy, institutional lock-in), and practical integration targets.
- [`REFERENCES.md`](REFERENCES.md) — Honest originality audit (what was already known in Blackwell 1951/1953, Cochran 1953/1977, Jeffrey 1956, Nissen et al. 2016, Merton 1942 vs. newly sharpened/verified contributions) and full bibliography.
- [`AGENTS.md`](AGENTS.md) — Agent operating rules and strict Lean 4 verification policy.
- [`FormalDistributedScience.lean`](FormalDistributedScience.lean) — **22/22 compiler-verified Lean 4.37.1 theorems** (zero `sorry`, zero external dependencies, standard axioms `[propext, Classical.choice, Quot.sound]` only).
- [`sko_core.py`](sko_core.py) — Executable SKO core: SHA-256 content addressing, optimal fetch-reference planner ($k_{\text{fetch}}^\star$), RFC 6962-style Merkle transparency log, dual-reference DAG (`refines`/`invalidates`/`contradicts`), `unroll()`, provenance- & anchor-checked `merge()`, and Audience-of-1 residual compiler.
- [`benchmark_l2_synthetic.py`](benchmark_l2_synthetic.py) & [`RESULTS_TRACK1.json`](RESULTS_TRACK1.json) — Track 1 multi-seed synthetic L2 benchmark (30 seeds).
- [`test_and_ablate.py`](test_and_ablate.py) & [`RESULTS_ABLATION.json`](RESULTS_ABLATION.json) — Core SKO invariant tests + 7-stage factorised mechanism ablation (including adversarial zero-oracle anchor self-QC).
- [`benchmark_real_l2.py`](benchmark_real_l2.py) & [`RESULTS_REAL_L2.json`](RESULTS_REAL_L2.json) — Track 2 real public L2 biological benchmark on ENA human MAX SELEX (`ERP001824`, `PRJEB14744`, `PRJEB25690`) and MaveDB human PTEN DMS (`urn:mavedb:00000013-a-1`, `urn:mavedb:00000054-a-1`).

---

## 1. Machine-Checked Lean 4.37.1 Laws (`FormalDistributedScience.lean`, 22/22 Proved)

| Group | Theorems Proved (Zero `sorry`) | Core Formal Result |
|---|---|---|
| **T1. Reference-Count Law** | `inline_beats_fetch_below_threshold`, `threshold_fetch_policy_globally_optimal`, `verification_survival_strictly_decays_with_fetch_hops`, `missing_identity_reference_blinds_dependence` | Pointwise inlining iff $c_{\text{store}} s_j < \gamma_j + L p_j$ globally minimizes cost across all $2^d$ subsets; external fetch hops decay survival strictly; omitting 32-byte identity hashes blinds shared-provenance dependence (`F08`/`F17`). |
| **T2. Blackwell & Fact–Value** | `binary_verdict_publication_strictly_suboptimal`, `sufficient_evidence_weakly_dominates_any_garbling`, `pfm_marginals_collapse_dinucleotide_interaction`, `fact_value_separation_zero_regret_boundary` | Binary verdicts incur strictly positive Bayes regret across heterogeneous losses; PFM marginals collapse dinucleotide interactions; value-free evidence + boundary loss evaluation achieves zero regret simultaneously for all agents. |
| **T3. Audience-of-1** | `audience_of_one_strictly_dominates_broadcast`, `anti_sycophancy_strictly_beats_confirmation`, `sycophantic_personalization_worse_than_broadcast` | Per-reader residual compilation strictly beats every static 1-to-$N$ broadcast; anti-sycophancy strictly beats prior confirmation (`F30`); sycophantic personalization can be strictly worse than static broadcast. |
| **T4. Negative Results** | `selective_publication_positive_drift_on_false_claim`, `complete_negative_publication_restores_negative_drift`, `low_power_dropout_distinct_from_powered_null` | Below critical $p_-^\star$, expected log-odds drift on false claims is strictly positive (Nissen et al. 2016); denominator-complete emission restores negative drift; low-power dropout is strictly distinct from a powered null (`F23`). |
| **T5. Anchored Merge & `H_split`** | `unanchored_relative_merge_nonidentifiable`, `anchored_merge_uniquely_identifies_ranking`, `shared_anchors_detect_silent_contamination`, `closed_two_way_update_fails_context_split` | Unanchored cross-lab merge is non-identifiable; shared physical anchors uniquely identify calibration and catch silent contamination ($a \le 0$) without a human oracle; closed 2-way merging fails on context-split truth (`H_split`). |
| **T6. Dual Refs & Multi-Lab Law** | `dual_reference_dominates_frozen_and_mutable`, `single_lab_optimal_when_no_systematic_bias`, `multi_lab_breaks_single_lab_bias_floor`, `optimal_lab_width_equality_iff` | Dual-ref DAG strictly dominates frozen-only and mutable-in-place refs; replication wastes setup cost $\alpha$ when $\tau^2 = 0$, breaks the single-lab floor when $\tau^2 > 0$, and uniquely minimizes MSE at $w_{\text{lab}}^\star = \sqrt{(\alpha/\beta)(\sigma^2/\tau^2)}$ (Cochran 1953/1977). |

---

## 2. Verified Empirical Results

### Track 1 — Controlled Synthetic L2 Benchmarks (`RESULTS_TRACK1.json`, `RESULTS_ABLATION.json`, 30 Seeds)

- **Exp 1 (Optimal Reference Count & Multi-Lab Law):**
  - 500 MB primary object + 14 dependencies: optimal $k_{\text{fetch}}^\star = 2$ (only `ref_genome_hg38` and `upstream_raw_fastq` stay external; 12 methods/code/anchors/summaries inlined at **6.13%** storage overhead), total cost **3.42** vs. **121.90** (all fetch, $k=14$) and **86.22** (all inline, $k=0$), verification survival **98.5%** vs. **49.3%**.
  - Multi-lab allocation ($\alpha=5\times10^4, \beta=1, \tau^2=0.04, \sigma^2=4.0, C=10^6$): closed-form $M^\star = 19.14$ matches integer grid search $M^\star = 19$, cutting MSE **18.3×** vs. single lab (`0.00219` vs. `0.04000`).

- **Exp 2 (L2A Single-TF HT-SELEX — 5 Competing Architectures, 30 Seeds):**

| Architecture | DBD RMSE | Spearman | FL-Split RMSE | Taint Dropped | Shared-Lib (`LIB_X`) | Split Detected |
|---|---:|---:|---:|---:|---:|---:|
| Arch 0: Prose + PFM | `1.1192` | `0.8275` | `2.1898` | 0% | 0% | 0% |
| Arch 1: Raw Data + API (uncalibrated) | `0.7033` | `0.9623` | `1.4305` | 0% | 0% | 0% |
| **Arch 2: Self-Contained SKO** | **`0.1631`** | **`0.9955`** | **`0.0725`** | **100%** | **100%** | **100%** |
| Arch 3: Structured Claim Graph | `0.8567` | `0.9377` | `1.1188` | 100% | 0% | 100% |
| Arch 4: Shared Living Model (PRs) | `0.5009` | `0.9681` | `1.4013` | 100% | 0% | 0% |

- **Factorised Mechanism Ablation (30 Seeds, `RESULTS_ABLATION.json`):**
  - `0_pfm_prose`: DBD `1.1192` | FL `2.1898`
  - `1_raw_uncalibrated_pool`: DBD `0.7033` | FL `1.4305`
  - `2_raw_plus_physical_anchors` *(without QC, inverting contaminated negative-slope lab amplifies noise)*: DBD `1.5718` | FL `2.4814`
  - `3_plus_invalidation_dag` (`LOT_BAD` dropped): DBD `0.5009` | FL `1.4013`
  - `4_plus_h_split_branching`: DBD `0.2025` | FL `0.0725`
  - `5_plus_identity_hash_dep_weight` (`LIB_X` downweighted): DBD **`0.1631`** | FL **`0.0725`**
  - `6_adversarial_no_manual_qc_edge` *(zero manual QC edge — relies purely on shared-anchor self-QC)*: DBD **`0.1631`** | FL **`0.0725`** (100% identical to manual invalidation!)

- **Exp 3 (L2B DMS & F12 Phase Transition):**
  - Nonlinear sigmoid cross-lab DMS merge RMSE: **`1.9408`** (naive) → **`0.3223`** (anchor-calibrated SKO); additive singles-only epistasis RMSE `0.9979`.
  - Low-depth dropout miscalled neutral (`F23`): **`80.9%`** (naive) → **`0.0%`** (power-gated SKO).
  - Negative-result phase transition (`F12`): critical $p_-^\star = 0.0937$; false canonization drops from **`74.6%`** ($p_- = 0.02$) → **`25.0%`** ($p_- = 0.09$) → **`0.4%`** ($p_- = 0.25$) → **`0.0%`** ($p_- = 1.00$).

- **Exp 4 (Audience-of-1 Residual Compilation, Budget $B = 8$, 30 Seeds):**
  - Static 1-to-$N$ Broadcast total unseen loss: **`83.88`** (Biophys `24.55`, Clinician `40.89`, Planner `18.45`)
  - Sycophantic Audience-of-1: **`151.19`** (**1.8× worse than static broadcast!**)
  - **Anti-Sycophantic Residual Audience-of-1:** **`13.32`** (**6.3× better than broadcast, 11.4× better than sycophantic**)

---

### Track 2 — Real Public Multi-Lab L2 Biology (`RESULTS_REAL_L2.json`)

#### Case A — Real Multi-Lab Human MAX SELEX (Jolma 2013 `ERP001824` / Yin 2017 `PRJEB14744` / Rastogi 2018 `PRJEB25690`)
- **Metadata overhead:** 4.77 MB Jolma FASTQ.gz vs. 278 B compact provenance/anchor manifest (**0.0058%** overhead).
- **Real shared-provenance dependence (`F08`/`F17`):** Across 2,080 canonical 6-mers, Jolma 2013 and Yin 2017 (sharing the `TGACCT20NGA` library design) correlate at **`r = 0.9896`**, whereas both correlate with independent Lab 3 (Rastogi 2018, 16N) at **`r = 0.6145`** and **`r = 0.6074`**.
- **Prospective prediction of independent Lab 3 (Rastogi R1/R0) on 72 held-out E-box ≤ 2-mismatch 6-mers (calibrated on 10 separate anchor 6-mers):**

| Architecture | RMSE vs. Rastogi R1/R0 | Pearson $r$ | Spearman $\rho$ |
|---|---:|---:|---:|
| Arch 0: Seed-matched PFM (uncalibrated) | `3.3762` | `0.6149` | `0.4445` |
| Arch 0: Seed-matched PFM (+ 10 anchors) | `0.4024` | `0.6149` | `0.4445` |
| Arch 1: Raw SELEX pool (uncalibrated) | `0.9516` | `0.6834` | `0.4669` |
| **Arch 2: Anchor-calibrated SKO** | **`0.2510`** | **`0.6834`** | **`0.4669`** |

#### Case B — Real Multi-Lab Human PTEN DMS (Matreyek 2018 `urn:mavedb:00000013-a-1` vs. Mighell 2018 `urn:mavedb:00000054-a-1`, 4,058 Overlapping Variants)
- **Empirical `P2` ceilings vs. cross-lab divergence:** Mighell within-lab Lib A/B replicate **`r = 0.7429`** (calibrated median SE `0.0536`; Matreyek median SE `0.0738`), yet cross-lab abundance-vs-activity correlation is only **`r = 0.4473`**. Metadata overhead: **6.2%** (151 KB JSON vs. 2.44 MB CSV).
- **Unsupervised catalytic P-loop discovery via `H_split` ($z \ge 3$, zero structural priors):** Flags **50.0% (39/78)** of catalytic P-loop variants (residues 123–130) vs. **7.2%** outside the P-loop (**6.96× enrichment**), flagging all four canonical active-site variants (`p.Cys124Ser` $z=9.40$, `p.Asp92Ala` $z=6.14$, `p.Gly129Glu` $z=5.60$, and `p.Arg130Gly` $z=4.53$).
- **Real `F23` low-power trap:** **195** PTEN variants score as "normal" ($> 0.6$ calibrated) in Mighell yet fail `High_conf`.
- **Audience-of-1 residual compilation on all 4,058 PTEN variants ($B = 20$):**

| Compiler Mode | Biophysicist `H_split` $z$-Sum | Clinician Hidden Catalytic LOF Caught | Lab Planner Variance Captured |
|---|---:|---:|---:|
| 1-to-$N$ Static Broadcast | `37.31` | `0 / 20` | `0.430` |
| Sycophantic Audience-of-1 | `0.07` | `0 / 20` | `0.015` |
| **Anti-Sycophantic Residual Audience-of-1** | **`129.54` (3.5×)** | **`20 / 20`** | **`6.524` (15.2×)** |

---

## 3. Reproduction

```bash
# 1. Verify all 22 Lean 4.37.1 theorems (zero sorry, standard axioms only)
lean FormalDistributedScience.lean

# 2. Run Track 1 synthetic L2 benchmark (30 seeds) and factorised ablation + invariant tests
python3 benchmark_l2_synthetic.py
python3 test_and_ablate.py

# 3. Run Track 2 real public L2 biological benchmark (downloads live ENA MAX + MaveDB PTEN)
python3 benchmark_real_l2.py --download
```
