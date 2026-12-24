---
title: Join the external evaluation
description: Help test CertHead 2.1.0. Reproduce five wind study decisions, check the mathematics, review privacy accounting or run a shadow evaluation.
hide: [toc]
---

# Join the external evaluation

**Open call · CertHead 2.1.0** · [Demo on Hugging Face](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Evaluation kit](evaluation.md) · [Report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/)

Why did a service withhold 36 predictions when its selected model had passed all nine checks? Help us test whether another team can reconstruct the answer. Or choose a question about the mathematics, privacy or a new application. Anyone can start the public checks without contacting the project.

<div class="ch-lessons ch-tracks" markdown="1">
<div markdown="1">

**01 &nbsp; / &nbsp; Python users**

### Reproduce the wind study

Verify the release, reconstruct five decisions and see whether changing a single count invalidates the evidence. You need Python and the published example only.

[Run the check](reproduce.md)

</div>
<div markdown="1">

**02 &nbsp; / &nbsp; Independent reviewers**

### Check the method

Derive the minimum risk on a small tree or review the privacy accounting. For the calculation, save your own answer before opening the protocol or dashboard.

[Open the worksheet without answers](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

</div>
<div markdown="1">

**03 &nbsp; / &nbsp; Application teams**

### Test a different encoder

Register a new binary or bounded regression task. Choose the encoder, preprocessing and one score before opening protected records.

[Plan an application](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md)

</div>
<div markdown="1">

**04 &nbsp; / &nbsp; Industrial partners**

### Observe a live process

Run a separate trial alongside real operations. Keep operators in control, with no path from trial predictions to equipment or decisions. Keep records at the site.

[Review the shadow procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/SHADOW_TRIAL.md)

</div>
</div>

## Reproduce five decisions

**Recommended route** · [Use the evaluation kit](reproduce.md) for a local JSON record, a separate reader and the option to work offline. For a console-only check with a single script, use the following steps.

1. Record your planned checks, expected results and repetitions in a local copy of the [report template](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/REPORT_TEMPLATE.md). Use [V1, V2 and V4](validation.md#v1-install-from-a-clean-environment) together. Record any prior involvement or help received.
2. [Inspect the standalone script](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/benchmark.py) and save it as `benchmark.py` in an empty folder. Compare the wheel hash in the script with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). Keep the script revision or its printed digest.
3. From that folder, run the following with Python 3.10 or newer and `venv` support. Internet access is needed for the temporary PyPI installation. The script removes the temporary environment and submits nothing.

```sh
python -I benchmark.py --reproduce
```

| Check | What to inspect |
|---|---|
| V1 · Installation | The wheel hash, dependencies and reported version agree with the v2.1.0 release. |
| V2 · Replay | The original export verifies, the five decisions agree with the [recorded sequence](validation.md#v2-reproduce-the-wind-decisions), and replay grants no authority to serve. |
| V4 · Altered evidence | Increasing the report count by one causes an evidence mismatch. An unrelated error cannot establish this result. |

If the command stops, use the [manual procedure](validation.md). Record the last stage reached, the obstacle and any assistance. A missing dependency can block a check. A contradictory result deserves investigation. Never publish logs or sensitive details.

For a guided walkthrough, try the [wind notebook](community.md). The historical study used simulated delays and costs. Replay checks the published decisions without spending a new privacy budget. It gives no assurance about future performance at another site.

## Share what happened

**Keep a full report locally.** You can [send a summary without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/). The maintainer receives your report and publication requires separate consent. A public summary is optional. If approved for sharing, [open a validation report](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml). For a reproduction, select V2 as primary and include a separate outcome for V1, V2 and V4 in the same issue. Describe your steps and observations in your own words. Include failed, blocked and inconclusive attempts. For a new application, separate correct operation from whether any head qualified.

**The issue and your GitHub username are public.** Opt in separately to the dashboard. An additional choice covers the two register numbers and site status for a new application. Never share records, identifiers, logs, ledgers or confidential designs. Use [private reporting](https://github.com/MohitKumarRostock/CertHead/security/policy) for suspected privacy, certification or authorization faults.

A second person reviews each listed submission. The [dashboard](dashboard.md#phase-2-progress) tracks five independent reproduction reports, two independent method reviews, two external applications using distinct fixed encoders and one real industrial shadow evaluation. A verified finding can be a failure. A trial may contribute to both application targets.

[Ask a public question](https://github.com/MohitKumarRostock/CertHead/discussions/categories/q-a) · [Get installation help](https://github.com/MohitKumarRostock/CertHead/issues/new?template=integration.yml) · [Cite the research and software](citation.md)
