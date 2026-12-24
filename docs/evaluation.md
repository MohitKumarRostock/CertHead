---
title: Try CertHead and report a result
description: Explore the nine certificates, review prediction risk or privacy, and reproduce the evidence using CertHead v2.1.0.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.1.0 &nbsp; / &nbsp; External evaluation</div>

# How would you test a trustworthy AI claim?

Check a risk bound, trace the privacy of one input or see when a model must stop predicting. Choose a claim and the evidence it needs. No GitHub account required.

<div class="ch-links" markdown="1">

[Try the demo](https://mohitkumarrostock.github.io/CertHead/demo/) [Download the kit](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip)

</div>
</div>

**Already have findings?** [Send a report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or [open a public GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml).

## Choose a starting point

<div class="ch-lessons" markdown="1">
<div markdown="1">

**Browser**

### Explore the nine checks

Trace a prediction from the fixed encoder to a single message. Change a synthetic review limit, then compare a historical qualification decision with the permission to serve. Open **Assurance** to test the chance of exceeding a review limit using a hypothetical 100-input window. No data upload is needed.

[Explore the six demo views](https://mohitkumarrostock.github.io/CertHead/demo/)

</div>
<div markdown="1">

**Python 3.10+**

### Reproduce the result

Install the pinned wheel in a temporary environment. Compare the original wind record with a copy containing one altered count.

[Run the reproduction](reproduce.md)

</div>
<div markdown="1">

**Independent review**

### Test the method

Work out a minimum risk or review privacy accounting. For the calculation, record your answer before consulting the reference or dashboard.

[Read the worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

</div>
</div>

The [historical wind study](wind.md) supplies the replay example. The service clock, delays and costs were simulated. The browser displays published results and separate teaching examples. A formal reproduction requires installation, replay and evidence integrity checks.

## Which results does this kit cover?

The public kit checks the original v2.1.0 evidence. The [assurance study](assurance.md) includes a separate Python illustration of recall and overload. The experimental controls are outside the kit. [Compare the sources of evidence](evidence.md).

## Run the kit

[Step-by-step instructions, offline installation and reporting](reproduce.md)

1. Download the [evaluation ZIP](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip) and [SHA-256 checksum](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip.sha256). Compare the archive digest with the checksum before extraction. For example, on Linux use `sha256sum -c CertHead-2.1.0-Evaluation-Kit.zip.sha256` in the download directory.
2. Open `START_HERE.md` and keep the kit ID. Before testing, record the environment, checks and planned attempts in `SHORT_REPORT.md`. Inspect the script and compare its wheel hash with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md).
3. In the extracted folder, run the command below with Python 3.10 or newer, `venv` and access to PyPI. The script retrieves `certhead-ai==2.1.0`, verifies the wheel, runs the checks and removes the temporary environment. It sends no report.

```sh
python -I reproduce.py
```

Keep `attempt-01.json` locally. It includes a separate cross-check of the published interval endpoints and journal. Record V1 installation, V2 replay and V4 altered evidence separately in a single report. The [protocol](validation.md) lists exact criteria and manual steps. If blocked, describe the last step reached and what prevented completion. Include unexpected results.

For a new application, complete the private registration in `APPLICATION_PLAN.md` before opening protected records. For a real industrial shadow evaluation, use `SHADOW_TRIAL.md` as well. Keep trial predictions isolated from operator decisions.

## Report a finding

The [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) accepts short summaries for all eight experiments. A maintainer receives the submission. Save your receipt and full report locally. A separate opt-in allows a redacted public summary and review on GitHub and the [dashboard](dashboard.md). Trial metadata needs its own consent. Without public consent, the summary stays out of public counts.

The [GitHub alternative](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) publishes your issue and username immediately. Submit through one route only. Neither route automatically verifies a report.

Keep records, identifiers, logs and credentials out of both forms. For suspected disclosure, incorrect certification or unauthorized predictions, use [private reporting](https://github.com/MohitKumarRostock/CertHead/security/policy).

[View the participation goals](dashboard.md#phase-3-outreach) · [Cite the paper and software](citation.md)
