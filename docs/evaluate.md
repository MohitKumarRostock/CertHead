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

[Download the evaluation kit](intervention/CertHead-2.2.0-Evaluation.zip) [Compare the costs](intervention/cost.html)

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

A [checksum](intervention/CertHead-2.2.0-Evaluation.zip.sha256) is a value calculated from a file to detect changes in its contents. The published value identifies the archive tested on 30 December 2026. The [source files](https://github.com/MohitKumarRostock/CertHead/tree/main/evaluation/2.2.0) include the worksheet, a separate solution, the programs and a report template.

The example uses Python 3.10 or later in a new virtual environment. Both commands run in the extracted folder. The first checks the downloaded [Python package](https://pypi.org/project/certhead-ai/2.2.0/) against the checksum listed in `requirements.txt` before installation. The second runs the study and displays the results locally. The kit also describes offline installation.

~~~sh
python -I -m pip install --only-binary=:all: --no-deps --require-hashes -r requirements.txt
python -I run_study.py
~~~

Seven checks cover installation, three decisions and three deliberately altered inputs. Each check tests whether the program produces the expected result. For example, the verifier must reject a decision record that no longer agrees with the evidence. The report distinguishes an unexpected result from an attempt that could not proceed. The [worked example](joint.md) explains the three decisions.

The [project tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52714939453) reproduced the kit on macOS with both Apple silicon and Intel processors, on Windows and on Linux. The [release tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) cover the software itself. Independent findings require separate evidence from reviewers outside the project.

<a id="commercial-feasibility"></a>

<a id="would-the-same-result-hold-in-a-service"></a>

<a id="costs-and-evidence-in-a-proposed-service"></a>

## Expected cost and evidence from the intended service

The benefit of preventing a failure depends on its cost relative to the cost of obtaining evidence. The [interactive comparison](intervention/cost.html) expresses both costs in units of one failed request. At the assumed prices, each example yields a lower expected cost than either source used alone under every permitted condition. When both examples incur the same additional fee for each contact with the second source, only one retains this advantage under every permitted condition.

The [language-model illustration](language-models.md) shows how to reproduce the price comparison. A financial assessment requires local prices and evidence on the frequency of missing records and delays. The [application guide](application.md) describes a study in which the two sources can supply the same underlying answer. The proposed rule runs alongside ordinary operations while operators retain control. A verified calculation cannot authorize deployment.

<a id="reporting-a-result-or-proposing-a-study"></a>

<a id="how-can-i-report-a-result-or-propose-a-study"></a>

## Evaluation reports and proposals for service studies

The [public GitHub form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) accepts voluntary summaries and nonconfidential enquiries. A hypothetical example can describe the current procedure, the proposed change and the recipients who could observe contact with a second source. An evaluation report should disclose prior knowledge of the results, assistance received and any connection to the project. The evaluator may retain the [local report](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/report.md) privately.

Public submissions must exclude private records, prompts, responses, logs, commercial terms and identifying details. Suspected incorrect certification, unauthorized predictions and security or privacy incidents require the [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy).

[Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Prediction study in v2.1.0](evaluation.md) · [Citation and reuse](citation.md)
