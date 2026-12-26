# Open Problems, Structural Claims, and Binding Falsifiers

## 1. Structural Claims & Falsifiers

| ID | Claim | Status | Binding Falsifier / Hardest Open Obstacle |
|---|---|---|---|
| **S1** | Inverting `Code(Data)` to `PureTransforms(ImmutableData + Provenance)` eliminates runtime bit-rot while strictly improving downstream predictive utility for future learners. | Derived from timescale separation + Blackwell sufficiency (`T1`, `T2`) | Falsified if real biological assays contain essential tacit/procedural semantics that cannot be captured in open provenance schemas without embedding interactive simulator code. |
| **S2** | Automated workflow-native emission (LIMS / ELN / pipeline runners emitting Layer I–III objects by default) is necessary and sufficient to overcome the adoption failure of ActivePapers / eLife ERA / Nanopublications. | Conjecture (open) | Hardest real-world bottleneck is **institutional & career incentive lock-in**, not tooling. Falsified if zero-friction tooling achieves $<10\%$ adoption while hiring/funding bodies still score journal PDFs. |
| **S3** | Algebraic `merge(A, B)` across independent laboratories requires shared physical/reference calibration anchors, not merely shared data schemas. | Proven (`T5a–b`) + empirically confirmed on Track 1 & real MAX SELEX / PTEN DMS | Falsified if self-abstracting models can reliably calibrate arbitrary unanchored cross-lab assays to empirical `P2` reproducibility-ceiling accuracy prospectively. |
| **S4** | Functional attribution (marginal contribution to prospective out-of-sample predictive lift or entropy reduction, explicitly crediting powered nulls and `P2` ceilings) outperforms citation counts at suppressing epistemic pollution. | Conjecture (open) | Goodhart risk (`F20`): easily gamed if evaluation suites are static or known in advance. Requires rolling, prospective, provenance-independent Evidence Atoms. |
| **S5** | Privacy-constrained data (clinical Layer `L7`) breaks full raw-data emission and requires restricted or federated Evidence Atoms. | Established constraint | Open: how close differentially private sufficient statistics or federated likelihood queries can approach Blackwell-optimal unrolling without leaking patient identity. |
| **S6** | Anti-sycophantic Audience-of-1 compilation strictly reduces downstream decision loss relative to both 1-to-$N$ static broadcast and prior-confirming AI personalization. | Proven (`T3`) + empirically confirmed on Track 1 & 4,058 real PTEN variants | Falsified if human decision-makers systematically ignore or distrust high-surprise residual briefings compared to narrative papers even when linked to verifiable provenance anchors. |

---

## 2. Explicit Scope Boundaries (Not Tested by L2 SELEX / DMS)

1. **Unobserved latent cellular state ("fog", `L3–L5`):** Single-TF SELEX and single-protein DMS have well-defined sequence/variant inputs and assay contexts. In living cells and tissues, missing state variables (chromatin state, cofactors, cell-cycle phase, metabolic state) may not even appear in the Evidence Atom's schema until discovered.
2. **Privacy-locked clinical data (`L7`):** Raw patient genomes and electronic health records cannot be published as public content-addressed Evidence Atoms. Federated likelihoods, secure enclaves, and differential-privacy bounds remain an open extension.
3. **Institutional incentive lock-in:** Even Pareto-dominant technical protocols stall (as eLife ERA, Distill, and ActivePapers demonstrated) unless credit systems reward powered nulls, calibration anchors, and prospective predictive lift.
4. **Prospective evaluation of the abstract ecosystem itself:** Whether meta-doctrine repositories (`reasoning_helper`, `solving-biology`, `composable-science`) yield net positive prospective predictive gain per token over a length-matched generic placebo checklist should be tested via diff-anchored friction/catch logs first, followed by a small blinded 3-arm A/B test on real `TFin3D` / `self-abstracting-networks` tasks once 5–10 concrete episodes accumulate.

---

## 3. Immediate Practical Integration Targets (Anti-Diversion Rule)

Per `AGENTS.md` Rule 8, further abstract prose here is paused until the concrete mechanisms validated in Track 1 and Track 2 improve practical campaigns:
1. **Calibration-first prior integration** (physical calibration anchors + nuisance/readout layers) in `jutaipal/self-abstracting-networks` and `jutaipal/TFin3D`.
2. **Empirical `P2` ceiling & `H_split` branching guards** in self-abstracting graph compression (never prune supported residuals above `P2`; split rather than average across conflicting biological contexts).
3. **Cryptographic identity-reference provenance tracking** (shared barcodes, libraries, reagent lots, and sequence homology clusters) in cross-lab SELEX/MPRA/DMS merges.
