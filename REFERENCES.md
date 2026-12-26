# References, Prior Work, and Originality Audit

This file maps every theoretical law, protocol mechanism, and empirical test in this repository to:
1. **What was already known** in philosophy of science, statistics, economics, computer science, and biology;
2. **How it relates to Merton's norms (1942)** (*Communalism, Universalism, Disinterestedness, Organized Skepticism*); and
3. **What—if anything—is newly unified, formalized, or demonstrated here.**

---

## 1. Did we merely prove Mertonian norms?

**Short answer: Partly yes for the *goals*, no for the *mechanisms*, and critically *no* on several boundary cases where naive Mertonian intuitions fail.**

Merton (1942) described four sociological norms of academic communities (*CUDOS*). Our formal results show three distinct relationships to Merton:

1. **Where we re-derive and operationalise Merton (already known in sociology/statistics):**
   - *Communalism* → Blackwell sufficiency (Blackwell 1951, 1953; Andrews & Shapiro 2021) + denominator-complete negative-result reporting (Nissen et al. 2016).
   - *Disinterestedness* → Strict fact–value separation (Hume 1739; Jeffrey 1956; Andrews & Shapiro 2021): never publish binary verdicts entangled with an author's implicit loss function.
   - *Universalism & Organized Skepticism* → Prospective non-leaking scoring, transitive invalidation propagation, and independent multi-lab replication under systematic bias (Cochran 1953/1977).
2. **Where formal theory *refines or contradicts* naive Mertonian norms:**
   - **Zollman effect (Zollman 2007, 2010):** Instantaneous universal broadcast of premature verdicts can *worsen* community accuracy among myopic learners by destroying transient diversity.
   - **Exact replication boundary (Cochran 1953/1977; Lean 4 `T6b–d`):** Organized skepticism is not unconditionally optimal at every margin—when lab systematic bias $\tau^2 = 0$, multi-lab replication wastes fixed setup cost $\alpha$; when $\tau^2 > 0$, optimal per-lab width scales strictly as $w_{\text{lab}}^\star = \sqrt{\frac{\alpha}{\beta}\frac{\sigma^2}{\tau^2}}$.
   - **Open raw data alone fails without metrology (`Arch 1` ablation on MAX & PTEN):** Pure Mertonian communalism ("dump all raw reads openly") actually produced *worse* RMSE than a lossy PFM (`1.48` vs. `0.86` on real MAX SELEX) until paired with shared physical calibration anchors and provenance-checked composition.
3. **What is outside Merton's framework altogether (modern computational / AI-era constraints):**
   - **Fetch-reference vs. Identity-reference optimization (`T1`):** Merton assumed print journals; digital objects face reference rot (Klein et al. 2014; Jones et al. 2016) and primary-data dominance (~90%+ of object bytes).
   - **Audience-of-1 anti-sycophantic residual compilation (`T3`):** Merton assumed 1-to-$N$ human writing; AI collapses compilation cost toward zero while introducing a *new* failure mode—sycophantic personalization performing strictly worse than static 1-to-$N$ PDFs.
   - **No-oracle dual-reference DAGs & 4-quadrant `H_split` composition (`T5c`, `T6a`):** Resolving conflicting labs without a central authority or premature single-model collapse.

---

## 2. Component-by-component map: Already known vs. Added here

| Component | Already established in literature | Added / newly unified here |
|---|---|---|
| **T1. Fetch-vs-Identity References** | Reference rot & content drift quantified empirically (Klein et al. 2014; Jones et al. 2016). Executable packaging & runtime bit-rot documented in ActivePapers (Hinsen 2014, 2015), Nix (Dolstra 2006), Trusty URIs (Kuhn & Dumontier 2014), RO-Crate (Soiland-Reyes et al. 2022). Inlining vs. referencing is standard systems engineering. | **Separating external *fetch-references* (minimize via threshold $s_j < s^\star_j$) from 32-byte *identity-references* (keep 100% for dependence/leakage detection & invalidation propagation)**, machine-verified in Lean 4 and quantified on real MAX SELEX (0.013% overhead) and PTEN DMS (6.8% overhead). |
| **T2. Sufficiency & Fact–Value Separation** | **Fully established:** Hume (1739); Jeffrey (1956) arguing scientists must report probabilities rather than value-laden accept/reject verdicts (rebutting Rudner 1953); Blackwell (1951, 1953) comparison of experiments; Andrews & Shapiro (2021, 2025) proving optimal communication conflicts with decision rules. PFM lossiness for dinucleotide/flanking TF specificity is well known (Jolma et al. 2013; Rastogi et al. 2018; Rube et al. 2022). | Lean 4 machine-checking of concrete counterexamples and quantitative integration into the 5-architecture MAX SELEX benchmark. *(No new statistical theorem claimed.)* |
| **T3. Audience-of-1 Residual Compilation** | Rate–distortion & value of information (Shannon 1959; Lindley 1956; Tishby et al. 1999); reader-prior clinical publishing proposed in *Bayesian Communication* (Lehmann & Goodman 2000); research debt & interactive distillation (Olah & Carter 2017); AI sycophancy (Perez et al. 2022; Sharma et al. 2024). | Formalizing Audience-of-1 as a **disposable anti-sycophantic residual view anchored to a value-free immutable DAG**, and demonstrating on 4,058 real PTEN variants that sycophantic personalization is strictly worse than static 1-to-$N$ broadcast while residual compilation wins 4.9×–11.5×. |
| **T4. Negative-Result Phase Transition** | **Fully established:** File-drawer problem (Rosenthal 1979); Ioannidis (2005); exact Markov/Bayesian false-canonization drift threshold (Nissen et al. 2016); Registered Reports (Chambers 2013; Nosek et al. 2018). | Lean 4 verification of the exact integer drift threshold and integration into the L2 DMS benchmark. *(No new theoretical result claimed.)* |
| **T5. Calibration Anchors & 4-Quadrant `H_split`** | Physical calibration standards (NIST metrology; Maerkl & Quake 2007 MITOMI; Rube et al. 2022 ProBound $K_D$-seq; Alexandari et al. 2023 Affinity Distillation). Random-effects heterogeneity (DerSimonian & Laird 1986) & model expansion (Box 1980). PTEN abundance-vs-activity divergence at catalytic sites was reported directly by Matreyek et al. (2018), Mighell et al. (2018), and Suiter et al. (2020) / Cagiada et al. (2021). | **Factorised publishing-architecture ablation** showing raw data alone fails on RMSE without anchors, demonstrating that **shared anchors double as a zero-oracle automated contamination detector**, and proving why a single canonical Living Model (`Arch 4`) fails on real biological `H_split` conflicts while a branching 4-quadrant DAG recovers them. |
| **T6a. Dual References & Merkle Logs** | Merkle trees (Merkle 1987); Certificate Transparency (Laurie, Langley & Kasper 2013, RFC 6962); Trusty URIs (Kuhn & Dumontier 2014); RO-Crate + Nanopublication integration (Groth et al. 2010; Soiland-Reyes et al. 2022); AI-era structured verification graphs / Blueprints (arXiv:2605.10425, 2026) and Ansätze Continual Graph Memory (arXiv:2610.02945, 2026). | Unified Lean 4 dominance check (`dual_reference_dominates_frozen_and_mutable`) and working prototype connecting Merkle prospective proofs to lot-level transitive invalidation on L2 SELEX/DMS. |
| **T6b–d. Multi-Lab Replication Law ($w_{\text{lab}}^\star$)** | **Mathematically equivalent to classical two-stage cluster sampling optimal allocation** proved by **Cochran (1953, 1977, *Sampling Techniques*, Ch. 10)**: $m_{\text{opt}} = \sqrt{(c_1/c_2)(S_2^2/S_1^2)}$. | Applying Cochran's two-stage allocation directly to **multi-lab systematic bias $\tau^2$ vs. within-lab width** as the multi-agent counterpart to `solving-biology`'s single-agent cycle–budget law, with a pure Lean 4 Cauchy–Schwarz proof. *(The algebraic inequality itself is classical.)* |

**Honest bottom line on originality:** Most individual mathematical components here are established in separate literatures (statistical decision theory, survey sampling, philosophy of science, distributed systems, and quantitative genomics). The genuine contribution is **(1) unifying them into one machine-checked formal framework** (22 Lean 4 theorems, zero `sorry`), **(2) sharpening the `fetch-reference` vs. `identity-reference` separation and anti-sycophantic Audience-of-1 residual compilation**, and **(3) empirically auditing five competing publishing architectures head-to-head on real multi-lab MAX SELEX and PTEN DMS data**, revealing unexpected quantitative failure modes (uncalibrated raw data losing to PFM, sycophantic AI losing to static PDFs, single Living Models failing on `H_split`, and shared anchors acting as zero-oracle contamination detectors).

---

## 3. Bibliography

### Philosophy & Sociology of Science
- **Hume, D. (1739).** *A Treatise of Human Nature*, Book III, Part I, Section I. (Is–ought / fact–value separation.)
- **Jeffrey, R. C. (1956).** Valuation and Acceptance of Scientific Hypotheses. *Philosophy of Science*, 23(3), 237–246. (Why scientists should publish probabilities/evidence rather than value-laden binary accept/reject verdicts.)
- **Merton, R. K. (1942).** Science and Technology in a Democratic Order (reprinted as *The Normative Structure of Science*, 1973). *Journal of Legal and Political Sociology*, 1, 115–126. (CUDOS norms.)
- **Rudner, R. (1953).** The Scientist Qua Scientist Makes Value Judgments. *Philosophy of Science*, 20(1), 1–6. (Inductive risk argument rebutted by Jeffrey 1956.)
- **Simon, H. A. (1962).** The Architecture of Complexity. *Proceedings of the American Philosophical Society*, 106(6), 467–482. (Near-decomposability and timescale separation.)
- **Strevens, M. (2003).** The Role of the Priority Rule in Science. *Journal of Philosophy*, 100(2), 55–79.
- **Zollman, K. J. S. (2007).** The Communication Structure of Epistemic Communities. *Philosophy of Science*, 74(5), 574–587; and **Zollman, K. J. S. (2010).** The Epistemic Benefit of Transient Diversity. *Erkenntnis*, 72(1), 17–35.
- **Rosenstock, S., Bruner, J., & O'Connor, C. (2017).** In Epistemic Networks, Is Less Really More? *Philosophy of Science*, 84(2), 234–252.

### Statistical Decision Theory, Sampling & Publication Bias
- **Andrews, I., & Shapiro, J. M. (2021).** A Model of Scientific Communication. *Econometrica*, 89(5), 2117–2142.
- **Andrews, I., & Shapiro, J. M. (2025).** Communicating Scientific Uncertainty via Approximate Posteriors. *Working Paper*.
- **Blackwell, D. (1951).** Comparison of Experiments. *Proceedings of the Second Berkeley Symposium on Mathematical Statistics and Probability*, 93–102; and **Blackwell, D. (1953).** Equivalent Comparisons of Experiments. *Annals of Mathematical Statistics*, 24(2), 265–272.
- **Box, G. E. P. (1980).** Sampling and Bayes' Inference in Scientific Modelling and Robustness. *JRSS-A*, 143(4), 383–430.
- **Chambers, C. D. (2013).** Registered Reports: A New Publishing Initiative at *Cortex*. *Cortex*, 49(3), 609–610.
- **Cochran, W. G. (1953 / 3rd ed. 1977).** *Sampling Techniques*, Chapter 10 (Subsampling with Units of Equal Size). Wiley. (Classical square-root optimal subsample/cluster allocation.)
- **DerSimonian, R., & Laird, N. (1986).** Meta-Analysis in Clinical Trials. *Controlled Clinical Trials*, 7(3), 177–188.
- **Ioannidis, J. P. A. (2005).** Why Most Published Research Findings Are False. *PLOS Medicine*, 2(8), e124.
- **Lehmann, H. P., & Goodman, S. N. (2000).** Bayesian Communication: A Clinically Significant Paradigm for Electronic Publication. *JAMIA*, 7(3), 254–266.
- **Lindley, D. V. (1956).** On a Measure of the Information Provided by an Experiment. *Annals of Mathematical Statistics*, 27(4), 986–1005.
- **Nissen, S. B., Magidson, T., Gross, K., & Bergstrom, C. T. (2016).** Publication Bias and the Canonization of False Facts. *eLife*, 5, e21451.
- **Rosenthal, R. (1979).** The File Drawer Problem and Tolerance for Null Results. *Psychological Bulletin*, 86(3), 638–641.

### Scientific Knowledge Objects, Epistemic Infrastructure & AI Era
- **Dolstra, E. (2006).** *The Purely Functional Software Deployment Model* (Nix). PhD thesis, Utrecht University.
- **Groth, P., Gibson, A., & Velterop, J. (2010).** The Anatomy of a Nanopublication. *Information Services & Use*, 30(1–2), 51–56.
- **Hinsen, K. (2014 / 2015).** ActivePapers: A Platform for Publishing and Archiving Computer-Aided Research. *F1000Research*, 3:289.
- **Jones, S. M., Van de Sompel, H., Shankar, H., Klein, M., Tobin, R., & Grover, C. (2016).** Scholarly Context Adrift: Three out of Four URI References Lead to Changed Content. *PLOS ONE*, 11(12), e0167475.
- **Klein, M., Van de Sompel, H., Sanderson, R., Shankar, H., Balakireva, L., Zhou, K., & Tobin, R. (2014).** Scholarly Context Not Found: One in Five Articles Suffers from Reference Rot. *PLOS ONE*, 9(12), e115253.
- **Kuhn, T., & Dumontier, M. (2014).** Trusty URIs: Verifiable, Immutable, and Permanent Digital Artifacts for Linked Data. *ESWC 2014*, LNCS 8465, 395–410.
- **Laurie, B., Langley, A., & Kasper, E. (2013).** Certificate Transparency. *IETF RFC 6962*.
- **Merkle, R. C. (1987).** A Digital Signature Based on a Conventional Encryption Function. *CRYPTO '87*, LNCS 293, 369–378.
- **Olah, C., & Carter, S. (2017).** Research Debt. *Distill*, 2(3), e5.
- **Sharma, M., et al. (2024).** Towards Understanding Sycophancy in Language Models. *ICLR 2024*.
- **Soiland-Reyes, S., et al. (2022).** Packaging Research Artefacts with RO-Crate. *Data Science*, 5(2), 97–138.
- **Sutton, R. S. (2019).** *The Bitter Lesson*.
- **Epistemic Infrastructures / Blueprints (2026).** Epistemic Infrastructures of Science in AI Era Should Rebalance Costs of Generation and Verification. *arXiv:2605.10425*.
- **Ansätze (2026).** Continual Graph Memory and Community Infrastructure for AI Mathematical Discovery. *arXiv:2610.02945*.

### Biological L2 Datasets & Quantitative Genomics Benchmarks
- **Alexandari, A. M., et al. (2023).** De Novo Distillation of Thermodynamic Affinity from Deep Learning Regulatory Sequence Models of In Vivo Protein–DNA Binding. *bioRxiv / PMC10197627*.
- **Cagiada, M., et al. (2021).** Understanding the Origins of Loss of Protein Function by Analyzing the Effects of Thousands of Variants on Activity and Abundance. *Molecular Biology and Evolution*, 38(8), 3235–3246.
- **Jolma, A., et al. (2013).** DNA-Binding Specificities of Human Transcription Factors. *Cell*, 152(1–2), 327–339. (ENA `ERP001824`.)
- **Maerkl, S. J., & Quake, S. R. (2007).** A Systems Approach to Measuring the Binding Energy Landscapes of Transcription Factors. *Science*, 315(5809), 233–237.
- **Matreyek, K. A., et al. (2018).** Multiplex Assessment of Protein Variant Abundance by Massively Parallel Sequencing. *Nature Genetics*, 50(6), 874–882. (MaveDB `urn:mavedb:00000013-a-1`.)
- **Mighell, T. L., Evans-Dutson, S., & O'Roak, B. J. (2018).** A Saturation Mutagenesis Approach to Understanding PTEN Lipid Phosphatase Activity and Genotype–Phenotype Relationships. *AJHG*, 102(5), 943–955. (MaveDB `urn:mavedb:00000054-a-1`.)
- **Rastogi, C., et al. (2018).** Accurate and Sensitive Quantification of Protein–DNA Binding Affinity. *PNAS*, 115(16), E3692–E3701. (ENA `PRJEB25690`.)
- **Rube, H. T., et al. (2022).** Prediction of Protein–Ligand Binding Affinity from Sequencing Data with Interpretable Machine Learning (ProBound). *Nature Biotechnology*, 40, 1520–1527.
- **Yin, Y., et al. (2017).** Impact of Cytosine Methylation on DNA Binding Specificities of Human Transcription Factors. *Science*, 356(6337), eaaj2239. (ENA `PRJEB14744`.)
