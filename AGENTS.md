# Agent Operating Rules — Distributed Science (`jutaipal/composable-science`)

## 1. Mission & Scope
This repository investigates and builds formally validated communication, evidence-aggregation, and verification protocols for **distributed science** across heterogeneous agents (humans, AI models, and automated laboratories) operating without a central oracle.

It is **not** an LLM chat-swarm orchestration harness, and it is **not** a standalone philosophy-of-publishing essay collection. Every abstract claim must connect to a machine-checked proof, an executable ablation, or a measurable improvement in practical biological campaigns (`jutaipal/TFin3D`, `jutaipal/self-abstracting-networks`, `jutaipal/solving-biology`).

## Pioneering and communicating to stronger future models

Work as a pioneer clearing the ground for more capable future models. Assume successor models can read the code quickly—prioritise recording **what is not visible from the code alone**, because sessions cannot see each other and git is the only shared medium.

- **Decouple the terrain from the vehicle:** Keep datasets, homology-clean splits, null controls, and locked evaluators strictly separate from the current solver so a stronger model can replace the entire method against the same scoreboard without rewriting infrastructure.
- **Label invariants vs. crutches—with replacement triggers:** Explicitly distinguish hard scientific/data invariants from temporary compromises forced by today's model, memory, or compute limits, and state the **recognition condition** under which a stronger model should tear down the compromise.
- **Keep expected beside observed; separate *disproven* from *deferred*:** Record negative results, subtle assay/data quirks, and invalidated nulls without silently rewriting prior expectations. State the *stage of loss* and **conditions for reconsideration** so future models skip genuine dead ends while reviving ideas that only failed under today's model or compute limits.
- **Mark where you gave up because it was too hard—and leave clues:** Whenever you abandon or simplify a promising path because it exceeds your current mathematical, optimisation, or engineering capability (not because it was falsified), log it explicitly in git (in `PROBLEMS.md`, `OPEN_WALLS.md`, or the branch report) so future models do not inherit a predecessor's limitations as scientific conclusions, using five fields: **Goal**, **Where I stopped** (exact wall), **Clues toward a solution** (partial progress, near-misses, structural hints), **Likely unlock** (capability or step missing), and **Smallest discriminating experiment** (the minimal test that could reopen the abandoned path). Never silently pivot to an easier proxy and erase the harder trail.
- **Name where the current framing is most likely wrong:** Call out suspected proxy gaps, decomposition errors, and bottlenecks explicitly, and commit substantive critiques to git rather than leaving them in chat.
- **Eliminate local silos and prioritise breakthrough leverage:** Keep `DOCTRINE.md`, `PROBLEMS.md`, scoreboards, and a brief index of active frontier branches/sibling repos current, and commit/push reproducible code, seeds, and raw outputs—work left in chat, untracked scratch folders, or unpushed commits does not exist to future models. Prefer sharper benchmarks, clean unification, and qualitatively stronger hypotheses over marginal polish; when you *are* the stronger model, discard existing scaffolding freely whenever you beat the locked scoreboard cleanly.

## 2. Hard Rules
1. **Leave `main` untouched** unless explicitly instructed to merge; work on dedicated branches and preserve provenance.
2. **Strict Lean 4 verification standard:** No mathematical theorem is marked *Lean 4–proven* unless `lean` compiles it with exit code `0`, zero `sorry`, zero custom `axiom`, and `#print axioms` restricted to standard axioms (`propext`, `Classical.choice`, `Quot.sound`). Any unformalised mathematical claim must be marked *not Lean 4–formalised (suspect until formalised)*.
3. **Strict fact–value separation:** Canonical Evidence Atoms and Derivation DAGs contain only observations, physical calibration anchors, likelihoods/predictive distributions, empirical reproducibility ceilings (`P2`), and provenance identity hashes. Loss functions, priors, and action thresholds enter only at query/allocation boundaries.
4. **Honest originality & citations:** Distinguish prior literature from genuinely new combinations/proofs/benchmarks (`REFERENCES.md`). Never claim novelty for classical results (e.g., Blackwell 1951/1953, Cochran 1953/1977, Jeffrey 1956, Nissen et al. 2016).
5. **No silent pooling & no handicapping baselines:**
   - Every cross-study merge must inspect identity-reference provenance for shared dependence (`F08`, `F17`), enforce physical calibration anchors (`P7`, `F40`), and test for context splits (`H_split`, `F24`) against empirical `P2` ceilings.
   - When comparing architectures, run factorised ablations giving baselines the same physical anchors so each mechanism's true causal contribution is isolated.
6. **Denominator completeness & honest caveats:** Report all executed runs, failed controls, seed variance, and scope boundaries (e.g., privacy-constrained clinical L7 data, unobserved latent cellular state L3–L5, institutional incentive lock-in).
7. **Verbatim prompt provenance:** Archive verbatim user prompts on the `prompts` branch without reconstructing missing timestamps or model metadata.
8. **Anti-diversion cap:** Keep meta/abstract repository effort bounded (≤ 15–20% of overall ecosystem effort) and require concrete practical leverage in `TFin3D`, `self-abstracting-networks`, or wet-lab data before adding new abstract layers.
