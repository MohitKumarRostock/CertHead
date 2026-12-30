---
title: How to check a prediction study
description: Repeat five model choices, check a mathematical result or see whether a verifier detects a change to the evidence.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.1.0 &nbsp; / &nbsp; External evaluation</div>

<a id="how-would-you-test-a-trustworthy-ai-claim"></a>

<a id="evaluation-of-privacy-and-prediction-risk"></a>

# How can I check a prediction study?

Did the same evidence lead to the same model choice? Did the calculation account for what a message reveals? The kit lets you explore both questions without a GitHub account.

<div class="ch-links" markdown="1">

[Try the demo](https://mohitkumarrostock.github.io/CertHead/demo/) [Download the kit](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip)

</div>
</div>

The v2.1.0 study uses a model that makes predictions from a fixed set of features. If you want to assess a rule for calling a second source, the [v2.2.0 guide](joint.md) and [evaluation kit](evaluate.md) cover that decision.

[Submit an evaluation without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or [open a public GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml).

## Choose a starting point

<div class="ch-lessons" markdown="1">
<div markdown="1">

**Browser**

<a id="explore-the-nine-checks"></a>

<a id="three-interactive-experiments"></a>

<a id="explore-risk-workload-and-delayed-labels"></a>

### How do errors and delays affect a decision?

The **Nine certificates** view shows what each check measures and what a model needs to pass it.

The **Experiments** view shows why averaging scores before measuring error can hide variation. It also asks how many review slots keep the chance of excess demand at or below 5% and why a delay in learning the correct answers can interrupt predictions.

[Explore the framework and examples](https://mohitkumarrostock.github.io/CertHead/demo/)

</div>
<div markdown="1">

**Python 3.10+**

<a id="reproduce-the-result"></a>

<a id="reproduce-model-selection-decisions"></a>

### Can the software detect a changed result?

The evaluation kit installs CertHead in a temporary Python environment and reconstructs the recorded decisions. It changes the number of candidate reports from 60 to 61 in a copy of the evidence and checks whether the verifier detects the discrepancy.

[Verify the decisions](reproduce.md)

</div>
<div markdown="1">

**Independent review**

<a id="test-the-method"></a>

<a id="review-risk-and-privacy-guarantees"></a>

### Can I check the mathematics?

In the mathematical exercise (V3), reviewers find the lowest mean squared error for a small decision tree. They also compare how likely a message is for different inputs. Reviewers record both answers before viewing the study results or code. A separate exercise (V5) checks how privacy loss is counted.

[Read the worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

</div>
</div>

**Illustration with historical measurements.** A [wind power simulation](wind.md) uses historical measurements with specified request times, label delays and costs. The demonstration displays the decisions. Reproduction requires an installation, reconstruction of the five decisions and verification of a deliberately altered copy.

## Which results does this kit cover?

The kit checks the model choices and whether the published wind study records agree. The [synthetic examples](assurance.md) cover different questions. How many positive cases receive a review in each group? How often does the team run out of slots? These [prototype checks](evidence.md) are separate from the kit.

<a id="run-the-kit"></a>

## How do I run the kit?

[Step-by-step instructions, offline installation and reporting](reproduce.md)

1. Download the [evaluation ZIP](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip) and its [SHA-256 checksum](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip.sha256). Verify the checksum before extracting the archive. On Linux, run `sha256sum -c CertHead-2.1.0-Evaluation-Kit.zip.sha256` in the download directory.
2. Read `START_HERE.md` and save the kit identifier. Record the operating system, Python version, checks and planned attempts in `SHORT_REPORT.md`. Inspect the script and compare its expected hash for the Python package file (the wheel) with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md).
3. Run the following command in the extracted folder. It requires Python 3.10 or later, `venv`, `ensurepip` and access to PyPI. The script downloads `certhead-ai==2.1.0`, verifies the wheel, runs the tests and removes the temporary environment. It submits no report.

```sh
python -I reproduce.py
```

The program writes a local file named `attempt-01.json`. It includes a separate calculation from the published lower and upper bounds and the event log. One report records three results.

- **V1** checks the package installation.
- **V2** reconstructs the five model selection decisions.
- **V4** tests whether the verifier detects the altered report count.

The [protocol](validation.md) defines the pass criteria and gives a manual procedure. Include unexpected results. If an obstacle prevents completion, describe the obstacle and record the last step reached.

For a trial on another task, complete `APPLICATION_PLAN.md` privately before accessing protected records. For an industrial trial, also complete `SHADOW_TRIAL.md`. During a *shadow evaluation*, the model runs alongside normal operations. Its predictions cannot influence operators’ decisions or equipment.

<a id="report-a-finding"></a>

## Who will see my results?

The [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) accepts summaries for all eight experiments. A maintainer receives the submission. Keep the receipt and full report locally. A redacted summary may appear on GitHub and the [dashboard](dashboard.md) only with separate consent. For an application trial (V8), a further consent option covers the application and encoder registration numbers and whether the trial observed a real industrial process. Public counts exclude reports without permission for publication.

The [GitHub issue form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) makes the issue and username public immediately. Select one submission route. Verification requires review for either route.

Exclude individual records, sensitive identifiers, logs and credentials from both forms. If you suspect a data disclosure, an incorrect certificate or an unauthorized prediction, use [private reporting](https://github.com/MohitKumarRostock/CertHead/security/policy).

[Participation and evaluation targets](dashboard.md#phase-3-outreach) · [Cite the paper and software](citation.md)
