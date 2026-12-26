# Doctrine — Distributed Scientific Communication

How communication protocols and research artifacts in this repository are structured, and why.

This document extends the command-by-intent and abstraction-level doctrine of [`jutaipal/solving-biology/DOCTRINE.md`](https://github.com/jutaipal/solving-biology/blob/main/DOCTRINE.md) from a **single agent** to **distributed multi-agent science** (humans, predictive models, and automated laboratories operating asynchronously without a central oracle).

---

## 1. Strict fact–value separation

Values are not facts (Hume, 1739). Values can be extracted from facts only under explicit philosophical or metaphysical priors, and physical facts are indifferent to values.

Conventional scientific publishing violates this boundary by publishing **decisions** (binary significance calls, *"pathogenic"*, *"important"*) that silently entangle an unstated loss function $L_i$ with empirical observations—the exact objection raised by Jeffrey (1956) against Rudner (1953) and formalized decision-theoretically via Blackwell (1951, 1953) by Andrews & Shapiro (2021). As machine-verified in [`binary_verdict_publication_strictly_suboptimal`](lean/FormalDistributedScience.lean), any decision-rule publication strictly increases Bayes regret for downstream agents holding different loss functions.

**Design rule:**
- **Canonical Evidence DAG (strictly value-free):** stores only raw/minimally-lossy observations, physical calibration anchors, likelihoods/predictive distributions, empirical reproducibility ceilings (`P2`), provenance identity hashes, and typed inheritance edges (`refines`, `invalidates`, `contradicts`, `H_split`).
- **Query & Allocation Boundary (strictly explicit values/priors):** values enter *only* as explicit external parameters when (a) an agent compiles an Audience-of-1 view/decision under its own $(K_i, L_i, B_i)$, or (b) a funder/planner chooses which slice of reality to spend finite $(\alpha, \beta)$ experimental budget measuring next.

---

## 2. Timescale separation: invert `Code(Data)` to `PureTransforms(ImmutableData + Provenance)`

Following Simon (1962) and `solving-biology` §2.2, a real architectural boundary exists wherever lifetimes and information locality separate:

| Layer | Lifetime | Contents | Rule |
|---|---|---|---|
| **I. Evidence Atom** | Decades–centuries | Content-addressed raw observations + inlined protocol/anchors + 100% identity hashes + `P2` ceiling | Strictly immutable; never trapped inside an opaque language runtime |
| **II. Derivation DAG** | Years | Pure, deterministic transforms (`Evidence -> likelihoods / predictors / matched nulls`) + append-only inheritance edges | Replaceable as better models arrive; propagates upstream invalidations automatically |
| **III. Predictive & Evaluation Contract** | Years | Standardized predictor/evaluator interface (e.g., GAME-style) separated from transport | Enables prospective scoring of models on newly arriving Evidence Atoms |
| **IV. Audience-of-1 Compiled Views** | Ephemeral (on-demand) | Residual explanations, clinical briefs, interactive figures compiled for $(K_i, L_i, B_i)$ | Strictly derived; every sentence carries a cryptographic anchor for `unroll()` |

Wrapping data *inside* executable OOP code (documented empirically in ActivePapers by Hinsen 2014, 2015) binds decades-long empirical facts to 1–5 year software runtimes and over-constrains future learners assumed to be more capable than the author (Sutton, 2019). Inverting the nesting preserves permanence at the bottom and replaceability on top.

---

## 3. Fetch-references vs. Identity-references

Standard citations conflate two distinct functions:
1. **Fetch-reference:** an external pointer that must be dereferenced to verify or reproduce the object. Each hop adds dereference cost $\gamma_j$ and link-rot/silent-drift failure $p_j$ (empirically 1 in 5 articles suffer reference rot and 3 in 4 URIs drift; Klein et al. 2014; Jones et al. 2016), decaying end-to-end survival as $(1 - p)^k$.
2. **Identity-reference:** a 32-byte cryptographic hash (cf. Trusty URIs, Kuhn & Dumontier 2014) identifying an upstream entity (input library, reagent lot, TF construct, protocol, parent dataset), carried *alongside* an inlined copy at zero fetch cost.

**Optimality rule (Lean 4 T1):** Inline dependency $j$ by value iff $c_{\text{store}} s_j < \gamma_j + L_{\text{fail}} p_j$. When primary observations account for ~90%+ of object size (as verified empirically on MAX HT-SELEX at 0.013% metadata overhead and PTEN DMS at 6.8%), **$k^\star_{\text{fetch}} \to 0$ for all methods, code, calibration anchors, and summaries**, while **100% of cryptographic identity-references are retained** to detect shared-origin leakage (`F08`, `F17`) and propagate invalidation (`F40`).

---

## 4. Dual references and no-oracle truth maintenance

- **Pure immutable hashes** preserve exact calibration history but leave downstream analyses frozen on retracted or contaminated data forever.
- **Pure mutable "truth" pointers** propagate updates but destroy historical calibration auditability and require a central oracle to decide truth.
- **Dual reference (immutable append-only DAG + typed inheritance edges):** nodes are never mutated; new nodes append `refines`, `invalidates`, or `contradicts` edges (cf. Merkle 1987; Certificate Transparency RFC 6962; RO-Crate, Soiland-Reyes et al. 2022). "Current truth" is a deterministic function of `(DAG, policy)`, not an authority's opinion. When two labs disagree beyond the `P2` ceiling, the open-world 4-quadrant diagnostic evaluates $H_1$ (Lab 1 valid), $H_2$ (Lab 2 valid), $H_{\text{split}}$ (distinct biological contexts/phenotypes—split rather than average), and $H_{\text{both-biased}}$ (shared assay artifact).

---

## 5. Level hierarchy (Levels 0–5; Level 6 released)

| # | Level | Lifetime | Content |
|---|---|---|---|
| 0 | **Purpose** | Stipulated (external) | Maximise cumulative predictive accuracy & discovery speed per unit experimental and verification cost |
| 1 | **Epistemic criteria** | Permanent | Value-free Blackwell sufficiency, denominator completeness, dual-ref auditability, prospective non-leaking scoring, anti-sycophantic residual views |
| 2 | **Object & protocol topology** | Decades | 4-layer timescale-separated DAG + fetch-vs-identity reference split + 4-quadrant open-world merge |
| 3 | **Cost & allocation laws** | Years | $k^\star_{\text{fetch}}$ threshold, negative-result phase transition $p_-^\star$ (Nissen et al. 2016), multi-lab replication law $w_{\text{lab}}^\star = \sqrt{\frac{\alpha}{\beta}\frac{\sigma^2}{\tau^2}}$ (Cochran 1953/1977) |
| 4 | **Competing architectures** | Cycles | Arch 0 (Prose/PFM), Arch 1 (Raw Data+API), Arch 2 (SKO), Arch 3 (Claim Graph), Arch 4 (Living Model PRs) |
| 5 | **Instantiations (*Low what*, replaceable)** | One cycle | SHA-256 JSON/Arrow/Parquet, Merkle transparency log, Lean 4 proofs, L2 MAX SELEX & PTEN DMS testbeds |
| 6 | **Released** | Within cycle | Programming language, serialization format, UI framework, storage host, model class, ranking heuristic |

---

## 6. Borrowed analogies, and where they break

| Borrowed | Transposed to | Where the analogy breaks |
|---|---|---|
| **Crypto / public ledger** | Content-addressed Merkle DAG + signed append-only transparency log for prospective timestamps | Science has no double-spend problem and needs partial-order branching, not global total-order consensus or tokens. No ledger prevents off-chain file-drawer selection (`F12`) or physical fraud; only prospective independent replication and LIMS provenance do. |
| **OOP knowledge objects** | Composable `unroll()` and typed `merge()` operations over evidence | Classic OOP encapsulates data *inside* code, violating timescale separation. Evidence must sit open and immutable at the bottom with pure replaceable transforms above. |
| **Scientist as conductor** | Humans stepping back from manual prose/bench execution to mission-level intent | Conductors execute a pre-written score and act as a central oracle; nature has no score, and optimal distributed science has no central oracle. As AI world models mature, humans abstract out of Levels 2–6; only Level 0 value/purpose stipulation (and chosen human comprehension) does not derive from facts. |

---

Full bibliography and an explicit originality audit against Mertonian norms (Merton, 1942) and established literatures are maintained in [REFERENCES.md](REFERENCES.md).
