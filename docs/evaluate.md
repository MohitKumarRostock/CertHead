---
title: Evaluation of a second source of evidence in CertHead 2.2.0
description: The intervention study tests whether one rule for obtaining additional evidence meets privacy, reliability and cost requirements together.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.2.0 &nbsp; / &nbsp; Research and industry</div>

<a id="independent-evaluation-of-private-intervention"></a>

<a id="how-can-you-test-the-decision"></a>

<a id="evaluating-a-request-for-help"></a>

# Evaluation of a <span class="ch-name">second source of evidence</span>

This study applies the [CertHead framework](foundations.md) to a decision about obtaining additional evidence. One rule determines when a service consults a second source and when it uses the response. The assessment asks whether that rule limits disclosure, controls failures and reduces expected cost under every condition consistent with the evidence.

<div class="ch-links" markdown="1">

[Intervention kit · 2.2.0](intervention/CertHead-2.2.0-Assessment.zip) [Evidence register](intervention-results.md)

</div>
</div>

**Independent mathematical review.** Reviewers begin with the [worksheet without answers](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/worksheet.md). They record their reasoning, results and the date before consulting any solution, example or program output.

<a id="three-ways-to-contribute"></a>

<a id="which-question-would-you-like-to-answer"></a>

<a id="three-questions-about-the-same-decision"></a>

## Complementary forms of evidence

In the [language-model example](language-models.md), a document review service returns a judgment together with the passage a reader needs to check it. Two sites store the same judgment. A call to the second site can recover a missing passage. It also incurs a charge and may reveal which passage the first site lacks.

A calculation can be reproducible even when its assumptions do not describe the intended service. Each form of evaluation answers a different question. A dated record identifies the work performed, the inputs, the prior information available to the evaluator and the conclusion the evidence supports.

| Assessment | Method | Evidence to report |
| --- | --- | --- |
| Software reproduction | The evaluator checks three cases, then changes the recorded result, the evidence and the information visible to the recipient, one at a time. | Installation outcome, agreement with each expected result and detection of each change. |
| Mathematical assessment | For a batch of five requests, the service can contact the second source for at most one request. The reviewer derives a limit on what the contact reveals and the price at which the expected saving disappears. | Assumptions, derivation, examples that attain the limits and a comparison with all possible cases in the exercise. |
| Reconstruction from archived scores | The evaluator applies the recorded classification rule to saved scores and checks the error counts against the published totals. | Dataset partition, selection rule, threshold, group sizes and discrepancies. |
| New model run | The evaluator applies an identified model to the specified inputs and compares the new scores and classifications with the archive. | Model revision, preprocessing, numerical precision, runtime and any changed classifications. |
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

A **verified exclusion** counts as a successful reproduction when exclusion is the expected result. A failed verification means that the record did not pass the checks. These outcomes occupy different columns in the [report form](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/report.md).

The [intervention register](intervention-results.md) identifies the scope of each test. The original [cross-platform study](https://github.com/MohitKumarRostock/CertHead/actions/runs/52714939453) concerns the earlier study archive. Its platform coverage cannot be inferred for later additions.

<a id="commercial-feasibility"></a>

<a id="would-the-same-result-hold-in-a-service"></a>

<a id="costs-and-evidence-in-a-proposed-service"></a>

## Expected cost and evidence from the intended service

The [interactive comparison](intervention/cost.html) measures cost in units of one failed request. At the original prices, the rule costs less on average than either site used alone in both examples under every condition allowed by the evidence. The second pricing scenario adds **0.100 units per 1,000 calls** and leaves the fee per request unchanged.

| Example | Minimum saving per 1,000 requests at original prices | Minimum saving per 1,000 requests after the surcharge |
| --- | ---: | ---: |
| Synthetic evidence | +0.038155 | +0.028630 |
| [Language-model judgments](language-models.md) | +0.008461 | −0.001054 |

The synthetic example retains a cost advantage under every permitted condition. In the language-model example, the surcharge makes the proposed rule more expensive under at least one permitted condition. The negative minimum alone cannot establish how often the service would incur a loss.

The [purchasing calculation](application.md#illustration-of-a-purchasing-decision) includes eligible volume and a fixed integration cost. The [supplier comparison](intervention/purchasing.html) compares the original limit on late calls with a tighter limit at a quoted premium. Both are conditional calculations. A service study also needs paired observations, measurements of delays under the proposed workload and a comparison with current practice.

### Evidence from a proposed service

A study can observe both sites on the same requests while the current procedure continues to determine actual decisions. The [field plan](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/field-plan.md) identifies the recipients who may see a call, the records available for independent review and the conditions for stopping. Measuring only requests that receive a call leaves the failure rate on other requests unknown.

The analysis specifies the observation period, sampling unit and rules for missing outcomes before data collection. Shared outages or repeated requests can invalidate an independence assumption. If several probabilities are estimated, the uncertainty analysis must cover the relevant inputs together. A change in one input at a time shows sensitivity to that input. It cannot demonstrate that the decision holds across the joint range.

The [purchasing example](application.md#what-further-evidence-can-establish) illustrates the difference between an observed frequency and an upper confidence limit. A study of decision value also records the proposed action before and after evaluation, the actual comparison procedure, study costs and any observed consequences. A favorable estimate alone leaves realized savings unknown.

<a id="reporting-a-result-or-proposing-a-study"></a>

<a id="how-can-i-report-a-result-or-propose-a-study"></a>

## Evaluation reports and proposals for service studies

The [2.2.0 register](intervention-results.md) separates project checks, independent assessment and service evidence. The [public GitHub form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) accepts voluntary summaries and nonconfidential enquiries. A hypothetical example can describe the current procedure, the proposed change and the recipients who could observe contact with a second source. An evaluation report should disclose prior knowledge of the results, assistance received and any connection to the project. The evaluator may retain the [local report](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/report.md) privately.

Public submissions must exclude private records, prompts, responses, logs, commercial terms and identifying details. Suspected incorrect certification, unauthorized predictions and security or privacy incidents require the [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy).

[Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Prediction study in v2.1.0](evaluation.md) · [Citation and reuse](citation.md)
