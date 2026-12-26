# Originality Audit & Verified References

## 1. Honest Originality Audit: Already Known vs. Newly Synthesised / Verified

Most individual mathematical components of Distributed Science were proved decades ago in separate disciplines (decision theory, survey sampling, philosophy of science, metrology, cryptography, and metascience). We did **not** invent standalone new theorems for those classical pillars, nor did we merely re-prove Mertonian norms (Merton 1942).

### A. Relation to Mertonian Norms (Merton, 1942)
- **Alignment:** Communalism, Universalism, Disinterestedness, and Organized Skepticism align qualitatively with sharing sufficient evidence, strict fact–value separation, denominator-complete negative-result reporting, and cross-lab verification.
- **Three quantitative corrections to naive Mertonian norms:**
  1. *Zollman effect (Zollman 2007, 2010):* Broadcasting uncalibrated early verdicts universally to myopic/herding agents can reduce long-run community accuracy by collapsing transient diversity.
  2. *Exact replication boundary (`T6b–d`):* Independent cross-lab replication is **not** unconditionally optimal — when between-lab systematic bias $\tau^2 = 0$, splitting across labs wastes fixed setup cost $\alpha$; only $\tau^2 > 0$ justifies multi-lab replication.
  3. *Open raw data fails without metrology (`T5`, real MAX SELEX):* Naive pooling of open raw sequencing reads across labs degrades absolute RMSE relative to a calibrated summary until shared physical calibration anchors are included.
- **Outside Merton (1942):** Optimal fetch-vs-identity reference thresholds (`T1`), anti-sycophantic Audience-of-1 AI compilation (`T3`), and no-oracle branching DAGs for biological context splits (`T5c`, `T6a`).

### B. Established in Prior Literature (Explicitly Credited)
- **Strict fact–value separation & inadmissibility of binary verdicts (`T2`):** Hume (1739) on is–ought separation; Jeffrey (1956, *Philosophy of Science*) directly refuting Rudner (1953) by arguing scientists must report probabilities rather than value-laden accept/reject decisions; Blackwell (1951, 1953) on comparison of experiments; Andrews & Shapiro (2021, *Econometrica*; 2025) proving sufficient statistics / bounded-regret approximate posteriors dominate decision rules for heterogeneous audiences; Lehmann & Goodman (2000) on Bayesian communication.
- **Negative-result canonization phase transition (`T4`):** Rosenthal (1979) file-drawer problem; Ioannidis (2005); Nissen et al. (2016, *eLife*) deriving the exact Bayesian community drift threshold for false canonization. Our Lean 4 proof machine-verifies Nissen et al.'s threshold rather than claiming a new theorem.
- **Multi-lab optimal width $w_{\text{lab}}^\star = \sqrt{(\alpha/\beta)(\sigma^2/\tau^2)}$ (`T6d`):** Algebraically identical to Cochran's (1953, 1977, *Sampling Techniques*, Ch. 10) classical two-stage cluster-sampling optimal allocation $m_{\text{opt}} = \sqrt{(c_1/c_2)(S_2^2/S_1^2)}$, applied here to between-lab systematic bias $\tau^2$ vs. within-lab sampling variance $\sigma^2$.
- **Reference rot, executable packaging, Merkle logs & PTEN active-site split:** Klein et al. (2014) and Jones et al. (2016) measuring scholarly reference rot; Hinsen (2014, 2015) documenting runtime bit-rot and ActivePapers; Kuhn & Dumontier (2014) Trusty URIs / Nanopublications; Soiland-Reyes et al. (2022) RO-Crate; Merkle (1987) hash trees; Laurie, Langley & Kasper (2013, RFC 6962) Certificate Transparency logs; Matreyek et al. (2018) and Mighell et al. (2018) characterizing PTEN abundance vs. catalytic activity; AI-era typed verification graphs (Blueprints, `arXiv:2605.10425`; Ansätze, `arXiv:2610.02945`).

### C. What Is Genuinely Added / Newly Sharpened Here
1. **Formal separation of fetch-references vs. identity-references (`T1`):** Proving in Lean 4 that inlining everything below $s_j^\star$ (driving $k_{\text{fetch}}^\star \to 0$ for methods/code/anchors when primary data is ~90%+, verified on real MAX FASTQs and PTEN CSVs) while retaining 100% of 32-byte cryptographic identity-references strictly dominates both citation-by-pointer (link rot) and isolated containers without shared provenance hashes (dependence blindness `F08`/`F17`).
2. **Anti-sycophantic Audience-of-1 residual compilation over a value-free DAG (`T3`):** Proving in Lean 4 and confirming on 4,058 real PTEN variants that sycophantic AI personalization performs strictly worse than static 1-to-$N$ broadcast, whereas anti-sycophantic decision-residual compilation beats both by large margins.
3. **Factorised head-to-head publishing-architecture ablation on real L2 biology (`MAX` SELEX + `PTEN` DMS):** Isolating each mechanism separately — demonstrating why raw data alone fails on RMSE without calibration anchors, why shared physical anchors double as a zero-oracle automated contamination detector, and why a single canonical Living Model (`Arch 4`) breaks on biological `H_split` conflicts while a branching 4-quadrant DAG recovers them cleanly.
4. **Unified compiler-verified formal + executable stack:** Coupling all six laws in one zero-`sorry` Lean 4.37.1 development (`FormalDistributedScience.lean`) directly to runnable SKO core and L2 biological benchmarks.

---

## 2. Bibliography

### Decision Theory, Epistemology & Philosophy of Science
- **Andrews, I., & Shapiro, J. M. (2021).** A Model of Scientific Communication. *Econometrica*, 89(5), 2117–2142. doi:10.3982/ECTA17782
- **Blackwell, D. (1951).** Comparison of Experiments. *Proceedings of the Second Berkeley Symposium on Mathematical Statistics and Probability*, 93–102.
- **Blackwell, D. (1953).** Equivalent Comparisons of Experiments. *Annals of Mathematical Statistics*, 24(2), 265–272. doi:10.1214/aoms/1177729032
- **Cochran, W. G. (1953 / 1977).** *Sampling Techniques* (3rd ed., Ch. 10: Two-Stage Sampling). Wiley.
- **Hume, D. (1739).** *A Treatise of Human Nature*, Book III, Part I, Section I.
- **Ioannidis, J. P. A. (2005).** Why Most Published Research Findings Are False. *PLoS Medicine*, 2(8), e124. doi:10.1371/journal.pmed.0020124
- **Jeffrey, R. C. (1956).** Valuation and Acceptance of Scientific Hypotheses. *Philosophy of Science*, 23(3), 237–246. doi:10.1086/287489
- **Jonard, N., et al. (2025).** Network epistemology and transient diversity dynamics (cited in session synthesis; revisit exact bibliographic details if citing in external manuscripts).
- **Lehmann, H. P., & Goodman, S. N. (2000).** Bayesian Communication: A Clinically Significant Paradigm for Electronic Publication. *Journal of the American Medical Informatics Association*, 7(3), 254–266. doi:10.1136/jamia.2000.0070254
- **Merton, R. K. (1942).** A Note on Science and Democracy (later *The Normative Structure of Science*). *Journal of Legal and Political Sociology*, 1, 115–126.
- **Nissen, S. B., Magidson, T., Gross, K., & Bergstrom, C. T. (2016).** Publication bias and the canonization of false facts. *eLife*, 5, e21451. doi:10.7554/eLife.21451
- **Rosenstock, S., Bruner, J., & O'Connor, C. (2017).** In Epistemic Networks, Is Less Really More? *Philosophy of Science*, 84(2), 234–252. doi:10.1086/690717
- **Rosenthal, R. (1979).** The file drawer problem and tolerance for null results. *Psychological Bulletin*, 86(3), 638–641. doi:10.1037/0033-2909.86.3.638
- **Rudner, R. (1953).** The Scientist Qua Scientist Makes Value Judgments. *Philosophy of Science*, 20(1), 1–6. doi:10.1086/287231
- **Sutton, R. (2019).** The Bitter Lesson. http://www.incompleteideas.net/IncIdeas/BitterLesson.html
- **Zollman, K. J. S. (2007).** The Communication Structure of Epistemic Communities. *Philosophy of Science*, 74(5), 574–587. doi:10.1086/525605
- **Zollman, K. J. S. (2010).** The Epistemic Benefit of Transient Diversity. *Erkenntnis*, 72(1), 17–35. doi:10.1007/s10670-009-9194-6

### Digital Scientific Objects, Provenance, Reference Rot & Cryptography
- **Hinsen, K. (2014).** Computational science: Shifting the focus from tools to models. *F1000Research*, 3, 101. doi:10.12688/f1000research.3978.2
- **Hinsen, K. (2015).** ActivePapers: A platform for publishing and archiving computer-aided research. *F1000Research*, 3, 289. doi:10.12688/f1000research.5773.3
- **Jones, S. M., Van de Sompel, H., Shankar, H., Klein, M., Tobin, R., & Grover, C. (2016).** Scholarly Context Adrift: Three out of Four URI References Lead to Changed Content. *PLoS ONE*, 11(12), e0167475. doi:10.1371/journal.pone.0167475
- **Klein, M., Van de Sompel, H., Sanderson, R., Shankar, H., Balakireva, L., Zhou, K., & Tobin, R. (2014).** Scholarly Context Not Found: One in Five Articles Suffers from Reference Rot. *PLoS ONE*, 9(12), e115253. doi:10.1371/journal.pone.0115253
- **Kuhn, T., & Dumontier, M. (2014).** Trusty URIs: Verifiable, Immutable, and Permanent Digital Artifacts for Linked Data. *ESWC 2014*, LNCS 8465, 395–410. doi:10.1007/978-3-319-07443-6_27
- **Laurie, B., Langley, A., & Kasper, E. (2013).** Certificate Transparency. *IETF RFC 6962*. doi:10.17487/RFC6962
- **Merkle, R. C. (1987).** A Digital Signature Based on a Conventional Encryption Function. *CRYPTO '87*, LNCS 293, 369–378. doi:10.1007/3-540-48184-2_32
- **Soiland-Reyes, S., et al. (2022).** Packaging research artefacts with RO-Crate. *Data Science*, 5(2), 97–138. doi:10.3233/DS-210053
- **AI-era typed verification graphs (2026):** *Blueprints* (`arXiv:2605.10425`) and *Ansätze* (`arXiv:2610.02945`) — referenced in session synthesis on generation–verification asymmetry.

### Real L2 Biological Datasets (Track 2 Benchmark)
- **Jolma, A., et al. (2013).** DNA-Binding Specificities of Human Transcription Factors. *Cell*, 152(1–2), 327–339. doi:10.1016/j.cell.2012.12.009 — ENA study `ERP001824` (`MAX_TGACCT20NGA_Y_1/3/4`: `ERR195305`, `ERR195307`, `ERR195308`).
- **Yin, Y., et al. (2017).** Impact of cytosine methylation on DNA binding specificities of human transcription factors. *Science*, 356(6337), eaaj2239. doi:10.1126/science.aaj2239 — ENA study `PRJEB14744` (`MAX_ESY_TGACCT20NGA_4`: `ERR1536734`).
- **Rastogi, C., et al. (2018).** Accurate and sensitive quantification of protein-DNA binding affinity. *PNAS*, 115(16), E3692–E3701. doi:10.1073/pnas.1714376115 — ENA study `PRJEB25690` (`MAX Round0`: `ERR2486690`; `MAX Round1`: `ERR2486689`).
- **Matreyek, K. A., et al. (2018).** Multiplex assessment of protein variant abundance by massively parallel sequencing. *Nature Genetics*, 50(6), 874–882. doi:10.1038/s41588-018-0122-z — MaveDB `urn:mavedb:00000013-a-1` (PTEN VAMP-seq abundance).
- **Mighell, T. L., Evans-Dutson, S., & O'Roak, B. J. (2018).** A Saturation Mutagenesis Approach to Understanding PTEN Lipid Phosphatase Activity and Genotype-Phenotype Relationships. *American Journal of Human Genetics*, 102(5), 943–955. doi:10.1016/j.ajhg.2018.03.018 — MaveDB `urn:mavedb:00000054-a-1` (PTEN lipid phosphatase activity).
