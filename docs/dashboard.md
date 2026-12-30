---
title: Project tests and independent evaluations
description: The public register separates reports from outside evaluators, software tests by the project and participation in the demonstration.
hide: [toc]
---

<a id="benchmark-and-validation-dashboard"></a>

<a id="who-has-tested-certhead-and-what-did-they-find"></a>

# Project tests and independent evaluations

A reader deciding whether to test CertHead at a new site needs to know who examined the claim and what evidence they used. The register separates reports from outside evaluators, tests by the project team and participation in the demonstration. **A verified report can describe a failed experiment.** Verification means that a reviewer checked the evidence for the stated outcome.

**CertHead 2.1.0 evaluation register** · [Evaluation options](participate.md) · [Reproduce the model choices](reproduce.md) · [Independent results](#phase-4-independent-reproduction) · [Study protocol](validation.md) · [Public report form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) · [Report template](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/validation/REPORT_TEMPLATE.md)

The [v2.2.0 evaluation](evaluate.md) examines a separate decision. Can a service benefit from asking a second source for help while limiting what that source learns? The [project tests](#project-benchmarks) below include this assessment.

<a id="phase-3-outreach"></a>

<a id="participation-in-the-demonstration"></a>

<a id="what-does-participation-in-the-demonstration-mean"></a>

## Participation in the public demonstration

[Interactive demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) · [Evaluation kit](evaluation.md) · [Report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/)

The 90-day period runs from 24 December 2026 through 23 March 2027 UTC. The [demonstration counter](https://certhead-evaluation.coyswordfish5.chatgpt.site/reach) records voluntary check-ins toward a target of 500. It stores daily totals. A browser setting discourages repeat entries. The totals cannot establish how many different people took part.

Independent evaluation counts exclude visits, downloads and submissions without consent for public listing.

<a id="community-reports"></a>

<a id="which-findings-have-outside-evaluators-reported"></a>

## Reports from outside evaluators

The register covers the eight experiments in the [v2.1.0 protocol](validation.md). A reviewer checks each submission before public listing. For a contributor without a GitHub account, a maintainer can publish a summary with identifying details removed and the contributor’s consent.

| Experiments | What they test |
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

One submission counts as one report. Within each experiment, a verified independent report contributes at most one outcome, however many times the evaluator repeated the test. Experiments that the evaluator did not attempt are excluded.

<a id="phase-2-counting-rules"></a>

<a id="how-reports-count-toward-the-evaluation-targets"></a>

<a id="when-does-a-report-count-toward-a-target"></a>

### How the evaluation totals are calculated

A report may document both an installation test and a mathematical derivation. It can therefore count toward several targets. Adding the totals across targets would count some reports more than once.

- **Independent reproduction.** A verified independent report counts if V1, V2 and V4 each have a Pass or Fail result. The table by experiment also shows blocked and inconclusive attempts.
- **Independent method review.** A verified independent report counts once if V3, V5 or both have a Pass or Fail result.
- **External applications.** Independent teams and collaborators can both contribute. Each trial needs a verified Pass in V8. An encoder converts inputs to features. The reviewer counts the largest set of trials in which no application and no fixed encoder appears twice.
- **Industrial trials alongside normal operations.** A shadow evaluation observes a real industrial process. People retain control and trial predictions cannot affect decisions. Each distinct application counts once. Simulations and reconstructions of past operations do not qualify. A qualifying trial can also count toward the external application target.

To count toward either V8 target, the contributor must allow publication of the application and encoder registration numbers. The report must also be allowed to state whether the trial observed an actual industrial process.

A V8 Pass means the system followed the registered plan, even if that required withholding every prediction. The report separately states whether any model met all nine prediction requirements.

<details markdown="1">
<summary>Who reviews a report and who counts as independent?</summary>

- **Submitted** reports await review. **Disputed** reports contain unresolved discrepancies. Neither enters verified totals. Active totals exclude **withdrawn** reports.
- A **verified** report has been checked by a second person. The reviewer examines the scope, the contributor’s relationship to the project, the procedure and the evidence, then records a public decision.
- The independent count excludes project contributors, collaborators and people whose connection to the project remains uncertain. Running CertHead can reproduce a software result. V3 requires the reviewer’s own derivation.

[Public register](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/reports.json) · [Review procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/README.md)

</details>

<a id="project-benchmarks"></a>

<a id="what-did-the-project-team-test"></a>

## Project tests and controlled examples

The following results describe controlled examples and software tests. They are excluded from external evaluation totals. The final table gives answers to the V3 exercises. Anyone planning an independent derivation can start with the [worksheet without solutions](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md).

<a id="joint-assessment-in-v220"></a>

<a id="when-does-asking-for-help-meet-the-requirements-in-v220"></a>

### Privacy and risk when a service requests help in v2.2.0

A [fresh installation from PyPI](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) reproduced three [synthetic decisions](joint.md). The rule allowed a service to contact a second source. When the evidence placed a tight limit on how often both sources lacked the answer, the rule met all requirements. A looser limit left the decision unresolved. Identifying the source that supplied the answer violated the privacy limit even with the tighter evidence.

The [software tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) covered 14 combinations of operating system, processor architecture and Python version. Each passed 48 tests and a check of restoration to v2.1.0. A [separate test of the evaluation kit](https://github.com/MohitKumarRostock/CertHead/actions/runs/52714939453) reproduced the examples on Intel and Apple silicon Macs, Windows and Linux. Running the same examples on several platforms tests compatibility. It adds no observations of a live service.

<a id="prediction-with-a-fixed-encoder-in-v210"></a>

<a id="how-did-the-prediction-model-perform-in-v210"></a>

### Prediction and review in v2.1.0

The project team conducted the following checks on 24 December 2026. The [public materials](https://github.com/MohitKumarRostock/CertHead/tree/main/validation) include commands, reference data and notebooks.

<a id="internal-assurance-study"></a>

<a id="subgroup-performance-and-review-capacity"></a>

<a id="would-every-group-receive-adequate-review"></a>

#### Differences between groups and pressure on reviewers

A separate prototype tested the effect of requiring adequate performance in each group and a low chance of excess demand for review. The team tested it with AI assistance. It passed 50 tests. The [evaluation summary](evidence.md) shows that the service would have withheld predictions in all five historical periods under these extra requirements. The [synthetic examples](assurance.md#reproduce-the-illustration-with-python) show how to repeat the calculations.

<a id="reproduction-kit-rehearsal"></a>

<a id="internal-test-of-the-reproducibility-kit"></a>

<a id="comparison-of-online-and-offline-installation"></a>

<a id="did-online-and-offline-installations-agree"></a>

#### Online and offline installation

On Linux with Python 3.12.16, the team installed the v2.1.0 Python package from PyPI and then from a saved copy in a separate run. With the same evidence, both gave identical results for V1, V2 and V4.

A separate program checked nine requirements for each of 12 models across five periods. It reproduced all 540 outcomes and identified the nine days when the simulated service lacked permission to issue predictions.

[Test records](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/rehearsal.json) · [Evaluation kit instructions](reproduce.md)

<a id="historical-wind-replay"></a>

<a id="verification-of-the-wind-study"></a>

<a id="verification-of-model-selection-and-authorization"></a>

<a id="why-did-the-service-withhold-predictions"></a>

#### The gap between authorization decisions

The verifier reconstructed five model choices from 60 reports in a simulation using historical wind power measurements. A prediction head is a model that learns a task from the features supplied by a fixed encoder. The chosen head met all nine requirements in each period. The [authorization history](wind.md) explains why the service still withheld 36 predictions. Permission expired before the next set of measured outcomes arrived.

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

Randomization can change individual synthetic outcomes. The wind study used simulated timing and costs. These checks cannot establish future performance, financial savings, device integrity or operational safety. The [scope of the guarantees](limitations.md) describes what evidence each claim requires.

<a id="extend-the-benchmark"></a>

<a id="how-could-another-application-contribute-evidence"></a>

## Evidence from a new application

[Experiment V8](validation.md#v8-register-a-new-application) tests the software in a different application. Before accessing protected records, the team registers the fixed encoder, reference model, thresholds, information protected by differential privacy and timing of known outcomes. The plan states who handles cases when the model withholds a prediction. The report covers all attempts, including inconclusive results. Site records and sensitive diagnostic information remain private.
