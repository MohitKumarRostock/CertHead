---
title: Assessment of private prediction in CertHead 2.1.0
description: The study covers five model choices, the mathematical limits on error and disclosure, and the detection of altered evidence.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.1.0 &nbsp; / &nbsp; External evaluation</div>

<a id="how-would-you-test-a-trustworthy-ai-claim"></a>

<a id="evaluation-of-privacy-and-prediction-risk"></a>

<a id="how-can-i-check-a-prediction-study"></a>

<a id="evaluating-prediction-decisions-and-privacy"></a>

# Assessment of private prediction

CertHead 2.1.0 evaluates prediction models against requirements for privacy, error, cost and review workload. The evaluation kit lets another team reconstruct five model choices and check the limits on disclosure independently. The exercise requires no GitHub account.

<div class="ch-links" markdown="1">

[Prediction demonstration · 2.1.0](https://mohitkumarrostock.github.io/CertHead/demo/) [Prediction kit · 2.1.0](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip)

</div>
</div>

The models in the prediction study use a fixed set of input features. The [2.2.0 intervention kit](evaluate.md) and [intervention register](intervention-results.md) concern the separate decision to obtain missing evidence from a second site.

[Submit an evaluation without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or [open a public GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml).

<a id="choose-a-starting-point"></a>

<a id="three-ways-to-examine-the-evidence"></a>

## Methods of assessment

<div class="ch-lessons" markdown="1">
<div markdown="1">

**Browser**

<a id="explore-the-nine-checks"></a>

<a id="three-interactive-experiments"></a>

<a id="explore-risk-workload-and-delayed-labels"></a>

<a id="how-do-errors-and-delays-affect-a-decision"></a>

### Error, workload and delays

The **Nine certificates** view explains the quantity measured by each check and the requirement a model must meet.

The **Experiments** view illustrates how averaging scores before calculating error can conceal variation between predictions. A second calculation estimates the review capacity required to keep the chance of excess demand at or below 5%. A third example examines how delays in receiving measured outcomes can interrupt predictions.

[Explore the framework and examples](https://mohitkumarrostock.github.io/CertHead/demo/)

</div>
<div markdown="1">

**Python 3.10+**

<a id="reproduce-the-result"></a>

<a id="reproduce-model-selection-decisions"></a>

<a id="can-the-software-detect-a-changed-result"></a>

<a id="detection-of-a-changed-result"></a>

### Detection of altered evidence

The evaluation kit installs CertHead in a temporary Python environment and reconstructs the recorded decisions. It changes the number of candidate reports from 60 to 61 in a copy of the evidence and checks whether the verifier detects the discrepancy.

[Verify the decisions](reproduce.md)

</div>
<div markdown="1">

**Independent review**

<a id="test-the-method"></a>

<a id="review-risk-and-privacy-guarantees"></a>

<a id="can-i-check-the-mathematics"></a>

### Calculation of error and privacy limits

In experiment V3, reviewers derive the minimum mean squared error for a small decision tree. They also compare the probabilities of the same message under different inputs. Reviewers record both answers before consulting the study results or code. Experiment V5 examines the accounting of privacy loss.

[Read the worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

</div>
</div>

**Illustration with historical measurements.** A [wind power simulation](wind.md) combines turbine measurements with assumptions about request times, delays in receiving measured power and costs. The browser displays the published decisions. A software reproduction requires installation, reconstruction of all five decisions and evidence that the verifier rejects an altered copy for the specified reason.

<a id="which-results-does-this-kit-cover"></a>

## Scope of the evidence

The kit tests agreement with the model choices recorded in the wind study. Separate [synthetic examples](assurance.md) estimate the fraction of positive cases referred for review in each group and the probability that demand exceeds capacity. The [prototype checks](evidence.md) for these examples fall outside the kit.

<a id="run-the-kit"></a>

<a id="how-do-i-run-the-kit"></a>

<a id="running-the-evaluation-locally"></a>

## Local installation and verification

[Step-by-step instructions, offline installation and reporting](reproduce.md)

1. The [evaluation ZIP](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip) has a published [SHA-256 checksum](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip.sha256), a value calculated from the file contents. The evaluator compares the downloaded archive with that value before extraction. On Linux, `sha256sum -c CertHead-2.1.0-Evaluation-Kit.zip.sha256` runs this check in the download directory.
2. The file `START_HERE.md` describes the study. A local copy of `SHORT_REPORT.md` records the kit identifier, operating system, Python version, checks and planned attempts. Before execution, the evaluator reviews the script and compares the expected checksum of the Python installation file, called a wheel, with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md).
3. The command below runs in the extracted folder with Python 3.10 or later, `venv`, `ensurepip` and access to PyPI. The script downloads `certhead-ai==2.1.0`, verifies the wheel, runs the tests and removes the temporary environment. It sends no report.

```sh
python -I reproduce.py
```

The local file `attempt-01.json` records the results, including a separate calculation from the published bounds and event log. The report distinguishes the outcomes of three experiments.

- **V1** checks the package installation.
- **V2** reconstructs the five model selection decisions.
- **V4** tests whether the verifier detects the altered report count.

The [protocol](validation.md) defines the criteria for each experiment and describes a manual procedure. The report includes unexpected outcomes. For incomplete attempts, it identifies the obstacle and the last completed step.

For an application to a different task, the team completes `APPLICATION_PLAN.md` privately before accessing protected records. An industrial trial also requires `SHADOW_TRIAL.md`. In a *shadow evaluation*, the model produces predictions alongside the existing process without influencing operators’ decisions or equipment.

<a id="report-a-finding"></a>

<a id="who-will-see-my-results"></a>

## Confidentiality and public reporting

The [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) accepts summaries for all eight experiments. A maintainer receives the summary, while the evaluator retains the receipt and full report locally. Publication of a redacted summary on GitHub and the [dashboard](dashboard.md) requires separate consent. For a trial of a new application (V8), an additional consent option covers the application and encoder registration numbers and whether the trial observed an industrial process. Public counts exclude reports without permission for publication.

The [GitHub issue form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) displays the issue and username publicly as soon as the evaluator submits the form. Each study uses one reporting channel. Both channels require review before verification.

Both forms exclude individual records, sensitive identifiers, logs and credentials. Suspected disclosures, incorrect certificates and unauthorized predictions require [private reporting](https://github.com/MohitKumarRostock/CertHead/security/policy).

[Participation and evaluation targets](dashboard.md#phase-3-outreach) · [Cite the paper and software](citation.md)
