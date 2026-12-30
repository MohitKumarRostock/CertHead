---
title: Evaluation of a second source of evidence in CertHead 2.2.0
description: Mathematical analysis, software reproduction and service studies address different aspects of the decision to obtain missing evidence from a second source.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.2.0 &nbsp; / &nbsp; Research and industry</div>

<a id="independent-evaluation-of-private-intervention"></a>

<a id="how-can-you-test-the-decision"></a>

<a id="evaluating-a-request-for-help"></a>

# Evaluation of a <span class="ch-name">second source of evidence</span>

An AI service may require a supporting record before it can return an answer. If the record is missing, a second source may have a copy. CertHead 2.2.0 assesses whether a rule for contacting that source limits disclosure, controls failures and reduces expected cost.

<div class="ch-links" markdown="1">

[Intervention kit · 2.2.0](intervention/CertHead-2.2.0-Assessment.zip) [Evidence register](intervention-results.md)

</div>
</div>

**Independent mathematical review.** Reviewers begin with the [worksheet without answers](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/worksheet.md). They record their reasoning, results and the date before consulting any solution, example or program output.

<a id="three-ways-to-contribute"></a>

<a id="which-question-would-you-like-to-answer"></a>

<a id="three-questions-about-the-same-decision"></a>

## Complementary forms of evidence

| Assessment | Method | Evidence to report |
| --- | --- | --- |
| Software reproduction | The evaluator checks three cases, then changes the recorded result, the evidence and the information visible to the recipient, one at a time. | Installation outcome, agreement with each expected result and detection of each change. |
| Mathematical assessment | For a batch of five requests, the service can contact the second source for at most one request. The reviewer derives a limit on what the contact reveals and the price at which the expected saving disappears. | Assumptions, derivation, examples that attain the limits and a comparison with all possible cases in the exercise. |
| Service evaluation | The team compares the proposed rule with the current procedure, including the cost of each option and the information visible to each recipient. | A [local study plan](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/field-plan.md) covering outcomes, missing evidence, uncertainty and reasons to stop. |

The mathematical exercise assumes that the second source responds in time and that any available answer is correct. The software examples allow delays and incorrect answers. In both assessments the protected fact is whether the first source has the answer to one request. The privacy guarantee excludes the text of requests and responses as well as repeated disclosures.

<a id="reproduction-with-the-public-software"></a>

<a id="what-does-the-software-check"></a>

<a id="reproducing-the-software-decisions"></a>

## Reproducibility of the software decisions

The [2.2.0 assessment kit](intervention/CertHead-2.2.0-Assessment.zip) contains the [study materials](https://github.com/MohitKumarRostock/CertHead/tree/main/evaluation/2.2.0), two local calculators and a prospective service protocol. Its [SHA-256 checksum](intervention/CertHead-2.2.0-Assessment.zip.sha256) identifies this edition. The [original study archive](intervention/CertHead-2.2.0-Evaluation.zip) and [earlier guide](intervention/CertHead-2.2.0-Evaluation-Guide.zip) remain available with their respective [study](intervention/CertHead-2.2.0-Evaluation.zip.sha256) and [guide](intervention/CertHead-2.2.0-Evaluation-Guide.zip.sha256) checksums.

All commands run in the extracted directory in a fresh environment with Python 3.10 or later. The first command checks the downloaded [2.2.0 wheel](https://pypi.org/project/certhead-ai/2.2.0/) against the hash in `requirements.txt`. The study programs then run locally.

~~~sh
python -I -m pip install --only-binary=:all: --no-deps --require-hashes -r requirements.txt
python -I run_study.py
python -I check_language.py
python -I check_cost.py
python -I check_commercial.py
~~~

**Synthetic evidence.** The seven checks in `run_study.py` cover installation, three decisions and three deliberate changes. A check of altered evidence succeeds when the verifier rejects the original record against the changed inputs. A blocked attempt and a failed comparison have different meanings in the report.

**Archived language-model judgments.** The file [language.json](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/language.json) fixes the aggregate counts, case, agreement and exact reference results. The five checks in `check_language.py` cover the [four fee and disclosure cases](language-models.md#effect-of-fees-and-disclosure-on-the-certificate) and one altered decision record. These checks use the recorded counts without running the classifier.

**Costs.** The program `check_cost.py` checks the values stored in the [cost calculator](intervention/cost.html) and compares the fee formula with the software’s results. The program `check_commercial.py` reproduces the purchasing examples and tests the effect of changing one assumption at a time. With the separate [RC3 archive](https://github.com/MohitKumarRostock/CertHead/blob/c5c9cbdd162869eca9fb6e0b385e0c1605e429a7/research/12.26/CertHead-Phase-12.25-RC3.zip), its optional `--archive` argument also reconstructs the error counts from stored scores.

The [intervention register](intervention-results.md) identifies the scope of each test. The original [cross-platform study](https://github.com/MohitKumarRostock/CertHead/actions/runs/52714939453) concerns the earlier study archive. Its platform coverage cannot be inferred for later additions.

<a id="commercial-feasibility"></a>

<a id="would-the-same-result-hold-in-a-service"></a>

<a id="costs-and-evidence-in-a-proposed-service"></a>

## Expected cost and evidence from the intended service

The [interactive comparison](intervention/cost.html) measures cost in units of one failed request. At the original prices, the rule costs less on average than either site used alone in both examples under every condition allowed by the evidence. Suppose the supplier adds **0.100 units per 1,000 calls** and no extra fee per request.

| Example | Minimum saving per 1,000 requests at original prices | Minimum saving per 1,000 requests after the surcharge |
| --- | ---: | ---: |
| Synthetic evidence | +0.038155 | +0.028630 |
| [Language-model judgments](language-models.md) | +0.008461 | −0.001054 |

The synthetic example retains a cost advantage under every permitted condition. In the language-model example, the surcharge makes the proposed rule more expensive under at least one permitted condition. The negative minimum alone cannot establish how often the service would incur a loss.

The [purchasing calculation](application.md#illustration-of-a-purchasing-decision) includes eligible volume and a fixed integration cost. The [supplier comparison](intervention/purchasing.html) compares the original limit on late calls with a tighter limit at a quoted premium. Both are conditional calculations. A service study also needs paired observations, measurements of delays under the proposed workload and a comparison with current practice.

<a id="reporting-a-result-or-proposing-a-study"></a>

<a id="how-can-i-report-a-result-or-propose-a-study"></a>

## Evaluation reports and proposals for service studies

The [2.2.0 register](intervention-results.md) separates project checks, independent assessment and service evidence. The [public GitHub form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) accepts voluntary summaries and nonconfidential enquiries. A hypothetical example can describe the current procedure, the proposed change and the recipients who could observe contact with a second source. An evaluation report should disclose prior knowledge of the results, assistance received and any connection to the project. The evaluator may retain the [local report](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/report.md) privately.

Public submissions must exclude private records, prompts, responses, logs, commercial terms and identifying details. Suspected incorrect certification, unauthorized predictions and security or privacy incidents require the [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy).

[Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Prediction study in v2.1.0](evaluation.md) · [Citation and reuse](citation.md)
