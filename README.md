# Distributed Science (`jutaipal/composable-science`)

> **Provenance notice:** AI-generated repository developed from concept-level mission guidance by J. Taipale. Verbatim user prompts are recorded on the [`prompts`](../../tree/prompts) branch; apart from those prompts, all text, Lean 4 proofs, and Python code were written by an AI assistant. Claims carry explicit status labels and falsifiers and should be verified directly against the Lean 4 compiler and executable benchmarks.

Formally validated theory and executable prototypes for **distributed scientific communication and multi-agent discovery**: how heterogeneous agents (humans, predictive models, and automated laboratories) exchange evidence, optimize reference structure, calibrate across labs, preserve negative results, resolve conflicts without a central oracle, and compile prose only on demand for an audience of 1.

This repository sits alongside:
- [`jutaipal/reasoning_helper`](https://github.com/jutaipal/reasoning_helper) — single-agent epistemology, reasoning failure modes (`F01–F42`), and optimal active learning ($w^\star, R^\star$).
- [`jutaipal/solving-biology`](https://github.com/jutaipal/solving-biology) — L1–L7 biological campaign plan applying wide active learning and command by intent.
- [`jutaipal/self-abstracting-networks`](https://github.com/jutaipal/self-abstracting-networks) & [`jutaipal/TFin3D`](https://github.com/jutaipal/TFin3D) — practical gene-expression and TF–DNA structural/binding benchmarks.

---

## Core thesis

Traditional scientific publishing treats a publication as a **1-to-$N$ static prose broadcast** that entangles value-free facts with unstated loss functions, hides the selection denominator, cites methods externally until they rot, and forces science to run at human reading/writing speed.

Formally and empirically, the optimal communication architecture separates two orthogonal layers:

1. **A strictly value-free, self-contained, composable Evidence DAG** (machine-native, content-addressed, append-only):
   - Immutable raw/minimally-lossy primary observations at the core (never trapped inside short-lived code runtimes).
   - Methods, protocols, code, matched nulls, and physical calibration anchors **inlined by value** whenever $c_{\text{store}} s_j < \gamma_j + L_{\text{fail}} p_j$ (minimizing external **fetch-references** $k^\star_{\text{fetch}}$), paired with **100% 32-byte cryptographic identity-references** for dependence/leakage detection (`F08`, `F17`) and transitive invalidation propagation (`F40`).
   - **Dual references:** pinned cryptographic hashes for exact historical auditability + append-only typed inheritance edges (`refines`, `invalidates`, `contradicts`, `H_split`) resolved by explicit policy without a central oracle.
   - **Signed Merkle transparency log** proving prospective prediction timestamps ($t_{\text{pred}} < t_{\text{test}}$) without blockchain tokens or global total-order consensus.
2. **An Audience-of-1 anti-sycophantic residual compiler at the query/decision boundary:**
   - Values and philosophical priors are *not* facts and never enter the Evidence DAG. Each consumer (human, clinician, AI learner, lab planner) supplies its own prior $K_i$, loss function $L_i$, and attention budget $B_i$ at read time.
   - The compiler spends attention strictly on **decision-relevant residuals** (maximum surprise / regret reduction against $K_i$), anchoring every emitted claim back to the immutable DAG for deterministic `unroll()`.

---

## Repository contents

| Path | Role | Verification |
|---|---|---|
| [DOCTRINE.md](DOCTRINE.md) | Levels 0–5 abstraction hierarchy, fact–value separation, reference-count law, analogy boundaries | Conceptual specification |
| [PROBLEMS.md](PROBLEMS.md) | Open problems in distributed scientific communication (stated with recognition conditions) | Open research agenda |
| [REFERENCES.md](REFERENCES.md) | Prior work, Mertonian norms comparison, originality audit, and full bibliography | Provenance & attribution |
| [AGENTS.md](AGENTS.md) | Guidelines for agents extending or auditing this repository | Operational rules |
| [lean/FormalDistributedScience.lean](lean/FormalDistributedScience.lean) | **22 compiler-verified Lean 4.37.1 theorems** (zero `sorry`, standard axioms only) | `lean lean/FormalDistributedScience.lean` |
| [src/sko_core.py](src/sko_core.py) | Executable SKO engine: SHA-256 objects, $k^\star_{\text{fetch}}$ planner, Merkle log, dual-ref DAG, `unroll()`, anchored `merge()`, Audience-of-1 compiler | `python3 benchmarks/test_and_ablate.py` |
| [benchmarks/benchmark_l2_synthetic.py](benchmarks/benchmark_l2_synthetic.py) | **Track 1** synthetic L2 multi-lab SELEX + DMS benchmark comparing 5 architectures (30 seeds) | [results/RESULTS_TRACK1.json](results/RESULTS_TRACK1.json) |
| [benchmarks/test_and_ablate.py](benchmarks/test_and_ablate.py) | Factorised mechanism ablation + silent-contamination adversarial test + unit invariants | Exit code 0 |
| [benchmarks/benchmark_real_l2.py](benchmarks/benchmark_real_l2.py) | **Track 2** real public biological data: human **MAX** SELEX (3 labs) & human **PTEN** DMS (2 labs, 4,058 variants) | [results/RESULTS_REAL_L2.json](results/RESULTS_REAL_L2.json) |

---

## 1. Compiler-verified formal laws (`FormalDistributedScience.lean`)

Verified in pure **Lean 4.37.1** (zero external dependencies, zero `sorry`, standard axioms `propext`, `Classical.choice`, `Quot.sound` only). Several underlying mathematical principles are established in separate prior literatures—see [REFERENCES.md](REFERENCES.md) for a full originality audit and comparison against Mertonian norms (Merton 1942):

| Law | Key theorems | Result & prior-work attribution |
|---|---|---|
| **T1. Optimal reference count** | `threshold_fetch_policy_globally_optimal`, `verification_survival_strictly_decays_with_fetch_hops`, `missing_identity_reference_blinds_dependence` | Across all $2^d$ subsets, inlining iff $c_{\text{store}} s_j < \gamma_j + L p_j$ globally minimizes cost; external fetch hops decay survival as $(1-p)^k$ (cf. reference rot in Klein et al. 2014; Jones et al. 2016); dropping 32-byte identity hashes blinds `merge()` to shared-source correlation (`F08`/`F17`). |
| **T2. Blackwell sufficiency & PFM loss** | `binary_verdict_publication_strictly_suboptimal`, `sufficient_evidence_zero_regret`, `pfm_marginals_collapse_dinucleotide_interaction` | Formalizes Blackwell (1951, 1953), Jeffrey (1956), and Andrews & Shapiro (2021): any binary verdict rule incurs strictly positive regret across heterogeneous loss functions (fact–value entanglement); single-position PFM marginals collapse dinucleotide interactions (`F03`; cf. Jolma et al. 2013). |
| **T3. Audience-of-1 compilation** | `audience_of_one_strictly_dominates_broadcast`, `anti_sycophancy_strictly_beats_confirmation` | Per-reader compilation strictly dominates any 1-to-$N$ static broadcast for heterogeneous readers (cf. Lehmann & Goodman 2000; Lindley 1956); anti-sycophantic residual ranking strictly beats prior-confirming views (`F30`; cf. Sharma et al. 2024). |
| **T4. Negative-result phase transition** | `selective_publication_positive_drift_on_false_claim`, `complete_negative_publication_restores_negative_drift` | Machine-verifies Nissen et al. (2016) (*eLife*): below critical negative-publication rate $p_-^\star$, expected log-odds drift on *false* claims is strictly positive; complete denominator emission ($p_- = 1$) restores negative drift (`F12`, `P22`). |
| **T5. Anchored merge & 4-quadrant split** | `unanchored_relative_merge_nonidentifiable`, `anchored_merge_uniquely_identifies_ranking`, `closed_two_way_update_fails_context_split` | Uncalibrated cross-lab relative scores are non-identifiable; a single shared physical anchor restores unique ranking (`P7`; cf. Maerkl & Quake 2007; Rube et al. 2022); closed 2-way updating fails on context-split truth (`H_split`, `F24`; cf. Matreyek et al. 2018; Mighell et al. 2018). |
| **T6. Dual refs & Multi-lab replication law** | `dual_reference_dominates_frozen_and_mutable`, `multi_lab_breaks_single_lab_bias_floor`, `optimal_lab_width_equality_iff` | Immutable DAG + append-only edges dominates frozen-only and mutable-in-place pointers (cf. Merkle 1987; RFC 6962; Kuhn & Dumontier 2014). Under lab systematic bias $\tau^2 > 0$ and budget $\alpha M + \beta B = C$, $\text{MSE}(M, B) = \tau^2/M + \sigma^2/B$ is uniquely minimized at $w_{\text{lab}}^\star = \sqrt{\frac{\alpha}{\beta}\frac{\sigma^2}{\tau^2}}$—applying Cochran's (1953/1977) classical two-stage optimal allocation to multi-lab replication. |

---

## 2. Empirical validation — Track 1 (Synthetic L2 ground truth, 30 seeds)

Five competing architectures evaluated head-to-head on multi-lab single-TF HT-SELEX (dinucleotide epistasis, different lab cycle powers, shared input library `LIB_X`, contaminated lot `LOT_BAD`, and DBD vs. Full-Length context split) and single-protein DMS (nonlinear sigmoid scales, double-mutant epistasis, low-depth dropout):

| Architecture | SELEX DBD RMSE | Spearman | FL-Split RMSE | Taint dropped | Shared-lib detected | Split detected |
|---|---:|---:|---:|---:|---:|---:|
| **Arch 0:** Prose + PFM | 0.9022 | 0.7759 | 2.0870 | 0% | 0% | 0% |
| **Arch 1:** Raw Data + API (uncalibrated) | 1.4949 | 0.9552 | 1.0051 | 0% | 0% | 0% |
| **Arch 2:** Self-Contained SKO | **0.0935** | **0.9798** | **0.1296** | **100%** | **100%** | **100%** |
| **Arch 3:** Structured Claim Graph | 0.5214 | 0.5150 | 0.7949 | 100% | 0% | 100% |
| **Arch 4:** Shared Living Model (PRs) | 0.1665 | 0.9620 | 1.6345 | 100% | 0% | 0% |

**Key findings from factorised ablation (`benchmarks/test_and_ablate.py`):**
- **Raw uncalibrated data (`1.50` RMSE) lost to PFM (`0.90`)** until shared physical calibration anchors were added (**4.6× drop** to `0.32`).
- Each SKO component earned a distinct reduction: `+Anchors` (`0.323`) → `+Invalidation DAG` (`0.183`) → `+H_split context split` (`0.145` DBD, `0.164` FL vs. `1.627`) → `+Identity-hash dependence weighting` (`0.123`).
- **Zero-oracle self-QC:** Even with *no* manual QC invalidation edge on contaminated Lab 3, shared physical anchors automatically caught and excluded it (`0.123` / `0.164`).
- **Reference-count sweep (500 MB primary + 14 dependencies):** Optimal $k^\star_{\text{fetch}} = 2$ (only multi-GB external genome/FASTQ stay external; 12 methods/code/anchors inlined at **6.14%** size overhead), cutting total cost **40.6×** (`126.3 → 3.11`) and raising verification survival from **41.2% → 98.5%**.
- **Multi-lab replication law:** Closed-form $M^\star = 19.14$ matches brute-force integer optimum ($M^\star = 19$), cutting MSE **18.3×** vs. single-lab spend at the same budget.
- **Audience-of-1 (budget $B=8$, 3 heterogeneous agents):** Total decision loss = **111.9** (anti-sycophantic residual) vs. **203.4** (1-to-$N$ static broadcast) vs. **277.4** (sycophantic AI — *worse than static PDFs*).

---

## 3. Empirical validation — Track 2 (Real public biological data)

### Case A — Human **MAX** multi-lab SELEX (`ERP001824` + `PRJEB14744` → independent `PRJEB25690`)
- **Real storage overhead:** Inlined methods + ENA provenance + calibration anchors = **0.0133%** of real Jolma 2013 FASTQ.gz files (4.7 MB).
- **Real shared-provenance dependence (`F08`/`F17`):** Jolma 2013 and Yin 2017 (same `TGACCT20NGA` library/barcode architecture) correlate at **$r = 0.9356$** across 2,071 6-mers, whereas both correlate with independent Bussemaker/Rastogi 2018 (16N SELEX-seq) at **$r = 0.6227$** and **$0.6695$**.
- **Predicting independent Lab 3 (Rastogi 2018 R1/R0) on held-out E-box ≤ 2-mismatch 6-mers ($n = 76$, calibrated strictly on 10 separate anchor 6-mers):**
  - `Arch0` Seed-matched PFM (uncalibrated): RMSE **4.8945**, $r = 0.388$ (anchor-calibrated: RMSE **0.8616**, $r = 0.388$)
  - `Arch1` Uncalibrated raw SELEX pool: RMSE **1.4772**, $r = 0.698$
  - `Arch2` Anchor-calibrated SKO: RMSE **0.2706**, $r = 0.705$ (**3.2× lower RMSE than calibrated PFM; 5.5× lower than uncalibrated raw SELEX**)

### Case B — Human **PTEN** multi-lab DMS (`urn:mavedb:00000013-a-1` + `urn:mavedb:00000054-a-1`, 4,058 shared variants)
- **Real storage overhead:** Complete MaveDB JSON metadata = **6.8%** of primary score CSVs (4.1 MB).
- **Empirical `P2` ceilings vs. cross-lab split:** Within-lab reproducibility is high (Mighell Lib A vs. B $r = 0.743$, calibrated median SE $= 0.054$; Matreyek median SE $= 0.074$), while overall abundance-vs-activity correlation is $r = 0.447$.
- **Unsupervised active-site discovery via `H_split`:** Flagging variants with abundance-vs-activity divergence $z \ge 3$ against empirical `P2` ceilings surfaces catalytic active-site mutants (**10.6× enrichment** in the P-loop residues 123–130: **30.8%** vs. **2.9%** elsewhere), catching `p.Cys124Ser` ($z = 8.2$, smeared to `0.43` by naive single-axis merge), `p.Asp92Ala` ($z = 6.0$, smeared to `0.58`), `p.Gly129Glu` ($z = 5.1$), and `p.Arg130Gly` ($z = 4.4$).
- **Real `F23` low-power trap:** **191 real PTEN variants** appear functionally normal (`> 0.6`) in Mighell yet are flagged low-confidence—not powered benign calls.
- **Audience-of-1 on 4,058 real PTEN variants (budget $B = 20$):** Anti-sycophantic residual compilation captures **4.9×** more `H_split` mechanistic signal for a biophysicist (`33.60` vs. `6.86`), **20/20** vs. **0/20** hidden catalytic LOF variants for a clinician, and **11.5×** more epistemic uncertainty variance for a lab planner (`1.84` vs. `0.16`).

---

## 4. Structural claims, status, and falsifiers

| # | Claim | Status | Binding falsifier / boundary |
|---|---|---|---|
| **D1** | Minimizing external fetch-references via $s_j < s^\star_j$ while keeping 100% 32-byte identity-references strictly dominates both all-reference citations and hash-free inlining. | *Proven (Lean 4 T1) + verified on MAX/PTEN* | Falsified for domains where metadata/code rivals primary data size ($s_{\text{meta}} \gtrsim S_0$) or where physical deduplication is unavailable across huge shared artifacts. |
| **D2** | Raw data alone fails cross-lab quantitative composition until paired with physical calibration anchors, provenance identity hashes, and open-world `H_split` handling. | *Proven (T5) + demonstrated on Track 1 & Track 2 (MAX, PTEN)* | Falsified if self-abstracting foundation models calibrate arbitrary unanchored cross-lab assays to empirical `P2` ceilings prospectively. |
| **D3** | Decentralized composable objects + append-only inheritance edges beat a single mutable Living Model whenever biological contexts diverge (`H_split`). | *Proven (T5c, T6a) + demonstrated on SELEX & PTEN* | Narrowed if Living Models become natively context-branching DAGs backed by immutable Evidence Atoms (converging with Arch 2). |
| **D4** | Audience-of-1 compilation wins *only* under anti-sycophantic residual ranking; sycophantic personalization is strictly worse than static 1-to-$N$ broadcast. | *Proven (T3) + demonstrated on Track 1 & real PTEN* | Falsified if real human readers fail to update beliefs from high-surprise residual views without narrative scaffolding. |
| **D5** | Under lab-specific systematic bias $\tau^2 > 0$, independent multi-lab replication with $w_{\text{lab}}^\star = \sqrt{\frac{\alpha}{\beta}\frac{\sigma^2}{\tau^2}}$ strictly breaks the single-lab MSE floor. | *Proven (Lean 4 T6b–d) + numerically verified* | Void when $\tau^2 = 0$ (zero systematic bias) or when all labs share the same systematic bias (correlated errors, `F08`). |

---

## Reproducing locally

```bash
# 1. Verify all 22 Lean 4 proofs (requires Lean 4.37+)
lean lean/FormalDistributedScience.lean

# 2. Run invariant tests and factorised L2 ablation (pure Python 3 stdlib)
python3 benchmarks/test_and_ablate.py

# 3. Run Track 1 synthetic multi-architecture benchmark (30 seeds)
python3 benchmarks/benchmark_l2_synthetic.py

# 4. Download real ENA MAX SELEX + MaveDB PTEN DMS data and run Track 2
python3 benchmarks/benchmark_real_l2.py --download
```

---

## Explicit scope boundaries (what is *not* claimed)

- **Not an LLM chat-swarm framework:** "Agents" means heterogeneous human, computational, and automated laboratory actors exchanging formally structured evidence.
- **Not solved for clinical privacy (`L7`):** Raw-data Evidence Atoms assume openly shareable L2 molecular data; differentially private / federated sufficient statistics for human patient data remain open ([PROBLEMS.md](PROBLEMS.md#p2-privacy-locked-evidence-atoms)).
- **Not solved for academic incentives:** Zero-friction workflow-native emission lowers technical cost, but institutional hiring/funding credit remains a separate social problem ([PROBLEMS.md](PROBLEMS.md#p4-anti-goodhart-functional-credit)).
- **PFM baseline caveat on MAX:** Our `Arch 0` baseline used a standard single-frame 6-mer seed PFM; biophysical full-read PWMs (e.g., ProBound) perform stronger than seed PFMs on additive specificity while still dropping higher-order non-additive structure.
