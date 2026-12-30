<a id="certhead-v210"></a>

<a id="risk-and-privacy-certificates-for-fixed-encoder-prediction"></a>

# CertHead · Joint privacy and risk certification for trustworthy AI

## Which prediction model can a service use?

CertHead v2.1.0 evaluates prediction models for two tasks. A model can choose between two labels or predict a number within a specified range. For either task, a single model must meet the privacy and performance requirements together.

An existing model, the **encoder**, converts each input into numbers. Its parameters stay fixed. A smaller model, the **prediction head**, learns to predict the target from those numbers. A certificate records the evidence for selecting a head. A separate check determines whether the service may use that head for a particular request.

[User guide](https://mohitkumarrostock.github.io/CertHead/) · [Model selection and authorization](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html)

[PDF manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) · [Single-page HTML manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.html)

<a id="evidence-and-limits"></a>

<a id="what-do-the-nine-certificates-establish"></a>

## What do the nine checks establish?

One model must pass all nine checks in the same evaluation. Seven concern expected performance on a fixed set of cases with known answers. Random noise protects individual records but makes the assessment uncertain. With the screening and evaluation records held fixed, the probability that all seven performance bounds hold together is at least 96% over the added noise. This percentage does not measure accuracy on future cases.

The other two checks concern privacy. They limit how much more likely a recipient is to observe the same result after a protected input changes. For a privacy parameter ε, the probability of any observable event can increase by at most a factor of exp(ε). The bound applies in both directions. Neither comparison allows an additional probability term, so δ = 0.

- **Central differential privacy** limits disclosure during screening, training and evaluation. The comparison replaces one record at a fixed position in one of the datasets. The datasets share no records. The limit is ε ≤ 1.
- **Local differential privacy** limits what a single authorized message reveals. A fixed model uses randomness to produce the message. The comparison changes the input. The limit is ε ≤ 2.

A model that passed all nine checks can later lose permission to issue predictions. Each request requires current authorization and enough unused privacy allowance. Checking a past decision uses no additional allowance and grants no new permission.

## Illustration with a language model

A service could use a language model to represent a support request numerically. A prediction head could then estimate whether the request needs specialist review. An operator could compare the estimate with expert judgments. A separate capacity assessment would ask whether staff can handle the expected number of referrals.

This example describes a possible application. A privacy bound for the randomized prediction message does not protect the text if the service also sends the original request. Performance on new requests and staffing needs would require evidence from the intended service.

<a id="try-the-verifier"></a>

<a id="verify-model-selection-and-authorization"></a>

## How to check a past decision

The example below uses the wheel, a Python installation file attached to the GitHub release. The commands run in a new virtual environment with Python 3.10 or later. The software needs no third-party packages to run. The final command creates a report that opens in a browser.

```sh
python -m pip install --no-index certhead-2.1.0-py3-none-any.whl
python -m certhead verify
python -m certhead report --out report.html
```

## Illustration with historical wind measurements

In each of five simulated periods, the selected model met all nine requirements. When authorization expired before the third decision, the service withheld 36 predictions. The third evaluation in `report.html` explains why the service changed models even though the previous one still met the requirements.

The study used historical wind measurements, assumed costs and simulated delays before measured power values became available. It provides no authorization for equipment control. The source repository at the v2.1.0 tag also includes [synthetic examples](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0/examples/).

<a id="cite-the-work"></a>

## Which sources should I cite?

**Software** · Mohit Kumar (2026). [CertHead v2.1.0](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/CITATION.cff). [Software DOI](https://doi.org/10.5281/zenodo.25585259).

**Scientific framework** · Mohit Kumar and Somayeh Kargaran (2026). [Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework](https://arxiv.org/abs/2612.36569v1).

The Apache License 2.0 covers the original code. CC BY 4.0 covers the original documentation. The [third-party notices](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/THIRD_PARTY.md) identify the sources of other material.

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
