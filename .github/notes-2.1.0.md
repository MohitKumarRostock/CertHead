<a id="certhead-v210"></a>

<a id="risk-and-privacy-certificates-for-fixed-encoder-prediction"></a>

# CertHead · Joint privacy and risk certification for trustworthy AI

<a id="which-prediction-model-can-a-service-use"></a>

## Model selection and authorization

CertHead v2.1.0 assesses whether a prediction model meets privacy and performance requirements for a specified task. The task may be binary classification, which distinguishes between two categories, or bounded regression, which estimates a number within a specified range.

An **encoder** converts each input into numerical features. Its parameters remain fixed while a smaller model, the **prediction head**, learns to predict the target from those features. A certificate records the evidence for selecting a prediction head. The service must also establish whether it has permission to use the selected head for each request.

[User guide](https://mohitkumarrostock.github.io/CertHead/) · [Model selection and authorization](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html)

[PDF manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) · [Single-page HTML manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.html)

<a id="evidence-and-limits"></a>

<a id="what-do-the-nine-certificates-establish"></a>

<a id="what-do-the-nine-checks-establish"></a>

## Performance bounds and privacy guarantees

One model must meet nine requirements in the same evaluation. Seven concern expected performance on records with known outcomes. These requirements cover prediction error, improvement over a reference model, identification of positive cases, false alarms, cost and review workload.

The assessment uses random noise to protect individual records. When the screening and evaluation records are held fixed, the probability that all seven performance bounds hold together is at least 96% over this noise. This percentage gives no estimate of prediction accuracy on future cases.

The two privacy requirements limit the effect of a change in one record or input on what a recipient observes. For a privacy parameter ε, the probability of any observable event in either case is at most exp(ε) times its probability in the other. Both guarantees use pure differential privacy, with no additive allowance (δ = 0).

- **Central differential privacy** limits disclosure during screening, training and evaluation. The comparison replaces one record at a fixed position in one of the datasets. The datasets share no records. The limit is ε ≤ 1.
- **Local differential privacy** limits what a single authorized message reveals. A fixed model uses randomness to produce the message. The comparison changes the input. The limit is ε ≤ 2.

Qualification establishes that the model met the requirements at the time of assessment. Each subsequent prediction requires current authorization and sufficient privacy allowance. Verification of a past decision consumes no additional privacy allowance and grants no permission to predict.

## Illustration with a language model

A possible application is the referral of customer requests to specialists. A language model could produce numerical features for each request. A prediction head could use these features to estimate whether specialist review is necessary. Expert judgments would provide reference outcomes for evaluating the predictions. The expected referral rate would inform staffing estimates.

The privacy guarantee for a randomized prediction message does not extend to the original request if the service transmits its text. Performance on new requests and the probability of exceeding review capacity would require evidence from the intended service.

<a id="try-the-verifier"></a>

<a id="verify-model-selection-and-authorization"></a>

<a id="how-to-check-a-past-decision"></a>

## Verification of a recorded decision

The following commands install the attached Python installation file, called a wheel, in a new virtual environment with Python 3.10 or later. The package has no third-party runtime dependencies. The final command creates an HTML report for inspection in a browser.

```sh
python -m pip install --no-index certhead-2.1.0-py3-none-any.whl
python -m certhead verify
python -m certhead report --out report.html
```

## Illustration with historical wind measurements

The study simulated model selection for wind power prediction over five periods. The selected model met all nine requirements in every period. Authorization expired before the third selection decision, so the service withheld 36 predictions. The third assessment in `report.html` explains why another model was selected even though the previous model still qualified.

The study combined historical wind measurements with assumed costs and simulated delays in receiving measured power values. The simulation confers no permission to control equipment. The v2.1.0 source repository also contains [synthetic examples](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0/examples/).

<a id="cite-the-work"></a>

<a id="which-sources-should-i-cite"></a>

## Scientific and software references

**Software** · Mohit Kumar (2026). [CertHead v2.1.0](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/CITATION.cff). [Software DOI](https://doi.org/10.5281/zenodo.25585259).

**Scientific framework** · Mohit Kumar and Somayeh Kargaran (2026). [Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework](https://arxiv.org/abs/2612.36569v1).

The Apache License 2.0 covers the original code. CC BY 4.0 covers the original documentation. The [third-party notices](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/THIRD_PARTY.md) identify the sources of other material.

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
