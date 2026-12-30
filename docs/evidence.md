---
title: Evidence for model selection and decisions to seek help
description: A reader can check the decisions from public inputs, compare the tests across platforms and see how subgroup performance and review capacity affected a separate study.
---

<a id="what-can-you-reproduce"></a>

<a id="evidence-for-model-selection-and-performance-guarantees"></a>

<a id="what-can-another-team-verify"></a>

# Evidence for model selection and decisions to seek help

A rule for requesting help can meet a privacy limit when the recipient sees a call instruction and fail when the recipient also learns who supplied the answer. In a separate prediction study, a model met every requirement for the full dataset while the evidence left important questions open for smaller groups.

The [introductory guide](guide.md) explains how to read these results. A reviewer of the [decision to seek help](joint.md) can check the calculation against stated costs and disclosure limits. A reviewer of the [prediction study](wind.md) can reconstruct model choices and authorizations from released summaries and a simulated event log. Determining whether the assumptions apply to a particular service requires evidence from that service.

| Question | Evidence available |
|---|---|
| How can the same rule save costs yet fail the privacy test? | The [language-model study](language-models.md) holds the rule and fees fixed and changes the information visible to a recipient. |
| Can another team reproduce the model choices? | The package contains the summaries used in the wind study. The [reproduction procedure](reproduce.md) also tests whether the verifier detects a deliberate change. |
| Could a qualifying model miss most positive cases in one group or overload reviewers? | [Synthetic examples](assurance.md#reproduce-the-illustration-with-python) specify group sizes and review probabilities. The **Review demand** panel in the [demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) lets readers vary the mix of inputs and the number of review places. |
| Would additional checks change the decision? | A separate prototype examined performance in specific groups and the probability of excess review demand. These checks fall outside the nine requirements for prediction. |
| What have independent evaluators reported? | The [community register](dashboard.md#community-reports) lists reports after review and with the evaluator’s consent. |

<a id="reproducibility-of-the-joint-assessment"></a>

<a id="can-a-reviewer-reproduce-the-decision-to-seek-help"></a>

## How the same rule can pass, fail or remain unresolved

The [public installation test](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) checked the v2.2.0 software from GitHub and PyPI. Both the ready-to-install Python package, called a *wheel*, and the source distribution matched their [published checksums](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/release/2.2.0/SHA256SUMS).

A fresh installation from PyPI reproduced three [synthetic decisions](joint.md). In each case, a service can call a second source when the first may lack an answer. The recipient sees an instruction identifying the request that receives a call, if any. Two assumptions change across the three cases. The first limits how often both sources can lack the answer in each group. The second specifies whether the recipient also learns which source supplied it.

| Upper limit on the probability that both sources lack the answer | What the recipient sees | Result |
|---|---|---|
| 1/51 | The instruction alone | The rule meets the privacy, risk and cost requirements under every allowed condition. |
| 1/48 | The instruction alone | The evidence allows both acceptable and unacceptable outcomes. The result is unresolved. |
| 1/51 | The instruction and which source supplied the answer | The additional disclosure violates the privacy limit. The rule is excluded. |

The first two rows differ only in the permitted overlap of missing answers. A wider range leaves the benefit uncertain. The first and third rows have the same performance calculation. Disclosure alone rules out the intervention in the third row.

The [platform tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) covered 14 combinations of operating system, processor architecture and Python version. Each passed 48 tests and a check that the original v2.1.0 installation could be restored.

A [separate test of the evaluation kit](https://github.com/MohitKumarRostock/CertHead/actions/runs/52714939453) used Intel and Apple silicon Macs, Windows and Linux. Each installation reproduced seven software checks, six exact mathematical cases and fourteen cost calculations. The same examples ran on each system. These project tests document software behavior on the tested configurations. They give no estimate of performance in a live service.

<a id="released-evidence"></a>

<a id="reproducing-model-selection-decisions"></a>

<a id="how-can-a-reader-check-the-five-model-choices"></a>

## Reproducing five model choices

The prediction study used a different kind of evidence. Its published summaries let a reviewer check how the software chose between models without reading individual turbine measurements.

The following commands use a fresh environment with Python 3.10 or later. The distribution is `certhead-ai` and the import name is `certhead`. The earlier [evaluation kit](evaluation.md) uses v2.1.0 in a separate environment.

```sh
python -m pip install certhead-ai==2.2.0
python -I -m certhead verify
```

A successful run returns `"verified": true` and `"deployable": false`. The first confirms that the verifier reproduced the recorded decisions. The second means that the report grants no permission to issue predictions.

The [verification guide](verification.md) gives the expected evidence identifier. The v2.1.0 evaluation kit changes the number of reports in a copy of the file and checks whether the verifier rejects it. A complete reproducibility report includes unsuccessful and incomplete attempts.

The study used historical measurements from four ENGIE turbines at La Haute Borne, available through OpenOA. It simulated the request times, costs and delays in receiving measured power values. The selected model met all nine requirements in each of five periods. Its authorization expired once before the next decision. The service withheld 36 predictions during that gap.

<a id="additional-project-evaluation"></a>

<a id="prototype-tests-of-subgroup-performance-and-review-capacity"></a>

<a id="could-additional-safeguards-change-a-decision"></a>

## Laboratory tests of additional safeguards

The nine requirements cover overall performance and privacy. A separate laboratory prototype asked whether each group received adequate review and whether demand could exceed capacity. The team tested it on 24 December 2026 with AI assistance and the published v2.1.0 package. All 50 tests passed and all 109 installed package files matched the distribution. The [community register](dashboard.md#community-reports) counts independent reports separately.

<a id="two-synthetic-tasks"></a>

<a id="subgroup-requirements-for-classification-and-regression"></a>

<a id="what-happened-when-each-group-had-to-meet-its-own-limits"></a>

### Performance requirements for individual groups

One experiment used a model that classifies inspected parts. A second used a model that predicts a numerical value within a fixed range, a task called *bounded regression*. Each study used 20,000 synthetic records with known outcomes. The prototype applied four requirements to each group named in the plan.

| Quantity for the group | Requirement |
|---|---|
| Number of records | Lower bound of at least 1,000 |
| Number of positive cases | Lower bound of at least 100 |
| Expected squared error on a scale from 0 to 1 | Upper bound of at most 0.10 |
| Expected fraction of positive cases flagged for review, called recall | Lower bound of at least 70% |

A separate check required the probability of exceeding review capacity to be at most 5%. It applied to the full evaluation set and to every mix of input ranges in a separate batch of 100 cases.

| Task | Result under the nine requirements in v2.1.0 | What the additional checks changed |
|---|---|---|
| Inspection | The classifier met all nine requirements. The lower bound on overall recall exceeded 83%. | **The prototype withheld the prediction before reading the input.** Recall was too low in the lower range of sensor values. Risk was too high in the upper range. The data could neither identify one required defect type nor establish that 28 places per 100 inputs would suffice. |
| Bounded regression | The model met all nine requirements. The true values were 2 or 8 hours within a range of 0 to 10 hours. | **The prototype allowed human review.** The full dataset and the group in the upper range met the group requirements. The simulation allowed 93 reviews per 100 inputs. After simulated approval, the device sent one randomized message. |

In the regression experiment a monitoring error blocked the next input even though authorization was still valid. The suspension persisted after the computer restarted.

The groups and capacities differed between experiments, so their outcomes cannot rank the two models. Tests on one computer leave open how a site would check its encoder, maintain a reliable clock, recover after a restart and enforce suspension across processes.

<a id="five-completed-industrial-cohorts"></a>

<a id="five-evaluation-periods-in-the-wind-study"></a>

<a id="retrospective-evaluation-of-subgroup-and-capacity-requirements"></a>

<a id="would-the-extra-checks-have-changed-earlier-decisions"></a>

### Applying stricter criteria to earlier decisions

After the [wind simulation](wind.md), the team used the released summaries to assess additional requirements. In each period, the four group requirements applied to all records together and separately to each of three wind speed ranges. The analysis also considered a capacity of 45 reviews per 100 inputs.

Each prediction model, or *head*, has a number in the table. Each wind speed range has a result for each period. A range failed if it violated at least one requirement. The result was inconclusive if the available summaries could not establish whether all the requirements held.

| Period | Records | Original decision | Ranges that failed | Inconclusive ranges | Decision with extra checks |
|---|---:|---|---:|---:|---|
| 1 | 51,754 | Select head 6 | 0 | 3 | Withhold predictions |
| 2 | 50,960 | Renew authorization for head 6 | 2 | 1 | Withhold predictions |
| 3 | 51,865 | Switch to head 0 | 2 | 1 | Withhold predictions |
| 4 | 51,791 | Renew authorization for head 0 | 0 | 3 | Withhold predictions |
| 5 | 52,022 | Renew authorization for head 0 | 2 | 1 | Withhold predictions |

The five sets contained **258,392 records**. In every period the full set met the four group requirements and the 45% workload limit. Across the 15 evaluations of individual wind speed ranges, six failed and nine were inconclusive. In the lowest range, where the model rarely requested review, the evidence never established that 100 or more cases were positive.

The test for batches of 100 inputs remained inconclusive in every period. The team could not establish that the chance of needing more than 45 reviews stayed at or below 5% for every possible mix of wind speeds. No actual queue lengths were measured.

Under the additional criteria, the service would have withheld predictions in all five periods. The original decisions remain the outcomes of the simulation. The group results apply to wind speed ranges. Assessing groups defined by another variable requires separate evidence.

<a id="how-to-contribute-evidence"></a>

<a id="evidence-from-independent-evaluations"></a>

<a id="what-makes-an-evaluation-independent"></a>

## Evidence from outside the project

An outside evaluator identifies the claim in advance and documents all attempts, prior knowledge and assistance. For an independent derivation, the reviewer records a solution to the [prediction worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) or the [intervention worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/worksheet.md) before seeing reference answers or software output. A reviewer who already knows a particular result can still check its calculation.

A study at another site identifies the encoder, the information to protect, the model used for comparison and the groups to assess. The plan states how many cases the team can review and what happens when a prediction is unavailable. Protected data and operational records remain at the site.

[Evaluation options](participate.md) · [Study protocol](validation.md) · [Independent results](dashboard.md#community-reports) · [Citation of the software and research](citation.md)
