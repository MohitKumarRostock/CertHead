# Joint privacy and risk certification for trustworthy AI

**[Research Release 12.5](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · 29 December 2026**

A service can limit what a review instruction reveals and still miss its risk target. The report examines a fixed population with known groups. The service uses group membership and fresh randomness to decide whether to act automatically or request review. The recipient observes only this instruction.

Risk is the probability of a defect conditional on automatic handling. Given a minimum expected share of automatic actions, a privacy constraint and a bound on reference errors, two exact risk bounds answer different questions.

- The **favorable risk** is the smallest risk over all permitted rules and compatible assignments of true labels. If it exceeds the limit, every permitted rule fails.
- The **robust risk** is the smallest worst-case risk attainable by one permitted rule. If it is at or below the limit, one rule qualifies for every compatible assignment.

If the favorable risk meets the limit but the robust risk exceeds it, the decision remains unresolved. A separate test assesses a fixed service for future use. Disclosure of an answer requires a privacy analysis of the answer itself.

| Resource | Scope |
|---|---|
| [Manuscript](CertHead-Research-12.5.pdf) | Mathematical results, statistical assumptions, comparisons and limitations |
| [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [Offline study](CertHead-Research-12.5.html) | A fixed population, private binary decisions and uncertain labels |
| [Complete research kit](CertHead-Research-12.5-Kit.zip) | LaTeX sources, calculations, two demonstrations, recorded experiments and study templates |
| [Proposed pilot](CertHead-Research-12.5-Pilot.pdf) | A decision about training expenditure that an operator can still avoid |
| [SHA-256 digests](DOWNLOADS.sha256) · [BibTeX](CITATION.bib) · [Attribution](NOTICE) | File integrity, citation and reuse |

## Verification

The commands assume that the four downloads and the trusted digest file are in the working directory. They use `sha256sum`, Python 3.12 and the standard library. A digest mismatch requires investigation before extraction.

```sh
sha256sum -c DOWNLOADS.sha256
python -m zipfile -e CertHead-Research-12.5-Kit.zip extracted
cd extracted/CertHead-Research-12.5
python -IB check.py
python -IB evidence/pool/assess.py evidence/pool/example.json
```

The file `index.html` in the extracted folder opens both illustrations. With Node.js installed, `python -IB web/check_study.py` compares the bounds with the general solver and checks the displayed comparisons across all 2,045,610 settings.

The online study begins with two groups of 100 cases and known reference counts. Its initial decision is unresolved. The example in `evidence/pool/example.json` uses noisy counts for three groups of 50 cases and excludes the specified family. Neither calculation grants permission to operate.

## Illustration with language-model services

The [three simulations](../language-services/README.md) produced one approval for the publication date service. Both assessments of procedure retrieval withheld approval. The reproduction uses the original statistical test based on a product. Section 9 explains why the test may have low power and gives a consistent alternative.

These calculations use recorded evidence. They do not repeat model inference or verify the accuracy of reference judgments. The report describes research conducted with AI assistance and has not undergone independent peer review. Industrial performance and financial savings require evidence from a prospective study.

[Research archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5) · [Scientific paper](https://arxiv.org/abs/2612.36569v1) · [Review instructions and service risk](https://mohitkumarrostock.github.io/CertHead/language-services/) · [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · [Joint assessment in v2.2.0](../../docs/joint.md)
