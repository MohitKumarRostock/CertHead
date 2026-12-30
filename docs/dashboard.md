---
title: Project tests and independent evaluations
description: The evaluation register distinguishes independent reports from project tests and voluntary participation in the public demonstration.
hide: [toc]
---

<a id="benchmark-and-validation-dashboard"></a>

<a id="who-has-tested-certhead-and-what-did-they-find"></a>

# Project tests and independent evaluations

The strength of the evidence for a scientific claim depends on how it was obtained and who evaluated it. The register distinguishes reports by outside evaluators from software tests conducted by the project team. Participation in a demonstration is recorded separately.

**Verification concerns the evidence for the reported outcome.** A reviewer may verify that a test failed or that the evidence was inconclusive. The counts of verified reports and successful tests therefore have different meanings.

**CertHead 2.1.0 evaluation register** · [Evaluation options](participate.md) · [Reproduce the model choices](reproduce.md) · [Independent results](#phase-4-independent-reproduction) · [Study protocol](validation.md) · [Public report form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) · [Report template](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/validation/REPORT_TEMPLATE.md)

The [v2.2.0 evaluation](evaluate.md) concerns a different decision. It assesses whether a service can reduce failures and costs by consulting a second source while limiting what the consultation reveals. The [project tests](#project-benchmarks) include results for this assessment. The counts in the v2.1.0 register refer only to the prediction protocol. Reproducing an example does not establish a financial return or performance in an operating service.

<a id="phase-3-outreach"></a>

<a id="participation-in-the-demonstration"></a>

<a id="what-does-participation-in-the-demonstration-mean"></a>

## Participation in the public demonstration

[Interactive demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) · [Evaluation kit](evaluation.md) · [Report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/)

The [demonstration counter](https://certhead-evaluation.coyswordfish5.chatgpt.site/reach) records voluntary visits over a 90-day period from 24 December 2026 through 23 March 2027 UTC. The participation target is 500 recorded visits. The counter stores daily totals, and a browser setting discourages repeat entries. These totals do not identify the number of distinct participants.

Counts of independent evaluations exclude visits, downloads and reports submitted without consent for public listing.

<a id="community-reports"></a>

<a id="which-findings-have-outside-evaluators-reported"></a>

## Reports from outside evaluators

The register covers eight experiments defined in the [v2.1.0 protocol](validation.md). A reviewer examines each submission before publication. For a contributor without a GitHub account, a maintainer can publish an anonymized summary with the contributor’s consent.

| Experiments | Purpose of the evaluation |
|---|---|
| **V1, V2 and V4** | Whether the software installs, reproduces published decisions and detects an altered report count |
| **V3 and V5** | Whether the mathematics can be derived independently and the privacy limits justified |
| **V6 and V7** | Whether the service stops when it lacks evidence or permission and when it may resume predictions |
| **V8** | Whether the system follows a registered plan for another application |

<!-- begin community report register -->

<div class="ch-metrics">
<div><strong>0</strong><span>Active reports</span></div>
<div><strong>0</strong><span>Verified reports</span></div>
<div><strong>0</strong><span>Verified independent reports</span></div>
</div>

**The register contains no external reports.** An evaluator may report one experiment, including a test that was inconclusive or could not be completed.

<a id="phase-4-independent-reproduction"></a>

<a id="independent-reproduction-of-the-wind-study"></a>

### Independent reproduction of model selection decisions

[Reproduce model selection decisions](reproduce.md) · [How reports are reviewed](#phase-2-counting-rules)

The table counts verified independent reports on installation, model selection and detection of altered evidence. The model selection test uses the results of the wind power simulation. Repeated runs in one evaluation count as a single report.

| V1, V2 and V4 together | Reports | Interpretation |
|---|---:|---|
| All three checks passed | 0 | Successful reproductions |
| Complete with a failure | 0 | All three checks have a result and at least one failed |
| Partial or unresolved | 0 | At least one check is missing, inconclusive or blocked |

Reports in the first two rows count toward the target of five complete evaluations. A successful reproduction requires all three checks to pass.

<a id="phase-2-progress"></a>

### Evaluation targets

| Contribution | Verified | Target | Evidence |
|---|---:|---:|---|
| Independent reproduction reports | 0 | 5 | V1, V2 and V4 |
| Independent method reviews | 0 | 2 | V3 or V5 |
| External applications | 0 | 2 | V8 studies of distinct applications using distinct encoders |
| Industrial shadow evaluations | 0 | 1 | V8 conducted alongside industrial operations with human oversight |

[Choose an evaluation](participate.md) · [How the totals work](#phase-2-counting-rules)

### Coverage by experiment

| Experiment | Verified independent | Pass | Fail | Inconclusive | Blocked |
|---|---:|---:|---:|---:|---:|
| V1 · Installation | 0 | 0 | 0 | 0 | 0 |
| V2 · Model selection | 0 | 0 | 0 | 0 | 0 |
| V3 · Independent calculation | 0 | 0 | 0 | 0 | 0 |
| V4 · Evidence integrity | 0 | 0 | 0 | 0 | 0 |
| V5 · Privacy accounting | 0 | 0 | 0 | 0 | 0 |
| V6 · Insufficient evidence | 0 | 0 | 0 | 0 | 0 |
| V7 · Lifecycle | 0 | 0 | 0 | 0 | 0 |
| V8 · Application study | 0 | 0 | 0 | 0 | 0 |

<!-- end community report register -->

Each submission counts as one report. Within an experiment, a verified independent report contributes at most one outcome regardless of the number of repeated runs. The counts exclude experiments that the evaluator did not attempt.

<a id="phase-2-counting-rules"></a>

<a id="how-reports-count-toward-the-evaluation-targets"></a>

<a id="when-does-a-report-count-toward-a-target"></a>

<a id="how-the-evaluation-totals-are-calculated"></a>

### Definitions of the evaluation totals

A report may document both an installation test and a mathematical derivation. It can therefore contribute to several targets. The sum across targets may exceed the number of distinct reports.

- **Independent reproduction.** A verified independent report counts if V1, V2 and V4 each have a Pass or Fail result. The table by experiment also shows blocked and inconclusive attempts.
- **Independent method review.** A verified independent report counts once if V3, V5 or both have a Pass or Fail result.
- **External applications.** Independent teams and collaborators can both contribute. Each trial requires a verified Pass in V8. An encoder is a model that converts inputs into numerical features. The count is the largest number of qualifying trials with distinct applications and distinct fixed encoders.
- **Industrial trials alongside normal operations.** In a shadow evaluation, the model generates predictions alongside a real industrial process. People retain control, and the trial predictions cannot affect operational decisions. Each distinct application counts once. Simulations and retrospective reconstructions do not qualify. A qualifying trial can also count toward the external application target.

For either V8 target, the contributor must consent to publication of the application and encoder registration numbers and to a statement identifying whether the trial observed an industrial process.

A Pass in V8 establishes that the system followed the registered plan. Such a plan may require withholding every prediction. The report states separately whether a model met all nine prediction requirements.

<details markdown="1">
<summary>Report review and criteria for independence</summary>

- **Submitted** reports await review. **Disputed** reports contain unresolved discrepancies. Neither enters verified totals. Active totals exclude **withdrawn** reports.
- A **verified** report has been checked by a second person. The reviewer examines the scope, the contributor’s relationship to the project, the procedure and the evidence, then records a public decision.
- Independent totals exclude project contributors, collaborators and people whose relationship to the project remains uncertain. A software run can reproduce a calculation. Experiment V3 requires the evaluator’s own derivation.

[Public register](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/reports.json) · [Review procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/README.md)

</details>

<a id="project-benchmarks"></a>

<a id="what-did-the-project-team-test"></a>

## Project tests and controlled examples

The following results describe controlled examples and software tests by the project team. They do not contribute to the external evaluation totals. The final table contains the answers to the V3 exercises. An independent derivation requires the evaluator to record a solution to the [worksheet without answers](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) before consulting these results.

<a id="joint-assessment-in-v220"></a>

<a id="when-does-asking-for-help-meet-the-requirements-in-v220"></a>

<a id="privacy-and-risk-when-a-service-requests-help-in-v220"></a>

### Privacy and risk when consulting a second source in v2.2.0

A [fresh installation from PyPI](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) reproduced three [decisions based on synthetic evidence](joint.md). Each decision concerned the same rule for consulting a second source when the first might lack an answer. A strict upper bound on the frequency of simultaneous absences supported the rule. A higher upper bound left the decision unresolved. Even under the stricter bound, identifying which source supplied the answer violated the privacy requirement.

The [software tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) covered 14 combinations of operating system, processor architecture and Python version. Each configuration passed 48 tests and a check of restoration to v2.1.0. A [separate test of the evaluation kit](https://github.com/MohitKumarRostock/CertHead/actions/runs/52714939453) reproduced the examples on Intel and Apple silicon Macs, Windows and Linux. These tests establish reproducibility on the specified configurations. They provide no observations of an operating service.

<a id="prediction-with-a-fixed-encoder-in-v210"></a>

<a id="how-did-the-prediction-model-perform-in-v210"></a>

### Prediction and review in v2.1.0

The project team conducted the following checks on 24 December 2026. The [public materials](https://github.com/MohitKumarRostock/CertHead/tree/main/validation) include commands, reference data and notebooks.

<a id="internal-assurance-study"></a>

<a id="subgroup-performance-and-review-capacity"></a>

<a id="would-every-group-receive-adequate-review"></a>

<a id="differences-between-groups-and-pressure-on-reviewers"></a>

#### Group performance and demand for review

A separate laboratory prototype assessed two additional requirements. Each specified group had to meet the performance thresholds, and the probability of exceeding review capacity could not exceed a specified limit. The project team tested the prototype with AI assistance. It passed 50 tests. The [evaluation summary](evidence.md) shows that the additional requirements would have prevented predictions in all five historical periods. The [synthetic examples](assurance.md#reproduce-the-illustration-with-python) illustrate the calculations.

<a id="reproduction-kit-rehearsal"></a>

<a id="internal-test-of-the-reproducibility-kit"></a>

<a id="comparison-of-online-and-offline-installation"></a>

<a id="did-online-and-offline-installations-agree"></a>

#### Online and offline installation

The team installed the v2.1.0 Python package on Linux with Python 3.12.16, once from PyPI and once from a locally stored copy. With the same evidence, both installations yielded identical results for V1, V2 and V4.

A separate program checked nine requirements for each of 12 models across five periods. It reproduced all 540 outcomes and identified the nine days when the simulated service lacked permission to issue predictions.

[Test records](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/rehearsal.json) · [Evaluation kit instructions](reproduce.md)

<a id="historical-wind-replay"></a>

<a id="verification-of-the-wind-study"></a>

<a id="verification-of-model-selection-and-authorization"></a>

<a id="why-did-the-service-withhold-predictions"></a>

<a id="the-gap-between-authorization-decisions"></a>

#### Expiry of authorization between evaluations

In a simulation with historical wind power measurements, a fixed encoder converted the inputs to numerical features. A prediction head used these features to estimate power output. The verifier reconstructed five model selections from 60 reports. The selected head met all nine requirements in each period. However, the [authorization history](wind.md) shows that permission expired before the next set of measured outcomes became available. The service withheld 36 predictions during that interval.

![Five decisions in a historical wind power simulation. The service selected prediction head 6 twice and head 0 three times. Permission lapsed for nine days.](decisions.svg)

| Measurement | Recorded result |
|---|---|
| Records with known outcomes | 258,392 across five evaluation sets |
| Checks on the selected model | 9 of 9 in every period |
| Service outcomes | 1,525 predictions issued and matched to measured values, 370 withheld before the first authorization and 36 withheld after expiry |
| Event log | 3,461 entries |
| Test with an altered report | The verifier detected a changed report count and rejected the copy because the evidence differed. |
| Additional privacy expenditure for verification | 0 |
| Permission to deploy after verification | None |

[Recorded decisions](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Machine-readable reference results](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/reference.json)

<a id="arithmetic-and-synthetic-checks"></a>

<a id="what-happened-when-the-model-or-the-review-limit-changed"></a>

#### Prediction error, privacy and the workload limit

| Question | Project observation | Calculation or example |
|---|---|---|
| Does a larger tree reduce the lowest achievable risk in this example? | Each endpoint of the decision tree is a leaf. With at most 1, 2, 3 and 4 leaves, the minimum expected squared errors were 1/4, 1/4, 57/250 and 4/25, respectively. | [Standalone calculation](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/check_math.py) |
| How much can one input change the probability of a message? | For two or three possible outputs the probabilities for each input summed to 1. For a fixed output, the ratio of its probabilities under two input indices was at most 369/50. | [Randomized response assumptions](certificates.md) |
| Does a stricter workload limit change model selection? | In a synthetic bearing test, the model met all nine requirements with a 45% limit on expected reviews. A run with a 10% limit suspended prediction. A separate run with 50 records per set stopped before training. | [Notebook 02](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) |
| Can predictions resume after suspension? | Four synthetic power datasets of 9,000 records each led to certification, renewal, suspension and recertification in sequence. Clients could obtain predictions only while authorized. | [Notebook 03](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) |

Individual outcomes in the synthetic examples can vary because of randomization. The wind study used simulated timing and costs. Claims about future performance, financial savings, device integrity or operational safety require separate evidence. The [scope of the guarantees](limitations.md) identifies the assumptions relevant to each claim.

<a id="extend-the-benchmark"></a>

<a id="how-could-another-application-contribute-evidence"></a>

## Evidence from a new application

[Experiment V8](validation.md#v8-register-a-new-application) tests the software in a different application. Before accessing protected records, the team registers the fixed encoder, reference model, thresholds, information protected by differential privacy and timing of known outcomes. The plan states who handles cases when the model withholds a prediction. The report covers all attempts, including inconclusive results. Site records and sensitive diagnostic information remain private.
