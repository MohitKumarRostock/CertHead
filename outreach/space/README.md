---
title: CertHead • Risk and privacy certificates
emoji: 🌬️
colorFrom: green
colorTo: blue
sdk: static
app_file: index.html
pinned: false
short_description: Inspect five wind decisions and test a synthetic policy.
tags:
  - arxiv:2612.36569
  - trustworthy-ai
  - differential-privacy
  - industrial-ai
  - model-evaluation
---

# CertHead — Explore Trustworthy AI with Verifiable Risk and Privacy Certificates

The **2.1.0** demo shows how a fixed encoder and a small task-specific prediction rule can support a review decision. Explore all 60 historical candidate reports, trace 36 requests withheld after expiry, or adjust a synthetic review limit. Open `index.html` locally or serve it as a static page. The demo requires no accounts, uploads or external scripts. It cannot accept site records or issue authorization.

[Reproduce the evidence](https://mohitkumarrostock.github.io/CertHead/evaluation.html) · [Join the independent evaluation](https://mohitkumarrostock.github.io/CertHead/participate.html) · [Progress](https://mohitkumarrostock.github.io/CertHead/dashboard.html)

## Evidence and scope

The browser displays a frozen extract of the public report from **certhead-ai 2.1.0**. To reproduce the underlying checks, install `python -m pip install certhead-ai==2.1.0` in a fresh Python 3.10+ environment. Run `python -I -m certhead verify` and compare the evidence ID with `3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29`. [Review the full procedure](https://mohitkumarrostock.github.io/CertHead/validation.html).

Historical measurements from four ENGIE turbines at La Haute Borne via OpenOA underlie the [wind study](https://mohitkumarrostock.github.io/CertHead/wind.html). Service timing, delays and costs are simulated. The display contains released results and selected randomized receipts. It includes no raw measurements or power labels. The separate synthetic examples are teaching aids. No future performance or real operating approval is implied.

## Attribution

- **Research** by Mohit Kumar and Somayeh Kargaran (2026). [Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework](https://arxiv.org/abs/2612.36569). [Version 1](https://arxiv.org/abs/2612.36569v1).
- **Software** by Mohit Kumar (2026). [CertHead 2.1.0](https://doi.org/10.5281/zenodo.25585259). The nine-check workflow and wind simulation extend the original research.
- Copyright 2026 Mohit Kumar. Original code [Apache 2.0](https://github.com/MohitKumarRostock/CertHead/blob/main/LICENSE), original documentation [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Third-party material](https://github.com/MohitKumarRostock/CertHead/blob/main/THIRD_PARTY.md).
