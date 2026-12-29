---
title: Independent evaluation of CertHead
description: Reproduce the published results, review the mathematical and privacy guarantees, or evaluate CertHead v2.1.0 on another classification or regression task.
hide: [toc]
---

# Which CertHead claim would you test?

**[Independent evaluation of the integrated research candidate](integrated-evaluation.md)** examines eight artificial cases. A reviewer records predictions before using the candidate and checks the mathematical scope of the privacy and risk statements. The [earlier RC2 protocol](research-evaluation.md) remains available.

**Open call · CertHead 2.1.0** · [Demo on Hugging Face](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Evaluation kit](evaluation.md) · [Report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/)

Can a model meet a specified bound on prediction risk while protecting training records, evaluation records and each input at inference? Different tests address different parts of this question. Reproduction checks whether the software reconstructs a recorded decision. A mathematical review derives the result from the stated assumptions. A privacy review identifies the information released and the records or inputs covered by each guarantee.

For the two independent calculations in experiment V3, begin with the [V3 worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md). The protocol and dashboard contain reference results. Save both results before reading either source.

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

The mathematical review (V3) has two parts. Find the minimum expected squared error for a small decision tree. Then compare the probabilities of each possible message across input indices. Save both results before consulting the protocol, source code or dashboard. A separate review (V5) examines how the software accounts for privacy loss.

[Open the worksheet without answers](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

</div>
<div markdown="1">

**03 &nbsp; / &nbsp; Application teams**

### Test a different encoder

Register a binary classification or bounded regression task. Before accessing protected records, specify the encoder, the preprocessing steps and the feature and thresholds that define the model’s input intervals.

[Plan an application](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md)

</div>
<div markdown="1">

**04 &nbsp; / &nbsp; Industrial partners**

### Observe a live process

A shadow evaluation runs alongside normal operations. Operators retain control, and trial predictions cannot influence their decisions or the equipment. Records remain at the site.

[Review the shadow procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/SHADOW_TRIAL.md)

</div>
</div>

## Define success before you start

| Evaluation | What to specify in advance |
|---|---|
| Reproduction | Identify the software version, evidence identifier, operating system, Python version and number of planned attempts. |
| Privacy review | Define the unit protected by differential privacy and the information released. State whether the same record can appear in more than one dataset or serve more than one purpose. |
| Application at a site | Identify the groups to evaluate. Specify how many cases the team can review in a given period and what operators will do when the model withholds a prediction. Complete the plan before accessing protected records. |

The [results guide](evidence.md) identifies the model selection decisions that CertHead v2.1.0 can reproduce. It describes the project’s experiments with a separate prototype for subgroup performance and review capacity. A review of the prototype should identify the specific calculation or assumption under examination.

<a id="reproduce-five-decisions"></a>

## Reproduce model selection decisions

The verifier checks which model CertHead selected and when the service had permission to issue predictions. In a [simulation using historical wind turbine measurements](wind.md), the selected model met all nine requirements in each of five periods. One authorization expired before labels arrived for the next evaluation. The service withheld 36 predictions during this interval.

The [evaluation kit](reproduce.md) saves the test results in a local JSON file. It includes a separate program that reconstructs decisions using the published interval endpoints. The kit also supports offline installation.

For a shorter test that prints the results to the console, a single script is sufficient.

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

If the command stops, use the [manual procedure](validation.md). Record the last step reached, the obstacle and any assistance. A missing dependency can prevent a test from running. A result that contradicts the expected outcome calls for investigation. Keep logs and sensitive details private.

The [verification notebook](community.md#verify-model-selection-decisions) explains the procedure. The study simulated delays and costs. Verifying the published results uses no additional privacy budget. Performance at another site remains unknown.

<a id="share-what-happened"></a>

## Report the evaluation results

**Keep the full report locally and choose one submission route.**

- [Send a summary without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/). A maintainer receives the submission. Publication of a summary is optional and requires separate consent.
- [Open a validation report](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) if the summary is approved for sharing. **The issue and your GitHub username become public immediately.**

For a reproduction, select V2 as the primary experiment. Report the outcomes for V1, V2 and V4 separately in the same submission. Describe the procedure and observations, including failed, blocked and inconclusive attempts.

For an application trial, state whether the software followed the registered procedure. Report separately whether any candidate model met all nine requirements.

Listing a report on the dashboard requires separate consent. For an application trial (V8), a separate choice covers publication of the registration numbers assigned to the application and the encoder. It also covers whether the trial observed a real industrial process. Exclude individual records, sensitive identifiers, logs, privacy accounting files and confidential designs. Use [private reporting](https://github.com/MohitKumarRostock/CertHead/security/policy) for suspected privacy violations, incorrect certificates or unauthorized predictions.

A second person checks the evidence for each listed report. A verified report can document a failed experiment. The [dashboard](dashboard.md#phase-2-progress) tracks four goals.

- Five independent reproduction reports.
- Two independent reviews of the mathematics or privacy accounting.
- Two external applications using distinct fixed encoders.
- One industrial shadow evaluation alongside actual operations.

An industrial shadow evaluation can also count toward the target for external applications.

[Ask a public question](https://github.com/MohitKumarRostock/CertHead/discussions/categories/q-a) · [Get installation help](https://github.com/MohitKumarRostock/CertHead/issues/new?template=integration.yml) · [Cite the research and software](citation.md)
