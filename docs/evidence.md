---
title: Validation and reproducibility
description: The CertHead v2.1.0 verifier reconstructs model selection decisions and checks when a model was authorized to issue predictions. Separate experiments examine recall within subgroups and the probability that review requests exceed capacity.
---

<a id="what-can-you-reproduce"></a>

# Evidence for model selection and performance guarantees

The CertHead v2.1.0 verifier reconstructs model selection decisions and checks when the service issued or withheld predictions. The package includes the statistics and event log for five evaluations in a simulation using historical wind turbine measurements. The project also tested a separate prototype that assesses subgroup performance and the probability of exceeding review capacity.

| Research question | Evidence and method |
|---|---|
| Can another team reproduce the model selection decisions? | The installation package contains the statistics used in the wind study. [Reconstruct the decisions and test a deliberately altered copy](reproduce.md). |
| Can a model meet the overall recall and workload requirements yet miss most positive cases in a subgroup or exceed review capacity? | The synthetic examples specify group sizes and the probability of review for each input. [Repeat the calculation](assurance.md#reproduce-the-illustration-with-python) or open **Review demand** in the [demo](https://mohitkumarrostock.github.io/CertHead/demo/). |
| When did the prototype withhold predictions? | The internal experiments below describe the conditions and outcomes. The v2.1.0 verifier covers the wind study. Testing the additional safeguards requires a separate experiment. |
| Which results have independent evaluators reported? | The [community register](dashboard.md#community-reports) lists reports after review and with the evaluator’s consent. |

<a id="released-evidence"></a>

## Reproducing model selection decisions

Install `certhead-ai==2.1.0` in an isolated environment with Python 3.10 or later. The Python import name is `certhead`.

```sh
python -m pip install certhead-ai==2.1.0
python -I -m certhead verify
```

A successful run returns `"verified": true` and `"deployable": false`. The first value confirms that the verifier reproduced the recorded decisions. The second indicates that the report grants no permission to issue predictions.

The [verification guide](verification.md) lists the expected evidence identifier. The [evaluation kit](evaluation.md) also changes the number of reports in a copy of the file and checks whether the verifier rejects the copy because of that change. A reproducibility report should include failed and incomplete attempts.

The wind study used historical measurements from four ENGIE turbines at La Haute Borne, available through OpenOA. The study simulated the request times, delays in receiving measured power values and costs. The selected model met all nine requirements in each of five periods. Its authorization expired once before the next decision, so the service withheld 36 predictions during that interval.

<a id="additional-project-evaluation"></a>

## Prototype tests of subgroup performance and review capacity

On 24 December 2026, the project team used AI assistance to test a separate prototype with the published CertHead v2.1.0 package. The team ran all 50 tests. All passed, and all 109 installed package files matched the distribution. The community register excludes these internal tests from the count of independent reports.

<a id="two-synthetic-tasks"></a>

### Subgroup requirements for classification and regression

The team tested a binary classifier for inspection and a bounded regression model. Each experiment used 20,000 synthetic labeled evaluation records. The prototype applied four requirements to each group specified in the evaluation plan.

| Quantity for the group | Requirement |
|---|---|
| Number of records | The lower bound must be at least 1,000. |
| Number of positive cases | The lower bound must be at least 100. |
| Expected squared error on the normalized target | The upper bound must be at most 0.10. |
| Expected fraction of positive cases flagged for review | The lower bound must be at least 70%. |

The prototype also checked whether the probability that requests would exceed review capacity was at most 5%. This requirement applied both to the full evaluation set and to every possible mix of feature intervals in a separate batch of 100 inputs.

| Task | CertHead v2.1.0 results | Decision under the additional safeguards |
|---|---|---|
| Inspection | The classifier met all nine requirements. The lower bound on overall recall exceeded 83%. | **The prototype withheld the prediction before reading the input.** Recall fell below the required level in the lower feature interval. Risk exceeded its limit in the upper interval. The available data could not identify one required defect type or establish that 28 review slots per 100 inputs were sufficient. |
| Bounded regression | The model met all nine requirements. The targets were 2 or 8 hours within a range of 0 to 10 hours. | **The prototype allowed human review.** The full dataset and the upper feature interval met the group requirements. The simulation allowed 93 reviews per 100 inputs. After simulated approval, the device sent one randomized message. |

In the regression experiment, a monitoring error blocked the next input while the model still had a valid authorization. The suspension persisted after the computer restarted.

The two experiments used different groups and review capacities, so their outcomes cannot establish which model performs better. The team tested one computer. A site would need to verify the encoder, clock accuracy, recovery after a restart and enforcement of a suspension across all processes.

<a id="five-completed-industrial-cohorts"></a>

<a id="five-evaluation-periods-in-the-wind-study"></a>

### Retrospective evaluation of subgroup and capacity requirements

The team examined whether the selected models would have met the additional requirements in each of the five evaluation periods. It specified these requirements after the [wind power simulation](wind.md) and used only the released statistics. In each period, the team applied the four group requirements to the entire evaluation set and separately to each of three wind speed intervals. It also assessed a review capacity of 45 cases per 100 inputs.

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

## How to contribute evidence

An independent evaluation should specify the claim in advance and document all attempts. For an independent mathematical derivation, save the solution to the [worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) before consulting the reference answers.

For an application at another site, describe the encoder, the unit protected by differential privacy, the reference model and the groups to evaluate. Specify how many cases the team can review in a given period and what operators will do when a prediction is unavailable. Keep protected data and operational records at the site.

[Choose an evaluation](participate.md) · [Read the protocol](validation.md) · [View independent results](dashboard.md#community-reports) · [Cite the software and research](citation.md)
