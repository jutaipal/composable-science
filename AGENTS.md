# Agent Guidelines

This repository follows the reasoning protocol of [`jutaipal/reasoning_helper/AGENTS.md`](https://github.com/jutaipal/reasoning_helper/blob/main/AGENTS.md) and the level discipline of [`jutaipal/solving-biology/AGENTS.md`](https://github.com/jutaipal/solving-biology/blob/main/AGENTS.md).

## Core rules

1. **Solve, do not merely describe.** Every structural claim must be backed by either a compiler-verified Lean 4 proof (zero `sorry`, standard axioms only) or an executable, multi-seed empirical benchmark—ideally both.
2. **Nothing is sacred except predictive and epistemic performance.** Self-Contained Knowledge Objects (SKOs), Merkle logs, and Audience-of-1 compilers are competing baseline hypotheses, not dogma. Replace any of them if a simpler or stronger architecture wins on held-out prospective benchmarks.
3. **Keep two complementary tracks.** Track 1 uses controlled synthetic systems with known ground truth and factorised ablations; Track 2 tests the exact same hypotheses on real public biological datasets (e.g., ENA HT-SELEX/SELEX-seq, MaveDB DMS). Never generalise from Track 1 alone.
4. **Enforce strict fact–value separation.** Canonical Evidence Atoms carry no implicit decision verdicts or loss functions; values enter only at the explicit query/allocation boundary.
5. **Label claim status and state falsifiers.** Distinguish *proven*, *derived under stated assumptions*, *demonstrated empirically*, *conjecture*, and *open*. Preserve negative findings and caveats explicitly.
6. **Provenance and branch discipline.** Record verbatim research-relevant user prompts on the `prompts` branch with date and verified metadata (mark unverified metadata as unknown; do not reconstruct it). Conduct new research on separate branches, leaving `main` unchanged unless explicitly authorised. Commit code, seeds, raw numerical results, and Lean verification checks.
