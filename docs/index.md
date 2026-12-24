---
title: Risk and Privacy Certificates for Trustworthy AI
description: Fit a task-specific head on a fixed encoder. Check prediction risk, training and assessment privacy, inference privacy and operational limits using CertHead v2.1.0.
hide: [toc]
---

<div class="ch-hero ch-home" markdown="1">

<div class="ch-label">CertHead v2.1.0 &nbsp; / &nbsp; Python 3.10+</div>

# <span class="ch-name">CertHead —</span> Risk and Privacy Certificates for Trustworthy AI

Develop task-specific AI models with mathematically certified prediction risk, privacy-preserving training and inference, and continuous operational monitoring.

<div class="ch-links" markdown="1">

[Explore the framework](https://mohitkumarrostock.github.io/CertHead/demo/) [Build a classifier](tutorial.md)

</div>
</div>

CertHead fits a task-specific prediction rule on a fixed encoder. Monitoring checks permission on each request. The performance bounds cover completed cohorts and update only when scheduled labels arrive.

<div class="ch-paths" markdown="1">

[Scientific foundations](foundations.md)
[Nine certificates](certificates.md)
[Trustworthy AI assurance](assurance.md)
[Validation and reproducibility](evidence.md)
[Independent evaluation](participate.md)

</div>

## What makes a prediction eligible for use?

A model can predict accurately and still overwhelm a review team. A model that met its requirements yesterday may have lost permission to predict today. CertHead separates the evidence behind a model from the authority to use it.

CertHead fits a small prediction rule, called a *head*, for binary classification or bounded regression. In the scheduled workflow, a single head must satisfy all nine requirements on the same labeled cohort. A rejected or inconclusive check blocks qualification.

<div class="ch-evidence" markdown="1">
<details open markdown="1">
<summary><span>01–02</span> Prediction risk <b>2 checks</b></summary>

**1. Prediction risk** bounds the expected squared error on a normalized target. **2. Excess risk** bounds the gap to the best rule in the specified comparison family. Both account for randomization at prediction time.

The scheduled workflow requires upper bounds of 0.10 and 0.01 respectively. These are bounds on average loss over the assessed records. An individual prediction can still be wrong.

</details>
<details markdown="1">
<summary><span>03–04</span> Training and inference privacy <b>2 guarantees</b></summary>

**3. Central differential privacy** protects one fixed-position replacement in disjoint screening, training or assessment rosters (ε ≤ 1, δ = 0). **4. Local differential privacy** protects a fresh input through a single authorized randomized symbol (ε ≤ 2, δ = 0).

The device keeps the input and its features local. The receiver computes both the score and the flag from that same symbol. Repeated records or additional draws require separate accounting.

</details>
<details markdown="1">
<summary><span>05–09</span> Operational performance <b>5 checks</b></summary>

| Check | Requirement |
|---|---|
| 5. Recall | At least 70% |
| 6. False positive rate | At most 20% |
| 7. Risk reduction | At least 5% by paired comparison with the public benchmark |
| 8. Expected savings | Strictly positive against that benchmark |
| 9. Expected review workload | At most the registered capacity |

Capacity limits the average fraction of cases flagged for review. A particular queue can be larger.

</details>
</div>

The seven performance bounds have **at least 96% simultaneous coverage** over the release noise for the scheduled fixed cohorts. The two privacy guarantees follow from separate mechanism assumptions. Future accuracy, subgroup fairness and autonomous safety remain outside these claims.

[Read the nine requirements](certificates.md) · [Check the privacy assumptions](privacy.md) · [Understand the limits](limitations.md)

## Would 28 review slots be enough?

<div class="ch-compare" markdown="1">
<div markdown="1">

**27.16**

Expected reviews per 100 inputs

</div>
<div markdown="1">

**33.17%**

Chance of exceeding 28 slots

</div>
</div>

Both numbers describe the same synthetic window with 20 high-route inputs, 80 low-route inputs and independent randomized outputs. Certificate 9 bounds the expected workload. A team that must staff a shift needs a separate calculation for the chance of overflow.

**Experimental assurance.** The Phase 6.2 study examined five additional safeguards outside v2.1.0. Its retrospective screen would have withheld all five historical cohorts, even though each selected head met the original nine requirements. Those recorded decisions stand.

[Work through the example](assurance.md) · [Inspect passes, failures and unresolved results](evidence.md)

## From research to software

Mohit Kumar and Somayeh Kargaran developed the mathematical framework in [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). The [paper-to-code map](foundations.md) explains how risk and privacy are assessed under different sampling designs. CertHead adds fixed-cohort operational checks, time-limited authorization and reassessment.

**Model-agnostic** describes the choice of encoder architecture. Fix its weights, preprocessing and selected score independently of protected records. The scheduled workflow divides that score into two to four intervals and supports up to five planned assessments.

![The sender checks the current grant and releases one symbol. The verifier separately reviews the assessment evidence and recorded decision.](flow.svg)

[Choose a pretrained encoder](own-data.md#choose-an-encoder) · [Understand the architecture](architecture.md) · [Monitor and recertify](operations.md)

## Try a task

<div class="ch-lessons ch-tracks" markdown="1">
<div markdown="1">

**Binary classification**

### When should a case go to review?

Train a privacy-preserving classifier on synthetic bearing temperatures. Reduce the available review capacity and see how the decision changes.

[Run the five-minute tutorial](tutorial.md)

</div>
<div markdown="1">

**Bounded regression**

### When should a model be renewed?

Estimate a bounded quantity and follow the model through successive assessments. Inspect what happens when approval expires.

[Start with a synthetic task](quickstart.md) · [Open the notebooks](community.md)

</div>
</div>

Use Python 3.10 or newer in a fresh virtual environment. Install [certhead-ai](https://pypi.org/project/certhead-ai/2.1.0/) and import `certhead`. The package called `certhead` on PyPI is unrelated.

```sh
python -m pip install certhead-ai==2.1.0
python -m certhead verify
```

## What can another team verify?

The verification command replays five decisions in the [historical wind study](wind.md). It should return `"verified": true` and `"deployable": false`. In the simulation, authorization expired before new labels arrived. The service withheld 36 requests during that gap. Replaying the evidence spends no additional privacy budget and grants no permission to serve.

[Reproduce the release](reproduce.md) · [Explore the case study](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Check the method independently](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) · [Plan a new application](participate.md)

[Evaluation kit](evaluation.md) · [Reported results](dashboard.md) · [Python API](api.md) · [Hugging Face](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Source code](https://github.com/MohitKumarRostock/CertHead) · [Software DOI](https://doi.org/10.5281/zenodo.25585259) · [Cite CertHead](citation.md)
