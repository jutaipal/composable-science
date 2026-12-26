# Recovery & Provenance Note (`recovered-backup` Branch)

- **Date:** 2026-12-26
- **Branch purpose:** Complete, independently verified backup reconstruction of `jutaipal/composable-science` (*Distributed Science*) recovered from the verbatim HTTP transcript of paused remote session `e29ce0a5-fd42-4581-8aef-a9604331e65d` (*"Review optimal scientific..."*).
- **Why this branch exists:** On the original remote agent uVM, commits on `main` (`5a225c0` → `56318ea`) and `prompts` (`ae88d3c` → `83085f1`) were blocked from pushing by an HTTP 403 scoped-token error on the newly created repository, and the remote uVM subsequently hit the daily remote-agent allowance limit (`RESOURCE_EXHAUSTED`, resets midnight Pacific Time / `08:00 UTC`).
- **Branch hygiene:**
  - `origin/prompts` (`0472c56`) already preserves all **16 verbatim user prompts** from the session (`PROMPTS.md`, `prompts.json`).
  - `main` is deliberately left **untouched** so the exact original commit `56318ea` can still be pushed to `main` once the remote uVM becomes accessible again.
  - This `recovered-backup` branch contains a full reconstruction of the architecture, documentation, verified bibliography/originality audit, **22 compiler-verified Lean 4.37.1 theorems** (`FormalDistributedScience.lean`, zero `sorry`, standard axioms only), executable SKO engine (`sko_core.py`), Track 1 synthetic benchmark + factorised ablation (`benchmark_l2_synthetic.py`, `test_and_ablate.py`, `RESULTS_TRACK1.json`), and Track 2 real public L2 biological benchmark (`benchmark_real_l2.py`, `RESULTS_REAL_L2.json`, re-executed directly against live ENA MAX SELEX and MaveDB PTEN DMS downloads).
- **Verification standard:** Every numerical result reported on this branch is freshly computed and verified by the scripts committed on this branch; no unverified numbers were copied blindly.
