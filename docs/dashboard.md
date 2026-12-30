---
title: Evidence from benchmarks and external evaluations
hide: [toc]
---

# Benchmark and validation dashboard

**CertHead 2.1.0** · [Choose an evaluation](participate.md) · [Reproduce model selection decisions](reproduce.md) · [Independent results](#phase-4-independent-reproduction) · [Validation protocol](validation.md) · [Submit a public summary](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) · [Download the report template](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/validation/REPORT_TEMPLATE.md)

The dashboard distinguishes external reports, tests by the project team and participation in the demonstration. Verification means a reviewer checked the evidence for the stated outcome. A verified report can document a failed experiment.

<a id="phase-3-outreach"></a>

## Participation in the demonstration

[Explore the demo](https://mohitkumarrostock.github.io/CertHead/demo/) · [Download the kit](evaluation.md) · [Report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/)

The 90-day participation period runs from 24 December 2026 through 23 March 2027 UTC. The [demonstration counter](https://certhead-evaluation.coyswordfish5.chatgpt.site/reach) records voluntary check-ins toward a target of 500. It stores daily totals. A browser setting discourages repeat entries. The totals cannot establish the number of distinct visitors.

Independent evaluation counts exclude visits, downloads and submissions without consent for public listing.

## Community reports

The register covers the v2.1.0 evaluation protocol. A reviewer checks each submission before public listing. For a contributor without a GitHub account, a maintainer can publish a redacted summary with the contributor’s consent.

The [protocol](validation.md) identifies eight experiments. **V1** checks installation, **V2** reconstructs model selection decisions and **V4** tests the response to an altered report count. **V3** requires independent calculations of minimum risk and message probabilities. **V5** examines privacy accounting. **V6** tests whether insufficient evidence prevents prediction. **V7** covers expiry, suspension and recertification. **V8** evaluates an application under a registered plan.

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

One submission counts as one report. For each experiment, a verified independent report contributes at most one outcome, regardless of the number of repetitions. The totals exclude experiments that the evaluator did not attempt.

<a id="phase-2-counting-rules"></a>

### How reports count toward the evaluation targets

One report can contribute to several targets, so the totals can overlap.

- **Independent reproduction.** A report counts when it records a Pass or Fail for each of V1, V2 and V4. The experiment table also lists inconclusive and blocked attempts.
- **Independent method review.** A verified independent report counts once if V3, V5 or both have a Pass or Fail outcome.
- **External applications.** Both independent teams and collaborators can contribute. Each trial requires a verified Pass on the registered V8 integration test. To count distinct applications and encoders, the reviewer selects the largest subset of trials in which no application or fixed encoder occurs twice.
- **Industrial shadow evaluations.** The count includes distinct applications evaluated alongside actual operations. Human operators retain control, and the predictions cannot influence operating decisions. Simulations and reconstructions of past operations are ineligible. A shadow evaluation can also count toward the external application target.

For an application to count toward a V8 target, the contributor must allow publication of the registration numbers assigned to the application and the encoder. The contributor must also allow the report to state whether the trial observed a real industrial process. A V8 Pass means the system followed the registered procedure, including any requirement to withhold predictions. The report states separately whether a model met all nine requirements.

<details markdown="1">
<summary>How independence and review are assessed</summary>

- **Submitted** reports await review. **Disputed** reports contain unresolved discrepancies. Both categories are excluded from verified totals. Active totals exclude **Withdrawn** reports.
- **Verified** means a second person checked the scope, the contributor’s relationship to the project, the procedure and the evidence. The reviewer records a public decision. The independent count excludes project contributors, collaborators and people whose relationship to the project remains uncertain.
- Reproducing a result with CertHead tests the supplied implementation. V3 requires an independent derivation. V8 checks whether the system follows the evaluation plan, even if the model must withhold every prediction.

[Public register](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/reports.json) · [Review procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/README.md)

</details>

## Project benchmarks

The following results describe software tests and controlled examples. They do not enter the external evaluation totals.

### Joint assessment in v2.2.0

The [qualification records](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) cover 14 combinations of operating system, processor architecture and Python version. Each combination passed 48 tests and a check of restoration to v2.1.0. Repeated runs across environments assess compatibility. They provide no additional observations of an operating service.

A [fresh installation from PyPI](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) reproduced the three [synthetic decisions](joint.md). The tighter bound on simultaneous absence supported the rule. The looser bound left the decision unresolved. Including the supplier in the observation violated the privacy requirement.

### Prediction with a fixed encoder in v2.1.0

The project team conducted the following checks on 24 December 2026. The [public materials](https://github.com/MohitKumarRostock/CertHead/tree/main/validation) include commands, reference data and links to the notebooks.

<a id="internal-assurance-study"></a>

#### Subgroup performance and review capacity

The [evaluation summary](evidence.md) describes a separate prototype assessed by the project team with AI assistance. It passed 50 tests. Applying its additional requirements for subgroup performance and review capacity would have prevented predictions in all five historical evaluation periods. The [synthetic examples](assurance.md#reproduce-the-illustration-with-python) give reproducible calculations.

<a id="reproduction-kit-rehearsal"></a>

<a id="internal-test-of-the-reproducibility-kit"></a>

#### Comparison of online and offline installation

On Linux with Python 3.12.16, the project team installed the v2.1.0 wheel from PyPI in one run and from a saved copy in another. With identical evidence, both runs gave the same results for V1, V2 and V4.

A separate program checked nine requirements for each of 12 models across five periods. It reproduced all 540 outcomes and identified the nine days during which the simulated service lacked authorization.

[Test records](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/rehearsal.json) · [Run the kit](reproduce.md)

<a id="historical-wind-replay"></a>

<a id="verification-of-the-wind-study"></a>

#### Verification of model selection and authorization

The verifier reconstructed five model selection decisions from 60 candidate reports using the published evidence from a wind power simulation. The simulation used historical measurements. In each period, the selected prediction head met all nine requirements. A prediction head is the task-specific model fitted to features from a fixed encoder.

The [authorization history](wind.md) shows that one authorization expired before the next set of labels arrived. The service withheld 36 predictions during this interval.

![Five model selection decisions in a historical wind power simulation. The service selected prediction head 6 twice and head 0 three times. Authorization lapsed for nine days.](decisions.svg)

| Measurement | Recorded result |
|---|---|
| Labeled evaluation records | 258,392 across five evaluation sets |
| Checks on each selected model | 9 of 9 in every period |
| Service outcomes | 1,525 predictions issued and matched to labels, 370 predictions withheld before the first authorization and 36 withheld after expiry |
| Audit trail | 3,461 entries in the event log |
| Negative control | The verifier detected an altered report count and rejected the copy because the evidence differed. |
| Additional privacy expenditure for verification | 0 |
| Permission to deploy after verification | None |

[Inspect the recorded decisions](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Machine-readable reference results](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/reference.json)

#### Arithmetic and synthetic checks

| Question | Project observation | Reproduce |
|---|---|---|
| How does the maximum number of leaves affect minimum risk in the example tree? | With at most 1, 2, 3 and 4 leaves, the minimum expected squared errors were 1/4, 1/4, 57/250 and 4/25, respectively. | [Standalone calculation](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/check_math.py) |
| How much can changing the input affect the probability of an output? | For two or three possible outputs, the probabilities for each input summed to 1. For any fixed output, the ratio of its probabilities under two input indices was at most 369/50. | [Randomized response assumptions](certificates.md) |
| How does the workload limit affect model selection? | In one synthetic bearing test, the model met all nine requirements with a 45% limit on expected reviews. A run with a 10% limit suspended prediction. A separate run with 50 records per dataset stopped before training. | [Notebook 02](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) |
| Can the service resume after suspension? | Four synthetic power datasets of 9,000 records each led to certification, renewal, suspension and recertification in sequence. Clients could issue predictions only while their authorization remained valid. | [Notebook 03](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) |

Randomization can change individual synthetic outcomes. The wind study relied on simulated timing and costs. These checks cannot establish future performance, financial savings, device integrity or operational safety. The [scope of the guarantees](limitations.md) specifies the evidence each claim requires.

## Extend the benchmark

[Experiment V8](validation.md#v8-register-a-new-application) evaluates the software in another application. Before accessing protected records, register the fixed encoder, reference model, thresholds, unit protected by differential privacy and timing of labels. Specify what a human reviewer will do when the model withholds a prediction. Report all attempted evaluations, including inconclusive results. Keep site records and sensitive diagnostic information private.
