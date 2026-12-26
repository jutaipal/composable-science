# Open Problems in Distributed Science

Each problem is stated so that a solution is recognisable, without naming a fixed technology (Level 5 belongs in benchmarks, not problem statements).

---

### P1. Anchor-free cross-lab calibration
Our proofs (`T5a–b`) and both Track-1 and Track-2 (MAX SELEX, PTEN DMS) experiments show that shared physical reference anchors are currently required to place independent labs onto a comparable quantitative scale and detect silent contamination. Can self-abstracting models or multi-assay cycle physics calibrate unanchored cross-lab datasets to within empirical `P2` reproducibility ceilings prospectively?
- **Solved when:** an unanchored calibration procedure matches anchor-calibrated prospective RMSE on at least three independent multi-lab L2 systems (SELEX, PBM, DMS) without leakage.
- *Status: open.*

### P2. Privacy-locked Evidence Atoms (Clinical L7)
Open raw-data Evidence Atoms work at L1–L5 molecular layers but violate legal and ethical privacy constraints for human patient data (L7). How close can federated likelihood interfaces or differentially private sufficient statistics get to Blackwell-optimal `unroll()` and provenance-checked `merge()` without leaking individual identity?
- **Solved when:** a formal regret bound and executable federated benchmark quantify the exact privacy–sufficiency tradeoff across heterogeneous clinical loss functions.
- *Status: open.*

### P3. Automated state-variable discovery from `H_split` residuals
In real PTEN DMS, cross-lab divergence against `P2` ceilings exposed a known missing axis (abundance vs. lipid phosphatase activity, enriching 10.6× in the catalytic P-loop). In general, when two labs diverge beyond `P2`, how should an autonomous system distinguish unknown systematic bias (`F40`) from a genuinely new latent biological state variable (`H_split`) and automatically commission the minimal discriminating experiment?
- **Solved when:** an automated split-vs-bias decision procedure achieves calibrated operating characteristics on both synthetic controls and real multi-assay biological conflicts.
- *Status: open.*

### P4. Anti-Goodhart functional credit (`F20`)
Even with zero-friction workflow-native SKO emission, researchers remain incentivised by legacy journal counts. Functional attribution—measuring an object's marginal contribution to prospective predictive lift or entropy reduction (explicitly crediting powered nulls and `P2` ceilings)—is a candidate replacement, but static benchmarks are easily gamed.
- **Solved when:** a rolling prospective attribution rule is proved resistant to strategic submission gaming under stated threat models and demonstrated on a multi-lab benchmark.
- *Status: open.*

### P5. Optimal multi-agent exploration vs. replication under unknown $\tau^2$
Theorem `T6d` derives exact optimal per-lab width $w_{\text{lab}}^\star = \sqrt{\frac{\alpha}{\beta}\frac{\sigma^2}{\tau^2}}$ when lab-specific systematic variance $\tau^2$ is known. In real campaigns, $\tau^2$ is initially unknown and must be estimated jointly while balancing orthogonal exploration across $X$ dimensions against redundant cross-lab replication.
- **Solved when:** an adaptive multi-lab allocation policy achieves provable near-optimal regret against the oracle $(M^\star, B^\star)$ across unknown $\tau^2$ regimes.
- *Status: open.*

### P6. Faithful, anti-sycophantic human compilation
Our benchmarks show that anti-sycophantic residual compilation outperforms 1-to-$N$ broadcast and sycophantic personalization for formal utility agents. For real human scientists, however, residual views must remain intelligible, verifiable against compiler hallucination, and resistant to cognitive overload.
- **Solved when:** an end-to-end compiler guarantees cryptographic claim-to-DAG grounding (zero unsupported assertions) and demonstrably improves human decision accuracy on blind prospective audit tasks compared to conventional papers.
- *Status: open.*
