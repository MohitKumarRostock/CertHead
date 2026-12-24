---
title: Risk and Privacy Certificates for Trustworthy AI
description: A model-agnostic framework for private task adaptation and verifiable prediction guarantees. Use a fixed encoder to protect training records and new inputs.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">Python 3.10+ &nbsp; / &nbsp; Version 2.1.0</div>

# <span class="ch-name">CertHead —</span> Risk and Privacy Certificates for Trustworthy AI

A model-agnostic framework for private task adaptation and verifiable prediction guarantees.

<div class="ch-links" markdown="1">

[Try the five-minute tutorial](tutorial.md) [Explore the wind study](https://mohitkumarrostock.github.io/CertHead/explorer.html)

</div>
</div>

[Hugging Face demo](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Evaluation kit](evaluation.md) · [Three executable notebooks](community.md) · [Benchmark dashboard](dashboard.md) · [External validation protocol](validation.md) · [GitHub Discussions](https://github.com/MohitKumarRostock/CertHead/discussions)

## Keep your encoder. Adapt privately. Verify the guarantees.

CertHead trains a small prediction rule, called a *head*, for binary classification or bounded regression. It bounds the head’s prediction risk, protects training and assessment records with differential privacy and protects each new input with local differential privacy by sending one randomized symbol per authorized request. A reviewer can verify the decision without the original records.

**Model-agnostic** refers to the choice of encoder architecture. Fix the encoder and preprocessing independently of protected data. The nine-check workflow uses one preselected feature divided into two to four intervals. [Choose an encoder](own-data.md#choose-an-encoder) or [trace the method to the paper](foundations.md).

**Independent evaluation** · [Reproduce five decisions and test a changed copy](reproduce.md). The kit works with a fresh PyPI download or a previously saved wheel.

## Install and verify

Use Python 3.10 or newer in a fresh virtual environment. Install [`certhead-ai`](https://pypi.org/project/certhead-ai/2.1.0/) and use `import certhead`. The PyPI project named `certhead` is unrelated.

```sh
python -m pip install certhead-ai==2.1.0
python -m certhead verify
```

Look for `"verified": true` and `"deployable": false`. The verifier reconstructs five historical decisions without new privacy expenditure. Live authorization is a separate check.

## Why did a passing model stop predicting?

In the [La Haute Borne wind study](wind.md), labels arrived after the current authorization expired. The service withheld 36 requests in nine days. When the next cohort became available, a different head qualified. The study used historical ENGIE measurements and simulated timing and costs.

![The five wind study decisions. Head 6 was certified and renewed. After the delay, head 0 replaced it and was renewed twice. Each passed all nine checks.](decisions.svg)

## Inspect one decision

In the third assessment, **head 0 passed all nine checks on the same 51,865 records**. Compare the evidence in each group with its requirements.

<div class="ch-evidence" markdown="1">
<details open markdown="1">
<summary><span>01–02</span> Prediction risk <b>2 of 2 passed</b></summary>

| Check | Evidence for head 0 | Required |
|---|---|---|
| Normalized squared risk | 0.048616–0.051105 | ≤ 0.10 |
| Excess risk | 0.001870–0.002417 | ≤ 0.01 |

The first interval bounds expected squared error on this cohort. The second bounds the gap to the best rule in the registered comparison family.

</details>
<details markdown="1">
<summary><span>03–04</span> Data and input privacy <b>2 of 2 passed</b></summary>

| Check | Protected unit | Privacy bound |
|---|---|---|
| Central differential privacy | One record in disjoint roles | ε ≤ 1, δ = 0 |
| Local differential privacy | One message for a fresh input | ε ≤ 2, δ = 0 |

These bounds follow from the mechanisms under the [privacy assumptions](privacy.md). Protecting a single record does not establish privacy for the full history of a turbine or person.

</details>
<details markdown="1">
<summary><span>05–09</span> Operational performance <b>5 of 5 passed</b></summary>

| Check | Evidence for head 0 | Required |
|---|---|---|
| Recall | 82.17–83.73% | ≥ 70% |
| False positive rate | 12.92–13.10% | ≤ 20% |
| Risk reduction | 28.88–33.18% | ≥ 5% by paired margin |
| Expected savings per 1,000 | 433.95–445.81 cost units | > 0 |
| Expected reviews per 1,000 | 225.60–228.43 | ≤ 450 |

The public benchmark supplies the comparison for risk reduction and savings. The simulated costs illustrate an operating policy. Actual queues can exceed expected workload.

</details>
</div>

The [seven performance bounds](certificates.md) hold jointly with at least 96% coverage over private release noise on the scheduled cohorts. This coverage applies to the fixed cohorts. Future accuracy remains unknown. The two privacy guarantees have separate assumptions. CertHead supports human-supervised shadow evaluation. [Read the limits](limitations.md) before planning a pilot.

## Where to go next

| I want to… | Start here |
|---|---|
| Build a task-specific model | [Five-minute tutorial](tutorial.md) · [Regression and classification](quickstart.md) · [Python API](api.md) |
| Understand the guarantees | [Scientific foundations](foundations.md) · [Nine certificates](certificates.md) · [The original paper](https://arxiv.org/abs/2612.36569v1) |
| Evaluate an industrial workflow | [Monitoring and recovery](operations.md) · [Verification](verification.md) · [Architecture](architecture.md) |

[Source code](https://github.com/MohitKumarRostock/CertHead) · [Download v2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · [Software DOI](https://doi.org/10.5281/zenodo.25585259) · [Citation and reuse](citation.md)
