<a id="joint-privacy-and-risk-certification-for-trustworthy-ai"></a>

<a id="can-a-service-automate-decisions-when-reference-judgments-may-be-wrong"></a>

# Risk bounds for automation with imperfect reference judgments

**CertHead · Joint privacy and risk certification for trustworthy AI**

**[Research Release 12.5](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · 29 December 2026**

An AI service must process a minimum proportion of requests automatically. The remaining requests receive human review. The decision rule uses only the group to which each request belongs. It assigns each group a probability of automatic processing and draws a fresh random decision for each request. The recipient observes only the instruction to proceed automatically or refer the case for review.

**Risk** is the probability of a defect among automatically processed requests. The privacy requirement limits how much the probability of either instruction can differ between groups. A reference judgment indicates whether a case appears defective. Because reference judgments may be wrong, the analysis considers all patterns of actual defects consistent with the observations and the permitted number of judgment errors.

- The **favorable risk** is the minimum risk over all permitted rules and all admissible patterns of defects. If this minimum exceeds the risk limit, every permitted rule fails.
- The **robust risk** is the smallest worst-case risk that one rule can attain across all admissible patterns. If this bound meets the limit, at least one rule meets the requirement for every such pattern.

If only the favorable risk meets the limit, the evidence leaves the decision unresolved. A rule that succeeds under one pattern of defects may fail under another. The report presents a separate statistical test for future requests to a fixed service. The privacy guarantee for the instruction does not cover the answer sent to the user.

<a id="what-could-an-operator-decide"></a>

## Evidence for a training decision

The bounds can inform a decision about funding model training. If every rule that uses the permitted information fails, training another rule from the same family cannot meet the requirements. An operator can avoid that expenditure only if training would change the rule alone and the commitment can still be cancelled. Any potential saving must also account for the cost of obtaining reliable reference judgments.

| Resource | Scope |
|---|---|
| [Manuscript](CertHead-Research-12.5.pdf) | Mathematical results, statistical assumptions, comparisons and limitations |
| [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [Offline study](CertHead-Research-12.5.html) | How errors in reference answers change the decision for 200 hypothetical cases |
| [Complete research kit](CertHead-Research-12.5-Kit.zip) | LaTeX sources, calculations, two demonstrations, recorded experiments and study templates |
| [Proposed pilot](CertHead-Research-12.5-Pilot.pdf) | Assessment of training expenditure under alternative methods of obtaining reference judgments |
| [SHA-256 digests](DOWNLOADS.sha256) · [BibTeX](CITATION.bib) · [Attribution](NOTICE) | File integrity, citation and reuse |

<a id="verification"></a>

<a id="how-to-check-the-files-and-repeat-the-calculations"></a>

## File integrity and reproducibility

The first command checks the four downloads against a trusted checksum file in the same directory. A mismatch requires investigation before extraction. The remaining commands use Python 3.12 and its standard library.

```sh
sha256sum -c DOWNLOADS.sha256
python -m zipfile -e CertHead-Research-12.5-Kit.zip extracted
cd extracted/CertHead-Research-12.5
python -IB check.py
python -IB evidence/pool/assess.py evidence/pool/example.json
```

The file `index.html` in the extracted directory displays both examples. With Node.js installed, `python -IB web/check_study.py` compares the risk bounds against a general calculation for all 2,045,610 settings.

The online study uses two groups of 100 cases. Even with known counts of flagged cases, uncertainty about the reference judgments leaves the decision unresolved. The example in `evidence/pool/example.json` uses counts with added random noise for three groups of 50 cases. In this example the evidence excludes every permitted rule. Neither result authorizes operation.

## Illustration with language-model services

MiniLM, a language model, ranked the sections of a manual by relevance to a task. A response counted as complete if it contained all required sections. Selecting the five highest-ranked headings yielded 1,539 complete responses across 1,733 combinations of tasks and manuals. Direct lookup in an index of required sections yielded 1,620. The index used the task identifier and imposed no limit on the number of headings. These counts measure completeness of retrieval. They do not establish the correctness of advice generated from the retrieved text.

In the [three simulations](../language-services/README.md), the assessment approved a service that retrieved publication dates. Neither assessment of the manual retrieval service supported approval. The demonstration uses a statistical test that combines the observations by multiplying their individual contributions. Section 9 explains why this test can often withhold approval even when a service qualifies. It gives an alternative that identifies a qualifying service more reliably as the sample grows under the stated conditions.

The calculations use recorded results. They do not repeat model inference or establish that the reference judgments were correct. The project used AI assistance. The report has not undergone independent peer review. A prospective study would be needed to assess industrial performance and financial savings.

[Research archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5) · [Scientific paper](https://arxiv.org/abs/2612.36569v1) · [Review instructions and service risk](https://mohitkumarrostock.github.io/CertHead/language-services/) · [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · [Joint assessment in v2.2.0](../../docs/joint.md)
