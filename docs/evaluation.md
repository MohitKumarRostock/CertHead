---
title: Evaluate CertHead and report a result
description: Examine prediction risk and differential privacy, reproduce model selection decisions, or test whether CertHead v2.1.0 detects a change in the published results.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.1.0 &nbsp; / &nbsp; External evaluation</div>

# How would you test a trustworthy AI claim?

An evaluator can derive a risk bound independently, examine the information that leaves the device or verify when the service must withhold a prediction. Each test can be completed without a GitHub account.

<div class="ch-links" markdown="1">

[Try the demo](https://mohitkumarrostock.github.io/CertHead/demo/) [Download the kit](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip)

</div>
</div>

**Already have findings?** [Send a report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or [open a public GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml).

## Choose a starting point

<div class="ch-lessons" markdown="1">
<div markdown="1">

**Browser**

<a id="explore-the-nine-checks"></a>

<a id="three-interactive-experiments"></a>

### Explore risk, workload and delayed labels

The demonstration opens with **Nine certificates**. Each certificate identifies the quantity under assessment, the decision rule and its assumptions.

The **Experiments** view illustrates three questions. How does expected squared error differ from the squared error of the mean score? How many review slots keep the probability of excess demand at or below 5%? What happens when authorization expires before the labels arrive?

[Explore the framework and examples](https://mohitkumarrostock.github.io/CertHead/demo/)

</div>
<div markdown="1">

**Python 3.10+**

<a id="reproduce-the-result"></a>

### Reproduce model selection decisions

The evaluation kit installs CertHead in a temporary Python environment and reconstructs the recorded decisions. It changes the number of candidate reports from 60 to 61 in a copy of the evidence and checks whether the verifier detects the discrepancy.

[Verify the decisions](reproduce.md)

</div>
<div markdown="1">

**Independent review**

<a id="test-the-method"></a>

### Review risk and privacy guarantees

The mathematical review (V3) has two parts. Find the minimum expected squared error for a small decision tree. Then compare the probabilities of each possible message across input indices. Save both results before consulting the protocol, source code or dashboard. A separate review (V5) examines how the software accounts for privacy loss.

[Read the worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

</div>
</div>

The demo shows how CertHead selected a model and checked its authorization in a [simulation with historical wind turbine measurements](wind.md). The simulation specified request times, delays in receiving measured power values and costs. Reproducing the results requires a separate installation, reconstruction of the five decisions and a test of the verifier on an altered copy of the evidence.

## Which results does this kit cover?

The kit checks the recorded decisions and the integrity of the evidence distributed with v2.1.0. These checks cover the wind power simulation. The [synthetic examples](assurance.md) provide a separate Python calculation of overall recall, subgroup recall and the probability of exceeding review capacity. The kit does not test the experimental safeguards described in the [summary of the internal evaluation](evidence.md).

## Run the kit

[Step-by-step instructions, offline installation and reporting](reproduce.md)

1. Download the [evaluation ZIP](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip) and its [SHA-256 checksum](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip.sha256). Verify the checksum before extracting the archive. On Linux, run `sha256sum -c CertHead-2.1.0-Evaluation-Kit.zip.sha256` in the download directory.
2. Read `START_HERE.md` and save the kit identifier. Record the operating system, Python version, checks and planned attempts in `SHORT_REPORT.md`. Inspect the script and compare its expected hash for the Python package file (the wheel) with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md).
3. Run the following command in the extracted folder. It requires Python 3.10 or later, `venv`, `ensurepip` and access to PyPI. The script downloads `certhead-ai==2.1.0`, verifies the wheel, runs the tests and removes the temporary environment. It submits no report.

```sh
python -I reproduce.py
```

Keep `attempt-01.json` on your computer. The file includes the result of a separate calculation that uses the published interval endpoints and event log. Record the outcomes of three tests in one report.

- **V1** checks the package installation.
- **V2** reconstructs the five model selection decisions.
- **V4** tests whether the verifier detects the altered report count.

The [protocol](validation.md) defines the pass criteria and gives a manual procedure. Include unexpected results. If an obstacle prevents completion, describe the obstacle and record the last step reached.

For a trial on another task, complete `APPLICATION_PLAN.md` privately before accessing protected records. For an industrial trial, also complete `SHADOW_TRIAL.md`. During a *shadow evaluation*, the model runs alongside normal operations. Its predictions cannot influence operators’ decisions or equipment.

## Report a finding

The [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) accepts summaries for all eight experiments. A maintainer receives each submission. Keep the receipt and full report locally. Publication of a redacted summary on GitHub and the [dashboard](dashboard.md) requires separate consent. For an application trial (V8), an additional consent option covers the registration numbers assigned to the application and the encoder. It also covers whether the trial observed a real industrial process. The public counts exclude summaries without permission for publication.

The [GitHub alternative](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) publishes your issue and username immediately. Choose one submission route. Both require a review before the result can count as verified.

Exclude individual records, sensitive identifiers, logs and credentials from both forms. If you suspect a data disclosure, an incorrect certificate or an unauthorized prediction, use [private reporting](https://github.com/MohitKumarRostock/CertHead/security/policy).

[View the participation goals](dashboard.md#phase-3-outreach) · [Cite the paper and software](citation.md)
