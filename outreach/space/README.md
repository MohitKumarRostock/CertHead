---
title: CertHead — Risk and Privacy Certificates for Trustworthy AI
emoji: 🛡️
colorFrom: green
colorTo: blue
sdk: static
app_file: index.html
pinned: false
short_description: Check risk, privacy and review workload in CertHead v2.1.0.
tags:
  - arxiv:2612.36569
  - trustworthy-ai
  - differential-privacy
  - industrial-ai
  - model-evaluation
---

# CertHead — Risk and Privacy Certificates for Trustworthy AI

**Develop task-specific AI models with mathematically certified prediction risk, privacy-preserving training and inference, and continuous operational monitoring.**

CertHead **v2.1.0** supports binary classification and bounded regression. An encoder converts an input into numerical features. CertHead keeps the encoder fixed and trains a task-specific model called a *prediction head*. At inference, the device sends one randomized message. The recipient uses this message to compute a score and decide whether to request human review.

The encoder, preprocessing steps and feature selection must be independent of the protected records. The scheduled evaluation protocol divides one feature into two to four intervals. A prediction head must meet all nine requirements. CertHead evaluates its seven performance measures on the same labeled records. The service checks authorization before issuing each prediction.

<a id="explore-the-six-examples"></a>

## What can I examine in the demonstration?

| View | Question |
|---|---|
| Framework | What can the nine certificates establish about a model? |
| Privacy & risk | How does randomized response affect expected squared error? |
| Review capacity | When is the evidence sufficient to renew authorization? |
| Review demand | For a specified batch of 100 inputs, what is the probability of exceeding the available review slots? |
| Wind study | Which models met all nine requirements in five evaluations of turbine data? |
| Expiry | Why did the service withhold 36 predictions after an earlier approval? |

The demonstration runs in a browser. All calculations use the examples in `index.html`. The page accepts no data uploads and cannot authorize predictions.

For fixed evaluation datasets, all seven performance bounds hold simultaneously with probability at least 96%. The probability refers to the noise added to the statistics for differential privacy. The two privacy guarantees follow from the mechanisms used for model development, evaluation and inference. The nine certificates do not establish future accuracy, subgroup fairness or regulatory compliance.

[Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html) · [Nine certificates](https://mohitkumarrostock.github.io/CertHead/certificates.html) · [Reproduce the evidence](https://mohitkumarrostock.github.io/CertHead/evaluation.html) · [Join the independent evaluation](https://mohitkumarrostock.github.io/CertHead/participate.html) · [Evaluation results](https://mohitkumarrostock.github.io/CertHead/dashboard.html)

<a id="what-can-nine-passes-leave-unresolved"></a>

## Is the average workload sufficient for planning?

Consider a synthetic batch of 100 inputs. For the 20 inputs in the upper feature interval, the probability of review is 369/419. For the 80 inputs in the lower interval, the probability is 50/419. Under independent randomization, the mean number of review requests is 27.16. With 28 slots, the probability that at least 29 requests arrive is 33.17%.

The **Review demand** view calculates this probability for different input counts and numbers of review slots. The **Review capacity** view shows how CertHead compares the upper bound on expected workload with the specified limit. Both views use synthetic examples.

[Subgroup performance and review capacity](https://mohitkumarrostock.github.io/CertHead/assurance.html) explains two of the five safeguards tested in a separate prototype. The [results guide](https://mohitkumarrostock.github.io/CertHead/evidence.html) distinguishes the project’s AI-assisted tests from independent evidence.

## Evidence and scope

The browser displays selected results from `certhead-ai` version 2.1.0. In a separate Python 3.10 or later environment, install the package with `python -m pip install certhead-ai==2.1.0`. Run `python -I -m certhead verify`. The evidence identifier should match `3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29`. The [verification procedure](https://mohitkumarrostock.github.io/CertHead/validation.html) specifies the expected results and how to report discrepancies.

Central differential privacy covers the replacement of one record at a fixed position (ε ≤ 1, δ = 0). Screening, training and evaluation must use disjoint datasets. Local differential privacy covers one authorized randomized message per input under a fixed model (ε ≤ 2, δ = 0). Reusing a record or transmitting additional randomized messages requires a separate privacy calculation.

The [wind study](https://mohitkumarrostock.github.io/CertHead/wind.html) used historical measurements from four ENGIE turbines at La Haute Borne, available through OpenOA. The study simulated the timing of prediction requests, delays in receiving power measurements and costs. The display includes recorded evaluation results and selected simulated requests. It contains no raw sensor readings or measured power values.

## Attribution

- **Research** by Mohit Kumar and Somayeh Kargaran (2026). [Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework](https://arxiv.org/abs/2612.36569). [Version 1](https://arxiv.org/abs/2612.36569v1).
- **Software** by Mohit Kumar (2026). [CertHead 2.1.0](https://doi.org/10.5281/zenodo.25585259). The software implements scheduled evaluations and includes the wind simulation.
- Copyright 2026 Mohit Kumar. Original code [Apache 2.0](https://github.com/MohitKumarRostock/CertHead/blob/main/LICENSE), original documentation [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Third-party material](https://github.com/MohitKumarRostock/CertHead/blob/main/THIRD_PARTY.md).
