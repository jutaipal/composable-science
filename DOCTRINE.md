# Doctrine of Distributed Science

*Communication, verification, and evidence composition across heterogeneous human, AI, and robotic scientific agents without a central oracle.*

> **Note on authorship & provenance:** Synthesised in collaboration with AI agents from the 2026-12-26 *Distributed / Composable Science* research session (verbatim prompts archived on the `prompts` branch). Individual theoretical pillars draw on established decision theory, survey sampling, metrology, cryptography, and metascience — see [`REFERENCES.md`](REFERENCES.md) for a full originality audit and citations.

---

## 1. Core Reframing

A scientific publication is not a static 1-to-$N$ narrative persuading a human reader of a verbal concept. It is a message $m = c(D)$ passed from one experimental cycle to every downstream learner and decision-maker — assumed to be **strictly more capable than the author** — so they can update predictive models, compose evidence across studies, and choose the next wide experiment with minimal regret.

Traditional prose PDFs fail this objective for five structural reasons:
1. **Uninvertible lossy compression (`T2`):** Collapsing raw observations into binary verdicts ("statistically significant", "pathogenic") or low-dimensional summaries (e.g., single-position PFM logos) discards distinctions needed by downstream learners with different priors, loss functions, or stronger model classes (Blackwell 1951, 1953; Jeffrey 1956; Andrews & Shapiro 2021, 2025).
2. **Hidden selection denominators (`T4`):** Suppressing negative results, powered nulls, and failed runs below a critical threshold $p_-^\star$ drives community belief strictly in the wrong direction on false claims (Rosenthal 1979; Ioannidis 2005; Nissen et al. 2016).
3. **Generation–verification asymmetry:** Traditional publishing relied on high authoring cost as an accidental spam filter. AI drives generation cost $c_{\text{gen}} \to 0$ while verification cost $c_{\text{ver}}$ remains high, causing epistemic pollution unless verification is local, typed, and automated.
4. **Reference rot & runtime bit-rot (`T1`):** Citing external protocols by pointer causes exponential verification failure $(1-p)^k$ (Klein et al. 2014; Jones et al. 2016), while wrapping long-lived raw data inside short-lived code runtimes breaks reproducibility within 1–5 years (Hinsen 2014, 2015).
5. **1-to-$N$ broadcast mismatch (`T3`):** Writing one prose explanation for a fictional "average reader" wastes attention budget repeating what a reader's prior $K_i$ already predicts and omits decision-relevant residuals for their specific loss function $L_i$.

---

## 2. Strict Fact–Value Separation

Values are not facts; values can be extracted from facts only under explicit philosophical/metaphysical priors, and physical facts are indifferent to values (Hume 1739; Jeffrey 1956).

Traditional papers entangle facts with hidden values every time they emit an accept/reject verdict ($p < 0.05$, "benign", "important"). Distributed science enforces strict separation at the protocol boundary:

- **Canonical Evidence DAG (strictly value-free):** Stores only observations, physical calibration anchors, likelihoods / calibrated predictive distributions, empirical reproducibility ceilings (`P2`), provenance identity hashes, and typed `refines` / `invalidates` / `H_split` edges. Inside this engine, human scientists can progressively abstract out of Levels 2–6 wherever AI world models and automated laboratories hold superior information locality.
- **Query & Allocation Boundary (explicit priors & values):** Values enter strictly as external arguments at two points:
  1. **Read / decision time (Audience-of-1 compilation):** Agent $i$ supplies its own private prior $K_i$, loss function $L_i$, and attention budget $B_i$ to project value-free facts into decision-relevant residuals without mutating the Evidence DAG.
  2. **Allocation time:** Values and priors choose which slice of reality to spend finite experimental budget $(\alpha, \beta)$ on, while remaining unable to alter what the measurement returns.

---

## 3. Architecture by Abstraction Level

### Level 0 — Purpose
Maximize cumulative out-of-sample predictive accuracy and information gain per unit experimental and verification cost across a distributed community of human, AI, and robotic agents.

### Level 1 — Invariant Criteria of an Optimal Publication
1. **Blackwell-sufficient at bedrock (`T2`):** Preserve raw/minimally-lossy observations plus provenance rather than author-selected verdicts.
2. **Self-contained below the reference threshold (`T1`):** Inline all methods, reagent specs, calibration anchors, matched nulls, and small models below $s_j^\star$, while retaining 100% of 32-byte cryptographic **identity-references** for shared ancestors.
3. **Dependence-aware & anchor-calibrated merge (`T5`):** Any `merge(A, B)` must inspect provenance identity hashes for shared dependence blocks (`F08`/`F17`), align cross-lab scales via shared physical calibration anchors (`P7`/`F40`), and branch into a 4-quadrant open-world update (`H1`, `H2`, `H_split`, `H_both_biased`) rather than forcing a closed 2-way choice (`F24`).
4. **Denominator-complete (`T4`):** Emit every executed experimental unit — positives, powered nulls (explicitly separated from low-power dropouts `F23`), and apparatus failures.
5. **Dual-referenced & no-oracle (`T6a`):** Immutable content-addressed nodes + append-only typed inheritance edges (`refines`, `invalidates`, `contradicts`/`H_split`), resolved deterministically by consumer policy without a central mutable truth pointer.
6. **Anti-sycophantic Audience-of-1 compilation (`T3`):** Compile ephemeral human/agent views on demand by maximizing decision-relevant surprise / KL gain against $K_i$ under $L_i$, never optimizing for prior comfort (`F30`). Every rendered claim binds to an unrollable cryptographic anchor in the canonical DAG.

### Level 2 — The Four-Layer Knowledge Object (Inverted Nesting)
Wrapping data inside code (`Code(Data)`) inverts timescale separation: raw observations live for decades, whereas software runtimes break in 1–5 years (Hinsen 2015). We invert the nesting to `PureTransforms(ImmutableData + Provenance)`:

1. **Layer I — Evidence Atom (decades+):** Open, language-agnostic, content-addressed primary observations (~90%+ of bytes) + inlined methods/protocols/reagents + shared physical calibration anchor measurements + empirical nuisance-varied reproducibility ceiling (`P2`) + 100% cryptographic identity-references to shared libraries, cell lines, lots, and parent studies.
2. **Layer II — Derivation DAG (years):** Pure, content-addressed transforms (`Evidence Atom(s) → likelihoods / calibrated models / matched nulls`) plus signed Merkle transparency logs (Merkle 1987; RFC 6962) proving prospective timestamps before test data generation (no blockchain consensus or tokens).
3. **Layer III — Predictive & Evaluation Contract (years):** Standardized executable predictor/evaluator interfaces (analogous to GAME) enabling prospective, provenance-independent scoring whenever new Evidence Atoms arrive.
4. **Layer IV — Compiled Audience-of-1 Views (ephemeral):** Disposable prose, figures, and interactive explainers compiled on demand for reader $i$ from `resolve(DAG, policy_i)` minus $K_i$. Never the canonical record.

### Level 3 — Formal Operational Laws (Machine-Checked in `FormalDistributedScience.lean`)

1. **Fetch-Reference vs. Identity-Reference Law (`T1`):**
   For dependency $j$ of size $s_j$ (bytes), inlining by value beats an external fetch-reference iff
   $$c_{\text{store}} s_j < \gamma_j + L_{\text{fail}} p_j \iff s_j < s_j^\star.$$
   Hence optimal external fetch count is $k_{\text{fetch}}^\star = |\{j : s_j \ge s_j^\star\}|$. When primary sequencing/DMS data is ~90%+ of object size, $k_{\text{fetch}}^\star \to 0$ for all methods, code, anchors, and summaries, eliminating $(1-p)^k$ verification decay — while retaining **100% of 32-byte identity-references** so shared provenance (`F08`/`F17`) and transitive invalidations (`F40`) remain identifiable.
2. **Blackwell Sufficiency & PFM Lossiness (`T2`):**
   Binary verdict publication incurs strictly positive Bayes regret across heterogeneous downstream loss functions; single-position PFM marginals completely collapse dinucleotide interactions.
3. **Anti-Sycophantic Audience-of-1 Dominance (`T3`):**
   Per-reader residual compilation strictly beats any static 1-to-$N$ broadcast whenever readers differ in prior $K_i$ or loss $L_i$, and strictly beats prior-confirming (sycophantic) personalization (`F30`).
4. **Negative-Result Phase Transition (`T4`):**
   Below critical negative-result publication probability $p_-^\star$, expected log-odds drift on false claims is strictly positive (false canonization); denominator-complete emission ($p_- = 1$) restores strictly negative drift (Nissen et al. 2016).
5. **Anchored Merge & 4-Quadrant Open-World Updating (`T5`):**
   Uncalibrated cross-lab relative scores are non-identifiable; a shared physical anchor restores unique identifiability and doubles as a zero-oracle automated contamination detector. Closed 2-way Bayesian updating ($P(H_1) + P(H_2) = 1$) misclassifies context-split truth ($H_{\text{split}}$, e.g. DBD vs. full-length TF or PTEN abundance vs. phosphatase activity).
6. **Dual Reference Dominance & Multi-Lab Replication Law (`T6`):**
   An immutable DAG with append-only inheritance edges strictly dominates both frozen-only pointers (propagate retracted falsehoods) and mutable-in-place pointers (destroy calibration history). Under between-lab systematic variance $\tau^2 > 0$, within-lab variance $\sigma^2$, per-lab setup cost $\alpha$, per-sample marginal cost $\beta$, and total budget $\alpha M + \beta B = C$, total MSE $\tau^2/M + \sigma^2/B$ is uniquely minimized at optimal per-lab width
   $$w_{\text{lab}}^\star = \frac{B^\star}{M^\star} = \sqrt{\frac{\alpha}{\beta}\frac{\sigma^2}{\tau^2}}$$
   (algebraically equivalent to Cochran 1953/1977 two-stage cluster sampling applied to cross-lab systematic bias). When $\tau^2 = 0$, splitting across labs wastes $\alpha$; only $\tau^2 > 0$ makes independent replication optimal.

### Level 4 — Competing Communication Paradigms Benchmarked
Rather than assuming Scientific Knowledge Objects win by fiat, we benchmark five distinct architectures head-to-head on the same L2 biology testbeds:
- **Arch 0:** Static Prose / PFM-logo summary (baseline).
- **Arch 1:** Raw Data + Evaluation API (GAME-style, uncalibrated).
- **Arch 2:** Self-Contained Knowledge Object (SKO: inverted Layer I–IV + physical anchors + identity hashes + Merkle log + dual-ref DAG + 4-quadrant `H_split` + Audience-of-1 compiler).
- **Arch 3:** Structured Claim Graph (Nanopublications / Blueprints without raw evidence arrays).
- **Arch 4:** Shared Living Model (single canonical community model updated by PRs/commits).

### Levels 5–6 — Replaceable Instantiations & Released Discretion
- **Level 5 (replaceable):** Parquet/Arrow/Zarr + RO-Crate + SHA-256 / Trusty URIs (Layer I); Nix/Guix/WASM/OCI digests + Lean 4 + RFC 6962 transparency logs (Layer II); GAME-style predictor/evaluator APIs (Layer III); LLM-compiled interactive views (Layer IV).
- **Level 6 (released):** Programming language, serialization syntax, UI framework, storage host, model family.

---

## 4. Borrowed Analogies — And Where They Break

| Analogy | Where it fits | Where it breaks |
|---|---|---|
| **"Scientists as orchestra conductors"** | Humans stop formatting 1-to-$N$ PDFs and wrangling spreadsheets; focus shifts to mission intent, estimands, and cycle allocation. | A conductor executes a known score and acts as a central oracle. Nature's score is unknown (fog), and distributed science has **no central oracle** — protocols (anchors + `P2` + `H_split`) adjudicate mechanically, and humans eventually abstract out of Levels 2–6 wherever AI world models hold higher information locality. |
| **"Crypto public ledger"** | Cryptographic integrity primitives (SHA-256 content addressing, signed Merkle DAGs, append-only transparency logs) give zero-cost prospective timestamps and tamper-evident history. | Blockchain global total ordering and tokens are wrong for science: science has no double-spend problem, conflicting results belong in a **partial-order DAG** (not serialized into one winner), tokens create Goodhart/Sybil gaming (`F20`), and no ledger prevents the off-chain oracle loophole (hiding 19 failed runs off-ledger). |
| **"Object-oriented encapsulation (`Code(Data)`)"** | Unrolling from summary to evidence (`unroll`) and algebraic composition (`merge`) are the exact missing primitives. | Hiding raw data inside executable code inverts timescale separation and causes runtime bit-rot (Hinsen 2015). Invert to `PureTransforms(ImmutableData + Provenance)`. |
| **"Mertonian norms (1942)"** | Communalism, universalism, disinterestedness, and organized skepticism align qualitatively with open sufficient evidence, fact–value separation, and cross-lab checks. | Corrected quantitatively in three places: (1) Zollman effect warns against broadcasting uncalibrated early verdicts to myopic herding agents; (2) replication is only optimal when $\tau^2 > 0$ (`T6`); (3) open raw data without physical calibration anchors degrades cross-lab RMSE compared to a calibrated summary (`MAX` SELEX). |
