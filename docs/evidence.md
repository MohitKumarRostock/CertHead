---
title: Evidence for model selection and intervention decisions
description: The model selection and intervention studies provide reproducible evidence about performance, privacy and cost. Separate experiments assess performance within groups and the probability of excess review demand.
---

<a id="what-can-you-reproduce"></a>

<a id="evidence-for-model-selection-and-performance-guarantees"></a>

<a id="what-can-another-team-verify"></a>

<a id="evidence-for-model-selection-and-decisions-to-seek-help"></a>

# Evidence for model selection and intervention decisions

The studies illustrate two applications of the [CertHead framework](foundations.md). A prediction study examines whether a model meets the requirements for use on a specified set of records. An intervention study examines whether changing the way a service handles a request improves the outcome while limiting disclosure. The studies use different data and support different conclusions.

The [introductory guide](guide.md) explains how to interpret a certificate. For the [decision to consult a second source](joint.md), a reviewer can compare the results with the specified costs and privacy limits. For the [prediction study](wind.md), a reviewer can reconstruct model selection and authorization from released summaries and a simulated event log. Application to an operating service requires evidence that it satisfies the study assumptions.

| Question | Evidence available |
|---|---|
| Can a reduction in cost coincide with a privacy violation? | The [language-model study](language-models.md) holds the rule and fees fixed and varies the information available to the recipient. |
| How much could a service pay for additional evidence? | The [cost comparison](application.md#illustration-of-a-purchasing-decision) combines the modeled minimum saving with an illustrative annual volume and fixed integration cost. The prices and annual volume are hypothetical. |
| Can another team reproduce the model choices? | The package contains the summaries used in the wind study. The [reproduction procedure](reproduce.md) also tests whether the verifier detects a deliberate change. |
| Could a qualifying model miss most positive cases in one group or exceed review capacity? | [Synthetic examples](assurance.md#reproduce-the-illustration-with-python) specify group sizes and review probabilities. The **Review demand** panel in the [demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) illustrates the effect of varying the composition of a batch and the available capacity. |
| Would additional checks change the decision? | A [retrospective prototype](#retrospective-assessment-of-model-selection) would have withheld predictions in all five periods after adding criteria for individual groups and excess review demand. These checks fall outside the nine standard requirements. |
| Independent reports | The [2.2.0 intervention register](intervention-results.md) separates software, mathematical and service evidence. The [2.1.0 prediction register](dashboard.md#community-reports) covers the earlier prediction protocol. |

<a id="reproducibility-of-the-joint-assessment"></a>

<a id="can-a-reviewer-reproduce-the-decision-to-seek-help"></a>

<a id="how-the-same-rule-can-pass-fail-or-remain-unresolved"></a>

## How joint failures and disclosure affect intervention decisions

The [language-model calculation](language-models.md#recorded-judgments-and-errors) has two distinct stages. The [archived benchmark](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/ATTRIBUTION.txt) describes how to reconstruct the two error counts from model scores. The [evaluation kit](evaluate.md) uses the counts to assess a hypothetical service. Reproducing the second stage does not require running the model or collecting new judgments.

The [assessment kit](evaluate.md) supplies the input probabilities and exact expected results for four intervention decisions. The [earlier study](research/12.26/CertHead-Phase-12.26.pdf#page=10) and the [current calculation](language-models.md#relation-to-the-earlier-study) use the same 2,147 SNLI judgments but different prices and assumptions about dependence. Their minimum savings against the first site are 1.182867 and 0.008461 cost units per 1,000 requests, respectively, when recomputed in version 2.2.0.

The [public installation test](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) examined the v2.2.0 software from GitHub and PyPI. Both the ready-to-install Python package, called a *wheel*, and the source distribution matched their [published checksums](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/release/2.2.0/SHA256SUMS).

A fresh installation from PyPI reproduced three [decisions based on synthetic evidence](joint.md). In each case the service processes five requests together and may consult a second source for one of them. An observer sees an instruction identifying the selected request or indicating that no consultation takes place.

The comparison varies two conditions. The first is the upper limit on how often both sources lack the same answer within each group. The second is whether the observer can also identify the source that supplied the answer.

| Upper limit on the probability that both sources lack the answer | What the recipient sees | Result |
|---|---|---|
| 1/51 | The instruction alone | The rule meets the privacy, risk and cost requirements under every allowed condition. |
| 1/48 | The instruction alone | The evidence allows both acceptable and unacceptable outcomes. The result is unresolved. |
| 1/51 | The instruction and which source supplied the answer | The additional disclosure violates the privacy limit. The rule is excluded. |

The first two cases differ only in the permitted frequency of simultaneous absences. The higher limit allows some situations in which the intervention loses its cost advantage. In the first and third cases, the performance calculation is identical. Disclosing the source of the answer is sufficient to exclude the intervention in the third case.

The [platform tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) covered 14 combinations of operating system, processor architecture and Python version. Each passed 48 tests and a check that the original v2.1.0 installation could be restored.

A [separate test of the original evaluation kit](https://github.com/MohitKumarRostock/CertHead/actions/runs/52714939453) used Intel and Apple silicon Macs, Windows and Linux. Every installation reproduced seven software checks, six exact mathematical cases and fourteen cost calculations. Repeating the same examples on each platform establishes reproducibility for those configurations. The tests do not estimate performance in an operating service.

<a id="released-evidence"></a>

<a id="reproducing-model-selection-decisions"></a>

<a id="how-can-a-reader-check-the-five-model-choices"></a>

<a id="reproducing-five-model-choices"></a>

## Reproducibility of model selection

The prediction study used historical power measurements from four ENGIE turbines at La Haute Borne, available through OpenOA. The study simulated the timing of prediction requests, the costs and the delays in receiving measured power values. Published summaries allow a reviewer to verify the model choices without access to individual measurements.

The following commands require a fresh environment with Python 3.10 or later. The distribution name is `certhead-ai`, and the Python import name is `certhead`. The [evaluation kit for the historical study](evaluation.md) uses v2.1.0 in a separate environment.

```sh
python -m pip install certhead-ai==2.2.0
python -I -m certhead verify
```

A successful run returns `"verified": true` and `"deployable": false`. The first result confirms that the verifier reproduced the recorded decisions. The second indicates that the report grants no permission to issue predictions.

The [verification guide](verification.md) gives the expected evidence identifier. The v2.1.0 evaluation kit changes the number of reports in a copy of the file and checks whether the verifier rejects it. A complete reproducibility report includes unsuccessful and incomplete attempts.

The selected model met all nine requirements in each of the five evaluation periods. On one occasion, authorization expired before the next decision. The service withheld 36 predictions during that interval.

<a id="additional-project-evaluation"></a>

<a id="prototype-tests-of-subgroup-performance-and-review-capacity"></a>

<a id="could-additional-safeguards-change-a-decision"></a>

## Laboratory tests of additional safeguards

The nine prediction requirements concern overall performance and privacy. A separate laboratory prototype assessed performance within groups and the probability of exceeding review capacity. The project team tested the prototype on 24 December 2026 with AI assistance and the published v2.1.0 package. All 50 tests passed, and all 109 installed package files matched the distribution. The [community register](dashboard.md#community-reports) records independent reports separately.

<a id="two-synthetic-tasks"></a>

<a id="subgroup-requirements-for-classification-and-regression"></a>

<a id="what-happened-when-each-group-had-to-meet-its-own-limits"></a>

### Performance requirements for individual groups

One experiment classified parts for inspection. A second experiment predicted a numerical value within a fixed range, a task called *bounded regression*. Each experiment used 20,000 synthetic records with known outcomes. The prototype assessed each group specified in the study plan against four requirements.

| Quantity for the group | Requirement |
|---|---|
| Number of records | Lower bound of at least 1,000 |
| Number of positive cases | Lower bound of at least 100 |
| Expected squared error on a scale from 0 to 1 | Upper bound of at most 0.10 |
| Expected fraction of positive cases flagged for review, called recall | Lower bound of at least 70% |

A separate requirement limited the probability of exceeding review capacity to 5%. It applied to the full evaluation set and to every possible combination of input ranges in a separate batch of 100 cases.

| Task | Result under the nine requirements in v2.1.0 | Result under the additional requirements |
|---|---|---|
| Inspection | The classifier met all nine requirements. The lower bound on overall recall exceeded 83%. | **The prototype withheld the prediction before reading the input.** Recall was too low in the lower range of sensor values, and risk was too high in the upper range. The data could neither identify a required defect type nor establish that capacity for 28 reviews per 100 inputs was sufficient. |
| Bounded regression | The model met all nine requirements. The true values were 2 or 8 hours within a range of 0 to 10 hours. | **The prototype allowed human review.** The full dataset and the group in the upper range met the group requirements. The simulation allowed 93 reviews per 100 inputs. After simulated approval, the device sent one randomized message. |

In the regression experiment, a monitoring error prevented the system from processing the next input even though authorization remained valid. The suspension persisted after the computer restarted.

The groups and available review capacity differed between experiments. These results cannot establish which model performed better. Tests on one computer also leave open how an operating site would verify the encoder, maintain reliable time, recover from interruption and enforce suspension across processes.

<a id="five-completed-industrial-cohorts"></a>

<a id="five-evaluation-periods-in-the-wind-study"></a>

<a id="retrospective-evaluation-of-subgroup-and-capacity-requirements"></a>

<a id="would-the-extra-checks-have-changed-earlier-decisions"></a>

<a id="applying-stricter-criteria-to-earlier-decisions"></a>

### Retrospective assessment of model selection

The team assessed the additional requirements using summaries from the [wind simulation](wind.md). In each period, the four group requirements applied to all records together and separately to each of three wind speed ranges. The analysis assumed capacity for 45 reviews per 100 inputs.

Each row identifies the selected prediction model, or *head*, by its number. A wind speed range failed if at least one requirement was violated. The result was inconclusive if the available summaries could neither confirm that all requirements held nor establish a violation.

| Period | Records | Original decision | Ranges that failed | Inconclusive ranges | Decision with extra checks |
|---|---:|---|---:|---:|---|
| 1 | 51,754 | Select head 6 | 0 | 3 | Withhold predictions |
| 2 | 50,960 | Renew authorization for head 6 | 2 | 1 | Withhold predictions |
| 3 | 51,865 | Switch to head 0 | 2 | 1 | Withhold predictions |
| 4 | 51,791 | Renew authorization for head 0 | 0 | 3 | Withhold predictions |
| 5 | 52,022 | Renew authorization for head 0 | 2 | 1 | Withhold predictions |

The five sets contained **258,392 records**. In every period the full set met the four group requirements and the 45% workload limit. Of the 15 assessments of individual wind speed ranges, six failed and nine were inconclusive. In the lowest range, the model rarely requested review and the evidence never established that at least 100 cases were positive.

The assessment of review capacity for batches of 100 inputs was inconclusive in every period. The team could not establish that the probability of needing more than 45 reviews remained at or below 5% for every possible combination of wind speeds. The study recorded no actual queue lengths.

The additional criteria would have prevented predictions in all five periods. This result describes a retrospective comparison with the simulation’s original decisions. The group assessments apply only to wind speed ranges. Groups defined by other variables require separate evidence.

<a id="how-to-contribute-evidence"></a>

<a id="evidence-from-independent-evaluations"></a>

<a id="what-makes-an-evaluation-independent"></a>

<a id="evidence-from-outside-the-project"></a>

## Independent evaluation and evidence from other sites

An outside evaluator identifies the claim in advance and documents all attempts, prior knowledge and assistance. For an independent derivation, the reviewer records a solution to the [prediction worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) or the [intervention worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/worksheet.md) before seeing reference answers or software output. A reviewer who already knows a particular result can still check its calculation.

A prediction study at another site identifies the encoder, the information to protect, the model used for comparison and the groups to assess. The plan states how many cases the team can review and what happens when a prediction is unavailable. Protected data and operational records remain at the site.

[Evaluation options](participate.md) · [Study protocol](validation.md) · [Prediction reports · 2.1.0](dashboard.md#community-reports) · [Intervention results · 2.2.0](intervention-results.md) · [Citation of the software and research](citation.md)
