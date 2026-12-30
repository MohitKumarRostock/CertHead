---
title: Validation and reproducibility
description: Published statistics support verification of five model selection decisions. Separate studies examine privacy, subgroup recall and the probability of exceeding review capacity.
---

<a id="what-can-you-reproduce"></a>

# Evidence for model selection and performance guarantees

CertHead v2.2.0 supports two kinds of verification. In the [joint assessment](joint.md), a reviewer checks a decision using a case, an agreement and a record of the calculation. In the [prediction study](wind.md), a reviewer reconstructs model selection and authorization from released statistics and a simulated event log. Both procedures check whether the conclusion follows from the supplied evidence. The accuracy of the inputs requires separate assessment.

| Research question | Evidence and method |
|---|---|
| Can another team reproduce the model selection decisions? | The package contains the statistics used in the wind study. The [reproduction procedure](reproduce.md) also tests whether the verifier detects a deliberate change. |
| Can a qualifying model miss most positive cases in a subgroup or exceed review capacity? | [Synthetic examples](assurance.md#reproduce-the-illustration-with-python) specify group sizes and review probabilities. The **Review demand** panel in the [demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) varies the input mix and available slots. |
| When would additional safeguards withhold a prediction? | Separate prototype experiments tested subgroup requirements and limits on the probability of excess review demand. These tests fall outside the nine prediction requirements. |
| Which results have independent evaluators reported? | The [community register](dashboard.md#community-reports) lists reports after review and with the evaluator’s consent. |

## Reproducibility of the joint assessment

The [public installation test](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) compared the v2.2.0 wheel and source distribution downloaded from GitHub and PyPI against their [published checksums](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/release/2.2.0/SHA256SUMS). A clean installation from PyPI reproduced all three [synthetic decisions](joint.md). With only the instruction visible, a joint absence limit of 1/51 in each group supported the rule. Raising the limit to 1/48 left the result unresolved. Retaining the limit of 1/51 and revealing the supplier led to exclusion on privacy grounds.

The [platform tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) covered 14 combinations of operating system, processor architecture and Python version. Each combination passed 48 tests and a check that the original v2.1.0 installation could be restored. These tests document software behavior on the configurations examined. They provide no estimate of performance in a live service.

<a id="released-evidence"></a>

## Reproducing model selection decisions

The following commands use an isolated environment with Python 3.10 or later. The distribution is `certhead-ai` and the import name is `certhead`. The earlier [evaluation kit](evaluation.md) uses v2.1.0 in a separate environment.

```sh
python -m pip install certhead-ai==2.2.0
python -I -m certhead verify
```

A successful run returns `"verified": true` and `"deployable": false`. The first value confirms that the verifier reproduced the recorded decisions. The second indicates that the report grants no permission to issue predictions.

The [verification guide](verification.md) lists the expected evidence identifier. The evaluation kit changes the number of reports in a copy of the file and checks whether the verifier rejects the altered copy. A complete reproducibility report includes failed and incomplete attempts.

The wind study used historical measurements from four ENGIE turbines at La Haute Borne, available through OpenOA. The study simulated the request times, delays in receiving measured power values and costs. The selected model met all nine requirements in each of five periods. Its authorization expired once before the next decision, so the service withheld 36 predictions during that interval.

<a id="additional-project-evaluation"></a>

## Prototype tests of subgroup performance and review capacity

In a laboratory evaluation of a separate prototype with the published v2.1.0 package, all 50 tests passed and all 109 installed package files matched the distribution. The CertHead team conducted the evaluation with AI assistance on 24 December 2026. The [community register](dashboard.md#community-reports) counts independent reports separately.

<a id="two-synthetic-tasks"></a>

### Subgroup requirements for classification and regression

The study examined a binary classifier for inspection and a bounded regression model. Each experiment used 20,000 synthetic labeled evaluation records. The prototype applied four requirements to each group specified in the plan.

| Quantity for the group | Requirement |
|---|---|
| Number of records | The lower bound must be at least 1,000. |
| Number of positive cases | The lower bound must be at least 100. |
| Expected squared error on the normalized target | The upper bound must be at most 0.10. |
| Expected fraction of positive cases flagged for review | The lower bound must be at least 70%. |

The prototype also checked whether the probability that requests would exceed review capacity was at most 5%. This requirement applied both to the full evaluation set and to every possible mix of feature intervals in a separate batch of 100 inputs.

| Task | CertHead v2.1.0 results | Decision under the additional safeguards |
|---|---|---|
| Inspection | The classifier met all nine requirements. The lower bound on overall recall exceeded 83%. | **The prototype withheld the prediction before reading the input.** Recall fell below the required level in the lower feature interval. Risk exceeded its limit in the upper interval. The data could neither identify one required defect type nor establish that 28 review slots per 100 inputs were sufficient. |
| Bounded regression | The model met all nine requirements. The targets were 2 or 8 hours within a range of 0 to 10 hours. | **The prototype allowed human review.** The full dataset and the upper feature interval met the group requirements. The simulation allowed 93 reviews per 100 inputs. After simulated approval, the device sent one randomized message. |

In the regression experiment, a monitoring error blocked the next input while the model still had a valid authorization. The suspension persisted after the computer restarted.

The two experiments used different groups and review capacities. Their outcomes cannot establish which model performs better. Tests on one computer leave open how a site would verify the encoder, maintain a reliable clock, recover after a restart and enforce suspension across processes.

<a id="five-completed-industrial-cohorts"></a>

<a id="five-evaluation-periods-in-the-wind-study"></a>

### Retrospective evaluation of subgroup and capacity requirements

A retrospective analysis examined whether the selected models would have met additional requirements in each of five evaluation periods. The team specified the requirements after the [wind simulation](wind.md) and used only released statistics. In each period the analysis applied all four group requirements to the entire evaluation set and separately to each of three wind speed intervals. It also assessed a review capacity of 45 cases per 100 inputs.

A prediction head is a task-specific model fitted to features from a fixed encoder. The table identifies each head by its number in the study. A failed interval violated at least one requirement. An inconclusive interval lacked sufficient evidence to establish whether all requirements held.

| Period | Records | Decision in the simulation | Intervals that failed | Inconclusive intervals | Decision under the additional safeguards |
|---|---:|---|---:|---:|---|
| 1 | 51,754 | Select head 6 | 0 | 3 | Withhold predictions |
| 2 | 50,960 | Renew authorization for head 6 | 2 | 1 | Withhold predictions |
| 3 | 51,865 | Switch to head 0 | 2 | 1 | Withhold predictions |
| 4 | 51,791 | Renew authorization for head 0 | 0 | 3 | Withhold predictions |
| 5 | 52,022 | Renew authorization for head 0 | 2 | 1 | Withhold predictions |

The five evaluation sets contained **258,392 records**. In every period, the full set met the group requirements and the workload requirement at the 45% limit. The results differed across wind speed intervals. Six of the 15 interval evaluations failed and nine were inconclusive. In the lowest interval, the evidence could not establish that at least 100 cases were positive in any period.

The separate test for batches of 100 inputs remained inconclusive in all five periods. The analysis could not establish that the probability of more than 45 reviews was at most 5% for every possible mix of wind speeds. The study measured no actual queue lengths. These retrospective calculations had no effect on the decisions in the simulation.

The prediction rule assigns a low probability of review to inputs in the lowest wind speed interval. The subgroup results apply to groups defined by wind speed. Assessing recall for groups defined by another variable would require separate evidence for those groups.

<a id="how-to-contribute-evidence"></a>

## Evidence from independent evaluations

An independent evaluation specifies the claim in advance and documents all attempts. In an independent mathematical review, the evaluator records a solution to the [worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) before consulting the reference answers.

A study at another site identifies the encoder, the protected unit, the reference model and the groups to evaluate. The plan specifies how many cases the team can review in a given period and what operators will do when a prediction is unavailable. Protected data and operational records remain at the site.

[Choose an evaluation](participate.md) · [Read the protocol](validation.md) · [View independent results](dashboard.md#community-reports) · [Cite the software and research](citation.md)
