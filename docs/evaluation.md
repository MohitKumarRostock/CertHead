---
title: Evaluating prediction decisions in CertHead 2.1.0
description: Repeat five model choices, check a mathematical result or see whether a verifier detects a change to the evidence.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.1.0 &nbsp; / &nbsp; External evaluation</div>

<a id="how-would-you-test-a-trustworthy-ai-claim"></a>

<a id="evaluation-of-privacy-and-prediction-risk"></a>

<a id="how-can-i-check-a-prediction-study"></a>

# Evaluating prediction decisions and privacy

Can another team reproduce a model choice from the same evidence? How much could one prediction reveal about an input? The kit offers a software test and an independent mathematical exercise. Neither requires a GitHub account.

<div class="ch-links" markdown="1">

[Try the demo](https://mohitkumarrostock.github.io/CertHead/demo/) [Download the kit](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip)

</div>
</div>

In the v2.1.0 study, each model uses a fixed set of input features. The [v2.2.0 guide](joint.md) and [evaluation kit](evaluate.md) address a different decision, whether to ask a second source for help.

[Submit an evaluation without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or [open a public GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml).

<a id="choose-a-starting-point"></a>

## Three ways to examine the evidence

<div class="ch-lessons" markdown="1">
<div markdown="1">

**Browser**

<a id="explore-the-nine-checks"></a>

<a id="three-interactive-experiments"></a>

<a id="explore-risk-workload-and-delayed-labels"></a>

<a id="how-do-errors-and-delays-affect-a-decision"></a>

### Error, workload and delays

The **Nine certificates** view shows what each check measures and what a model needs to pass it.

The **Experiments** view shows how averaging scores before measuring error can hide variation. It also examines the number of review slots needed to keep the chance of excess demand at or below 5%. A final example shows how a delay in learning the true outcomes can interrupt predictions.

[Explore the framework and examples](https://mohitkumarrostock.github.io/CertHead/demo/)

</div>
<div markdown="1">

**Python 3.10+**

<a id="reproduce-the-result"></a>

<a id="reproduce-model-selection-decisions"></a>

<a id="can-the-software-detect-a-changed-result"></a>

### Detection of a changed result

The evaluation kit installs CertHead in a temporary Python environment and reconstructs the recorded decisions. It changes the number of candidate reports from 60 to 61 in a copy of the evidence and checks whether the verifier detects the discrepancy.

[Verify the decisions](reproduce.md)

</div>
<div markdown="1">

**Independent review**

<a id="test-the-method"></a>

<a id="review-risk-and-privacy-guarantees"></a>

<a id="can-i-check-the-mathematics"></a>

### Calculation of error and privacy limits

In the mathematical exercise (V3), reviewers find the lowest mean squared error for a small decision tree. They also compare how likely a message is for different inputs. Reviewers record both answers before viewing the study results or code. A separate exercise (V5) checks how privacy loss is counted.

[Read the worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

</div>
</div>

**Illustration with historical measurements.** A [wind power simulation](wind.md) combines historical measurements with assumed request times, delays in receiving measured power and costs. The browser displays the decisions. Reproducing them requires installation, reconstruction of the five decisions and a check that the verifier rejects an altered copy for the correct reason.

<a id="which-results-does-this-kit-cover"></a>

## Scope of the evidence

The kit checks whether the model choices agree with the wind study records. The [synthetic examples](assurance.md) ask what fraction of positive cases in each group receive a review and how often the review team runs out of places. These [prototype checks](evidence.md) are separate from the kit.

<a id="run-the-kit"></a>

<a id="how-do-i-run-the-kit"></a>

## Running the evaluation locally

[Step-by-step instructions, offline installation and reporting](reproduce.md)

1. Download the [evaluation ZIP](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip) and its [SHA-256 checksum](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip.sha256). Verify the checksum before extracting the archive. On Linux, run `sha256sum -c CertHead-2.1.0-Evaluation-Kit.zip.sha256` in the download directory.
2. Read `START_HERE.md` and save the kit identifier. Record the operating system, Python version, checks and planned attempts in `SHORT_REPORT.md`. Inspect the script and compare its expected hash for the Python package file (the wheel) with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md).
3. Run the following command in the extracted folder. It requires Python 3.10 or later, `venv`, `ensurepip` and access to PyPI. The script downloads `certhead-ai==2.1.0`, verifies the wheel, runs the tests and removes the temporary environment. It submits no report.

```sh
python -I reproduce.py
```

The program saves the results in `attempt-01.json` on the local computer. This file includes a separate calculation using the published bounds and event log. A single report records three outcomes.

- **V1** checks the package installation.
- **V2** reconstructs the five model selection decisions.
- **V4** tests whether the verifier detects the altered report count.

The [protocol](validation.md) defines the pass criteria and gives a manual procedure. Include unexpected results. If an obstacle prevents completion, describe the obstacle and record the last step reached.

For a trial on another task, complete `APPLICATION_PLAN.md` privately before accessing protected records. For an industrial trial, also complete `SHADOW_TRIAL.md`. During a *shadow evaluation*, the model runs alongside normal operations. Its predictions cannot influence operators’ decisions or equipment.

<a id="report-a-finding"></a>

<a id="who-will-see-my-results"></a>

## Confidentiality and public reporting

The [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) accepts summaries for all eight experiments. A maintainer receives the submission. Keep the receipt and full report locally. A redacted summary may appear on GitHub and the [dashboard](dashboard.md) only with separate consent. For an application trial (V8), a further consent option covers the application and encoder registration numbers and whether the trial observed a real industrial process. Public counts exclude reports without permission for publication.

The [GitHub issue form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) makes the issue and username public immediately. Select one submission route. Verification requires review for either route.

Exclude individual records, sensitive identifiers, logs and credentials from both forms. If you suspect a data disclosure, an incorrect certificate or an unauthorized prediction, use [private reporting](https://github.com/MohitKumarRostock/CertHead/security/policy).

[Participation and evaluation targets](dashboard.md#phase-3-outreach) · [Cite the paper and software](citation.md)
