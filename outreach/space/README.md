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

CertHead **v2.1.0** supports privacy-preserving classification and bounded regression. It fits a prediction rule, called a *head*, on a fixed encoder.

Monitoring checks the current authorization on each request. Reassessment uses scheduled labels. Start with **Framework** to choose a claim and inspect its limits. In this workflow, a single head must pass all nine checks on the same assessment cohort. Fix the encoder and preprocessing independently of protected records. The design uses one preselected feature divided into two to four intervals.

| Interactive view | Question |
|---|---|
| Framework | What do the two risk, two privacy and five operational checks establish? |
| Privacy & risk | How does a single randomized symbol change expected squared loss? |
| Review capacity | When does uncertain evidence block renewal in a synthetic example? |
| Assurance | How often could a synthetic review queue exceed the available slots? |
| Wind study | Which heads qualified in five assessments of historical turbine data? |
| Expiry replay | Why were 36 simulated requests withheld despite a prior pass? |

Open `index.html` locally or serve it as a static page. The demo uses no external scripts or uploads. It cannot accept site records or issue authorization. The seven performance bounds cover fixed cohorts with at least 96% simultaneous coverage over release noise. The two privacy claims depend on the mechanisms and their assumptions. These checks do not certify future accuracy, fairness or regulatory compliance.

[Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html) · [Nine certificates](https://mohitkumarrostock.github.io/CertHead/certificates.html) · [Reproduce the evidence](https://mohitkumarrostock.github.io/CertHead/evaluation.html) · [Join the independent evaluation](https://mohitkumarrostock.github.io/CertHead/participate.html) · [Progress](https://mohitkumarrostock.github.io/CertHead/dashboard.html)

## What can nine passes leave unresolved?

In a two-symbol illustration with 20 high-route inputs and 80 low-route inputs, the expected workload is 27.16 reviews. The chance of exceeding 28 slots is 33.17%. Open **Assurance** to change the mix or capacity, then compare the result with the expected-workload rule in **Review capacity**. Use hypothetical inputs only.

[Trustworthy AI assurance](https://mohitkumarrostock.github.io/CertHead/assurance.html) explains five experimental safeguards outside the released package. The [results guide](https://mohitkumarrostock.github.io/CertHead/evidence.html) distinguishes the project’s AI-assisted tests from independent evidence.

## Evidence and scope

The browser displays a frozen extract of the public report from **certhead-ai 2.1.0**. To reproduce the underlying checks, install `python -m pip install certhead-ai==2.1.0` in a fresh Python 3.10+ environment. Run `python -I -m certhead verify` and compare the evidence ID with `3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29`. [Review the full procedure](https://mohitkumarrostock.github.io/CertHead/validation.html).

The scheduled privacy bounds are ε ≤ 1 for a single fixed-position replacement across disjoint roles and ε ≤ 2 for one authorized symbol per fresh input under a fixed model. Both have δ = 0. Repeated draws or linked records need separate accounting.

Historical measurements from four ENGIE turbines at La Haute Borne via OpenOA underlie the [wind study](https://mohitkumarrostock.github.io/CertHead/wind.html). Service timing, delays and costs are simulated. The display contains released results and selected randomized receipts. It includes no raw measurements or power labels. The separate synthetic examples are teaching aids. No future performance or real operating approval is implied.

## Attribution

- **Research** by Mohit Kumar and Somayeh Kargaran (2026). [Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework](https://arxiv.org/abs/2612.36569). [Version 1](https://arxiv.org/abs/2612.36569v1).
- **Software** by Mohit Kumar (2026). [CertHead 2.1.0](https://doi.org/10.5281/zenodo.25585259). The nine-check workflow and wind simulation extend the original research.
- Copyright 2026 Mohit Kumar. Original code [Apache 2.0](https://github.com/MohitKumarRostock/CertHead/blob/main/LICENSE), original documentation [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Third-party material](https://github.com/MohitKumarRostock/CertHead/blob/main/THIRD_PARTY.md).
