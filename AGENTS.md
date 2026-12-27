# Agent Guidelines

This repository follows the reasoning protocol of [`jutaipal/reasoning_helper/AGENTS.md`](https://github.com/jutaipal/reasoning_helper/blob/main/AGENTS.md) and the level discipline of [`jutaipal/solving-biology/AGENTS.md`](https://github.com/jutaipal/solving-biology/blob/main/AGENTS.md).

## Pioneering and communicating to stronger future models

Work as a pioneer clearing the ground for more capable future models. Assume successor models can read the code quickly—prioritise recording **what is not visible from the code alone**, because sessions cannot see each other and git is the only shared medium.

- **Decouple the terrain from the vehicle:** Keep datasets, homology-clean splits, null controls, and locked evaluators strictly separate from the current solver so a stronger model can replace the entire method against the same scoreboard without rewriting infrastructure.
- **Label invariants vs. crutches—with replacement triggers:** Explicitly distinguish hard scientific/data invariants from temporary compromises forced by today's model, memory, or compute limits, and state the **recognition condition** under which a stronger model should tear down the compromise.
- **Keep expected beside observed; separate *disproven* from *deferred*:** Record negative results, subtle assay/data quirks, and invalidated nulls without silently rewriting prior expectations. State the *stage of loss* and **conditions for reconsideration** so future models skip genuine dead ends while reviving ideas that only failed under today's model or compute limits.
- **Name where the current framing is most likely wrong:** Call out suspected proxy gaps, decomposition errors, and bottlenecks explicitly, and commit substantive critiques to git rather than leaving them in chat.
- **Eliminate local silos and prioritise breakthrough leverage:** Keep `DOCTRINE.md`, `PROBLEMS.md`, scoreboards, and a brief index of active frontier branches/sibling repos current, and commit/push reproducible code, seeds, and raw outputs—work left in chat, untracked scratch folders, or unpushed commits does not exist to future models. Prefer sharper benchmarks, clean unification, and qualitatively stronger hypotheses over marginal polish; when you *are* the stronger model, discard existing scaffolding freely whenever you beat the locked scoreboard cleanly.

## Core rules

1. **Solve, do not merely describe.** Every structural claim must be backed by either a compiler-verified Lean 4 proof (zero `sorry`, standard axioms only) or an executable, multi-seed empirical benchmark—ideally both.
2. **Nothing is sacred except predictive and epistemic performance.** Self-Contained Knowledge Objects (SKOs), Merkle logs, and Audience-of-1 compilers are competing baseline hypotheses, not dogma. Replace any of them if a simpler or stronger architecture wins on held-out prospective benchmarks.
3. **Keep two complementary tracks.** Track 1 uses controlled synthetic systems with known ground truth and factorised ablations (giving baselines the same physical calibration anchors so each mechanism's causal contribution is isolated); Track 2 tests the exact same hypotheses on real public biological datasets (e.g., ENA HT-SELEX/SELEX-seq, MaveDB DMS). Never generalise from Track 1 alone.
4. **Enforce strict fact–value separation.** Canonical Evidence Atoms carry no implicit decision verdicts or loss functions; values enter only at the explicit query/allocation boundary.
5. **Label claim status, state falsifiers, and audit originality honestly.** Distinguish *proven*, *derived under stated assumptions*, *demonstrated empirically*, *conjecture*, and *open*. Preserve negative findings and caveats explicitly, and separate classical prior results from genuinely new combinations/proofs/benchmarks (`REFERENCES.md`).
6. **Provenance and branch discipline.** Record verbatim research-relevant user prompts on the `prompts` branch with date and verified metadata (mark unverified metadata as unknown; do not reconstruct it). Conduct new research on separate branches, leaving `main` unchanged unless explicitly authorised. Commit code, seeds, raw numerical results, and Lean verification checks.
7. **Anti-diversion cap.** Keep meta/abstract repository effort bounded (≤ 15–20% of overall ecosystem effort) and require concrete practical leverage in `jutaipal/TFin3D`, `jutaipal/self-abstracting-networks`, or wet-lab data before adding new abstract layers.
