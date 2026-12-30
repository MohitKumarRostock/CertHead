---
title: Evaluation of privacy and prediction risk
description: The v2.1.0 evaluation kit reconstructs five decisions. Separate exercises examine the mathematics, privacy accounting and response to altered evidence.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.1.0 &nbsp; / &nbsp; External evaluation</div>

<a id="how-would-you-test-a-trustworthy-ai-claim"></a>

# Evaluation of privacy and prediction risk

Reproducing a decision tests the software against a published record. Deriving a risk bound tests the mathematics. Reviewing the information that leaves a device tests the assumptions behind the privacy claim. Each evaluation can proceed without a GitHub account.

<div class="ch-links" markdown="1">

[Try the demo](https://mohitkumarrostock.github.io/CertHead/demo/) [Download the kit](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip)

</div>
</div>

The evaluation kit covers fixed-encoder prediction in v2.1.0. The [joint assessment in v2.2.0](joint.md) has its own inputs, privacy condition and verification procedure.

[Submit an evaluation without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or [open a public GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml).

## Choose a starting point

<div class="ch-lessons" markdown="1">
<div markdown="1">

**Browser**

<a id="explore-the-nine-checks"></a>

<a id="three-interactive-experiments"></a>

### Explore risk, workload and delayed labels

The **Nine certificates** view identifies the quantity, decision rule and assumptions for each requirement.

The **Experiments** view compares expected squared error with the squared error of the mean score. It also examines the number of review slots needed to limit the probability of excess demand to 5% and the effect of delayed labels on authorization.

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

The mathematical review (V3) asks reviewers to minimize expected squared error for a small decision tree and compare message probabilities across input indices. Reviewers record both results before consulting the protocol, source code or dashboard. A separate review (V5) examines privacy accounting.

[Read the worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

</div>
</div>

**Illustration with historical measurements.** A [wind power simulation](wind.md) uses historical measurements with specified request times, label delays and costs. The demonstration displays the decisions. Reproduction requires an installation, reconstruction of the five decisions and verification of a deliberately altered copy.

## Which results does this kit cover?

The kit checks the model selection decisions and the integrity of the published wind evidence. The [synthetic examples](assurance.md) calculate overall recall, subgroup recall and the probability of exceeding review capacity separately. The [prototype safeguards](evidence.md) lie outside the scope of the kit.

## Run the kit

[Step-by-step instructions, offline installation and reporting](reproduce.md)

1. Download the [evaluation ZIP](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip) and its [SHA-256 checksum](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip.sha256). Verify the checksum before extracting the archive. On Linux, run `sha256sum -c CertHead-2.1.0-Evaluation-Kit.zip.sha256` in the download directory.
2. Read `START_HERE.md` and save the kit identifier. Record the operating system, Python version, checks and planned attempts in `SHORT_REPORT.md`. Inspect the script and compare its expected hash for the Python package file (the wheel) with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md).
3. Run the following command in the extracted folder. It requires Python 3.10 or later, `venv`, `ensurepip` and access to PyPI. The script downloads `certhead-ai==2.1.0`, verifies the wheel, runs the tests and removes the temporary environment. It submits no report.

```sh
python -I reproduce.py
```

The local file `attempt-01.json` includes a separate calculation based on the published interval endpoints and event log. One report should record the three outcomes individually.

- **V1** checks the package installation.
- **V2** reconstructs the five model selection decisions.
- **V4** tests whether the verifier detects the altered report count.

The [protocol](validation.md) defines the pass criteria and gives a manual procedure. Include unexpected results. If an obstacle prevents completion, describe the obstacle and record the last step reached.

For a trial on another task, complete `APPLICATION_PLAN.md` privately before accessing protected records. For an industrial trial, also complete `SHADOW_TRIAL.md`. During a *shadow evaluation*, the model runs alongside normal operations. Its predictions cannot influence operators’ decisions or equipment.

## Report a finding

The [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) accepts summaries for all eight experiments. A maintainer receives the submission. Keep the receipt and full report locally. A redacted summary may appear on GitHub and the [dashboard](dashboard.md) only with separate consent. For an application trial (V8), a further consent option covers the application and encoder registration numbers and whether the trial observed a real industrial process. Public counts exclude reports without permission for publication.

The [GitHub issue form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) makes the issue and username public immediately. Select one submission route. Verification requires review for either route.

Exclude individual records, sensitive identifiers, logs and credentials from both forms. If you suspect a data disclosure, an incorrect certificate or an unauthorized prediction, use [private reporting](https://github.com/MohitKumarRostock/CertHead/security/policy).

[Participation and evaluation targets](dashboard.md#phase-3-outreach) · [Cite the paper and software](citation.md)
