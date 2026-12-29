# Joint privacy and risk certification for trustworthy AI

CertHead Research Release 12.5, Revision 1 · 29 December 2026

**[Research Release 12.5, Revision 1](https://mohitkumarrostock.github.io/CertHead/research/12.5/)** derives two exact risk bounds for a fixed population with known groups, a randomized review instruction and imperfect reference judgments. The first determines when the evidence excludes every permitted rule. The second determines when one rule meets the requirements under every compatible assignment of true labels. Assessing a fixed service for future use requires separate evidence.

The report distinguishes a recipient who observes an answer from a coordinator who receives only a randomized review instruction while the answer stays local. Language models and historical industrial records illustrate these observation limits. The [original 12.5 release](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5) preserves the first report, calculations and checksums.

| Resource | Scope |
|---|---|
| [Manuscript](CertHead-Research-12.5.pdf) | Mathematical results, comparisons, experiments and limitations |
| [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [offline HTML](CertHead-Research-12.5.html) | A fixed population, private binary decisions and uncertain labels |
| [Complete research kit](CertHead-Research-12.5-Kit.zip) | LaTeX sources, calculations, two demonstrations, experimental replay and study templates |
| [Proposed site pilot](CertHead-Research-12.5-Pilot.pdf) | A study of a cancellable investment with illustrative costs |
| [SHA-256 digests](DOWNLOADS.sha256) · [BibTeX](CITATION.bib) · [Attribution](NOTICE) | Integrity and reuse |

## Verification

From the directory containing the four downloads and the digest file, run the following commands on a system with Python 3.12.

```sh
sha256sum -c DOWNLOADS.sha256
python -m zipfile -e CertHead-Research-12.5-Kit.zip extracted
cd extracted/CertHead-Research-12.5
python -IB check.py
python -IB evidence/pool/assess.py evidence/pool/example.json
```

The offline checks use the Python standard library. Open index.html from the extracted folder for both illustrations. With Node.js also installed, `python -IB web/check_study.py` checks the bounds against the general solver and the displayed comparisons at all 2,045,610 settings.

The interactive study starts unresolved for two groups of 100 with known flag counts. The separate example in `evidence/pool/example.json` excludes the specified family using noisy counts for three groups of 50. Neither calculation grants operating permission.

The three [historical decisions](../language-services/README.md) are unchanged. The date service received approval in simulation and both manual assessments withheld it. The original product test remains in that replay. Section 9 of the new report shows why it can lose power and gives a consistent alternative.

These are internal research checks. They do not repeat model inference, prove the accuracy of references, or establish prospective industrial performance or savings. The AI-assisted manuscript has not undergone independent peer review. No stable software guarantee, version or authorization changes with this release.

[Stable software v2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · [Original research paper](https://arxiv.org/abs/2612.36569v1) · [Phase 12.0 archive](https://mohitkumarrostock.github.io/CertHead/language-services/)
