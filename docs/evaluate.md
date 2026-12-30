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

[Download the evaluation kit](intervention/CertHead-2.2.0-Evaluation-Guide.zip) [Compare the costs](intervention/cost.html)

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

The [evaluation kit](intervention/CertHead-2.2.0-Evaluation-Guide.zip) includes the [study materials](https://github.com/MohitKumarRostock/CertHead/tree/main/evaluation/2.2.0), an offline cost calculator and a plan for a study in the intended service. The [SHA-256 checksum](intervention/CertHead-2.2.0-Evaluation-Guide.zip.sha256) identifies this download. A match with the published value helps a reviewer check that the file is intact.

The [original archive](intervention/CertHead-2.2.0-Evaluation.zip) and its [checksum](intervention/CertHead-2.2.0-Evaluation.zip.sha256) identify the materials used in the cross-platform study. Both kits use the same Python programs and the same CertHead 2.2.0 distribution.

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

The [interactive comparison](intervention/cost.html) measures cost in units of one failed request. At the original prices, the rule costs less on average than either site used alone in both examples under every condition allowed by the evidence. Suppose the supplier adds **0.100 units per 1,000 calls** and no extra fee per request.

| Example | Minimum saving per 1,000 requests at original prices | Minimum saving per 1,000 requests after the surcharge |
| --- | ---: | ---: |
| Synthetic evidence | +0.038155 | +0.028630 |
| [Language-model judgments](language-models.md) | +0.008461 | −0.001054 |

The synthetic example retains a cost advantage under every permitted condition. In the language-model example, the surcharge makes the proposed rule more expensive under at least one permitted condition. The negative minimum alone cannot establish how often the service would incur a loss.

The [purchasing example](application.md#illustration-of-a-purchasing-decision) shows how annual volume and fixed costs affect the decision. A service study compares the proposed rule with the current procedure on the same eligible requests. It requires local evidence about costs, missing records, delays and what each recipient can observe. Operators retain control throughout the study. A verified calculation cannot authorize deployment.

<a id="reporting-a-result-or-proposing-a-study"></a>

<a id="how-can-i-report-a-result-or-propose-a-study"></a>

## Evaluation reports and proposals for service studies

The [public GitHub form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) accepts voluntary summaries and nonconfidential enquiries. A hypothetical example can describe the current procedure, the proposed change and the recipients who could observe contact with a second source. An evaluation report should disclose prior knowledge of the results, assistance received and any connection to the project. The evaluator may retain the [local report](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/report.md) privately.

Public submissions must exclude private records, prompts, responses, logs, commercial terms and identifying details. Suspected incorrect certification, unauthorized predictions and security or privacy incidents require the [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy).

[Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Prediction study in v2.1.0](evaluation.md) · [Citation and reuse](citation.md)
