---
title: Independent evaluation of CertHead
description: Independent evaluations can test privacy claims, verify model decisions or study how a proposed application behaves under actual operating conditions.
hide: [toc]
---

<a id="which-certhead-claim-would-you-test"></a>

# Independent evaluation of CertHead

A reproducibility test asks whether software reconstructs a recorded decision. A mathematical review derives a result from its assumptions. A privacy review examines the protected inputs and everything a recipient can observe. A prospective study tests a fixed procedure on new cases.

| Question | Evaluation |
|---|---|
| Does a fixed intervention meet the stated risk, privacy and cost requirements? | The [v2.2.0 joint assessment](joint.md) compares three synthetic cases. An independent review requires a separate derivation of the risk and disclosure limits. |
| Does a prediction head meet its requirements, and when may it issue a prediction? | The [v2.1.0 protocol](validation.md) covers installation, recorded decisions, mathematical review, privacy accounting and application trials. |
| How do earlier research models compare? | The [research candidate RC3 protocol](integrated-evaluation.md) covers eight artificial cases. The [RC2 protocol](research-evaluation.md) specifies its own evidence and test conditions. |

**Fixed-encoder evaluation in v2.1.0** · [Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Evaluation kit](evaluation.md) · [Report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/)

The following procedures and experiment codes refer to v2.1.0. Each report should identify the exact version evaluated.

For an independent mathematical review, use the [V3 worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) before consulting the reference results in the protocol or dashboard.

<div class="ch-lessons ch-tracks" markdown="1">
<div markdown="1">

**01 &nbsp; / &nbsp; Python users**

<a id="reproduce-a-model-decision"></a>

### Verify model selection

The kit reconstructs five model selection decisions from a simulation with historical wind turbine measurements. It then changes the number of candidate reports from 60 to 61 in a copy of the evidence and checks whether the verifier detects the discrepancy.

[Run the check](reproduce.md)

</div>
<div markdown="1">

**02 &nbsp; / &nbsp; Independent reviewers**

<a id="check-the-method"></a>

### Review risk and privacy guarantees

Experiment V3 asks reviewers to minimize the expected squared error for a small decision tree and compare message probabilities across input indices. Reviewers record both results before reading the reference solution or source code. Experiment V5 examines the accounting of privacy loss.

[Open the worksheet without answers](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

</div>
<div markdown="1">

**03 &nbsp; / &nbsp; Application teams**

### Test a different encoder

A trial of binary classification or bounded regression requires a dated plan specifying the encoder, preprocessing, selected feature and interval boundaries before access to protected records.

[Plan an application](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md)

</div>
<div markdown="1">

**04 &nbsp; / &nbsp; Industrial partners**

### Observe a live process

A shadow evaluation runs alongside normal operations. Operators retain control and the predictions cannot influence decisions or equipment. Records remain at the site.

[Review the shadow procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/SHADOW_TRIAL.md)

</div>
</div>

## Define success before you start

| Evaluation | What to specify in advance |
|---|---|
| Reproduction | Identify the software version, evidence identifier, operating system, Python version and number of planned attempts. |
| Privacy review | Define the unit protected by differential privacy and the information released. State whether the same record can appear in more than one dataset or serve more than one purpose. |
| Application at a site | Identify the groups to evaluate. Specify how many cases the team can review in a given period and what operators will do when the model withholds a prediction. Complete the plan before accessing protected records. |

The [evaluation summary](evidence.md) distinguishes the model selection decisions that v2.1.0 can reproduce from separate experiments with a prototype for subgroup performance and review capacity. A review of the prototype should identify the calculation or assumption under examination.

<a id="reproduce-five-decisions"></a>

## Reproduce model selection decisions

**Illustration with historical measurements.** In a [wind power simulation](wind.md), the selected model met all nine requirements in each of five periods. One authorization expired before the next set of labels arrived. The service withheld 36 predictions during that interval. The verifier reconstructs the model choices and the periods of authorization.

The [evaluation kit](reproduce.md) saves the test results in a local JSON file. It includes a separate program that reconstructs decisions using the published interval endpoints. The kit also supports offline installation.

The standalone script prints the results directly to the console.

1. In a local copy of the [report template](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/REPORT_TEMPLATE.md), specify the expected results and number of attempts for [installation (V1), decision verification (V2) and detection of altered evidence (V4)](validation.md#v1-install-from-a-clean-environment). Disclose prior involvement and any assistance received.
2. [Inspect the standalone script](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/benchmark.py) and save it as `benchmark.py` in an empty folder. Compare the hash it specifies for the Python package file (the wheel) with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). Record the exact source commit or the script hash printed by the program.
3. Run the following command from that folder with Python 3.10 or later and `venv`. The script needs internet access to install the package from PyPI. It removes the temporary environment and sends no report.

```sh
python -I benchmark.py --reproduce
```

| Check | What to inspect |
|---|---|
| V1 · Installation | The wheel hash, dependencies and software version agree with the v2.1.0 release. |
| V2 · Model selection | The original file passes verification. The five decisions match the [recorded sequence](validation.md#model-selection-verification). Verification grants no permission to make predictions. |
| V4 · Altered evidence | Increasing the report count by one causes the verifier to report an evidence mismatch. An unrelated error leaves this test unresolved. |

If the command stops, consult the [manual procedure](validation.md). Record the last completed step, the obstacle and any assistance. A missing dependency can block an experiment. A result that contradicts the expected outcome requires investigation. Logs and sensitive details must remain private.

The [verification notebook](community.md#verify-model-selection-decisions) explains the procedure. The study simulated delays and costs. Verifying the published results uses no additional privacy budget. Performance at another site remains unknown.

<a id="share-what-happened"></a>

## Report the evaluation results

The full report remains at the evaluation site. A summary can follow either submission route.

- [Send a summary without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/). A maintainer receives the submission. Publication of a summary is optional and requires separate consent.
- [Open a validation report](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) if the summary is approved for sharing. **The issue and your GitHub username become public immediately.**

For a reproduction, select V2 as the primary experiment. Report the outcomes for V1, V2 and V4 separately in the same submission. Describe the procedure and observations, including failed, blocked and inconclusive attempts.

For an application trial, state whether the software followed the registered procedure. Report separately whether any candidate model met all nine requirements.

A dashboard listing requires separate consent. For an application trial (V8), an additional choice covers publication of the application and encoder registration numbers and whether the trial observed a real industrial process.

Reports must exclude individual records, sensitive identifiers, logs, privacy ledgers and confidential designs. The [private reporting channel](https://github.com/MohitKumarRostock/CertHead/security/policy) covers suspected privacy violations, incorrect certificates and unauthorized predictions.

A second person checks the evidence for each verified report. Verification may confirm that an experiment failed. The [dashboard](dashboard.md#phase-2-progress) distinguishes the following targets from completed evaluations.

- Five independent reproduction reports.
- Two independent reviews of the mathematics or privacy accounting.
- Two external applications using distinct fixed encoders.
- One industrial shadow evaluation alongside actual operations.

An industrial shadow evaluation can also count toward the target for external applications.

[Ask a public question](https://github.com/MohitKumarRostock/CertHead/discussions/categories/q-a) · [Get installation help](https://github.com/MohitKumarRostock/CertHead/issues/new?template=integration.yml) · [Cite the research and software](citation.md)
