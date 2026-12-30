<a id="certhead-v210"></a>

# Risk and privacy certificates for fixed-encoder prediction

CertHead v2.1.0 assesses binary classification and bounded regression. A fixed encoder converts an input into numerical features. A task-specific model called a prediction head uses these features to predict a target. The software records the evidence for selecting a head and checks whether the service may use it for a particular request.

[User guide](https://mohitkumarrostock.github.io/CertHead/) · [Model selection and authorization](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html)

[PDF manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) · [Single-page HTML manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.html)

<a id="evidence-and-limits"></a>

## What do the nine certificates establish?

One prediction head must meet all nine requirements in the same evaluation. Seven concern expected performance on a fixed set of labeled records. With the screening and evaluation records held fixed, the seven performance bounds hold simultaneously with probability at least 96% over the noise added for differential privacy. This probability gives no assurance of accuracy on future inputs.

The other two requirements concern privacy. For a privacy parameter ε, the probability of any observable event under either input is at most exp(ε) times its probability under the other. The additive allowance δ is zero in both comparisons.

- **Central differential privacy** protects individual records during screening, training and evaluation. The comparison replaces one record at a fixed position in one of the disjoint datasets. The limit is ε ≤ 1.
- **Local differential privacy** limits what one authorized randomized message reveals when the input changes under a fixed model. The limit is ε ≤ 2.

The service checks authorization and the remaining privacy allowance for each request. A model can meet all nine requirements and later lose authorization. Reproducing a recorded decision consumes no additional privacy budget and grants no permission to issue predictions.

<a id="try-the-verifier"></a>

## Verify model selection and authorization

The following commands use the attached GitHub wheel in a new virtual environment with Python 3.10 or later. The wheel requires no third-party packages at runtime.

```sh
python -m pip install --no-index certhead-2.1.0-py3-none-any.whl
python -m certhead verify
python -m certhead report --out report.html
```

## Illustration with historical wind measurements

In each of five simulated periods, the selected model met all nine requirements. When authorization expired before the third decision, the service withheld 36 predictions. The third evaluation in `report.html` shows why the service selected a different model even though the previous model still qualified.

The study used historical wind measurements, assumed costs and simulated delays in the availability of labels. It provides no authorization for equipment control. The source repository at the v2.1.0 tag also includes [synthetic examples](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0/examples/).

## Cite the work

**Software** · Mohit Kumar (2026). [CertHead v2.1.0](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/CITATION.cff). [Software DOI](https://doi.org/10.5281/zenodo.25585259).

**Scientific framework** · Mohit Kumar and Somayeh Kargaran (2026). [Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework](https://arxiv.org/abs/2612.36569v1).

The Apache License 2.0 covers the original code. CC BY 4.0 covers the original documentation. The [third-party notices](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/THIRD_PARTY.md) identify the sources of other material.

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
