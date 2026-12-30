<a id="joint-privacy-and-risk-certification-for-trustworthy-ai"></a>

# Can a service automate decisions when reference judgments may be wrong?

**[Research Release 12.5](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · 29 December 2026**

A service must handle a minimum share of cases automatically. It can also ask for human review. In this study the service knows only which group a case belongs to. For each case, it makes a fresh random choice using a probability set for that group. The recipient sees only the instruction to act or request review.

Risk is the probability of a defect among cases handled automatically. The rule must limit how much more likely either instruction is in one group than in another. A reference check flags possible defects, but some judgments may be wrong. The analysis considers every pattern of defects consistent with the evidence and the allowed number of errors.

- The **favorable risk** is the lowest risk attainable by any permitted rule under the most favourable possible pattern. If even this risk exceeds the limit, no permitted rule works.
- The **robust risk** is the smallest worst-case risk a single rule can achieve. If it meets the limit, one rule works for every possible pattern.

If the favorable risk meets the limit but the robust risk exceeds it, the decision remains open. To assess how a fixed service will perform on new cases, the report gives a separate statistical test. A privacy guarantee for the instruction does not cover an answer sent to a user.

| Resource | Scope |
|---|---|
| [Manuscript](CertHead-Research-12.5.pdf) | Mathematical results, statistical assumptions, comparisons and limitations |
| [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [Offline study](CertHead-Research-12.5.html) | How errors in reference answers change the decision for 200 hypothetical cases |
| [Complete research kit](CertHead-Research-12.5-Kit.zip) | LaTeX sources, calculations, two demonstrations, recorded experiments and study templates |
| [Proposed pilot](CertHead-Research-12.5-Pilot.pdf) | When better evidence could help an operator avoid unnecessary training costs |
| [SHA-256 digests](DOWNLOADS.sha256) · [BibTeX](CITATION.bib) · [Attribution](NOTICE) | File integrity, citation and reuse |

<a id="verification"></a>

## How to check the files and repeat the calculations

The four downloads and a trusted copy of the checksum file belong in the same folder. The first command checks the files against that list. A mismatch requires investigation before extraction. The remaining commands use Python 3.12 and its standard library.

```sh
sha256sum -c DOWNLOADS.sha256
python -m zipfile -e CertHead-Research-12.5-Kit.zip extracted
cd extracted/CertHead-Research-12.5
python -IB check.py
python -IB evidence/pool/assess.py evidence/pool/example.json
```

Opening `index.html` in the extracted folder displays both examples. When Node.js is available, `python -IB web/check_study.py` compares the risk bounds with a general calculation. It checks the displayed comparisons at all 2,045,610 settings.

The online study starts with two groups of 100 cases. The known counts of flagged cases leave the decision open. The example in `evidence/pool/example.json` uses counts with added random noise for three groups of 50 cases. Here all permitted rules fail. Neither result authorizes operation.

## Illustration with language-model services

In the [three simulations](../language-services/README.md), the service that retrieved publication dates received approval. A service that retrieved sections of a manual received no approval in either assessment. The demonstration repeats the original statistical test, which multiplies terms from the observations. Section 9 explains why this test may often withhold approval even when a service qualifies. It presents an alternative that can detect a qualifying service more reliably as the sample grows under the stated conditions.

The calculations use recorded results. They neither run the models again nor check whether the reference judgments were correct. The project used AI assistance. The report has not undergone independent peer review. A prospective study would be needed to assess industrial performance and financial savings.

[Research archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5) · [Scientific paper](https://arxiv.org/abs/2612.36569v1) · [Review instructions and service risk](https://mohitkumarrostock.github.io/CertHead/language-services/) · [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · [Joint assessment in v2.2.0](../../docs/joint.md)
