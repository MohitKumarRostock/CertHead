<a id="certhead-v210"></a>

# CertHead — Risk and Privacy Certificates for Trustworthy AI

CertHead v2.1.0 trains a task-specific model on features from a fixed encoder. It evaluates prediction risk, differential privacy and operational requirements. It records the evidence needed to verify which model qualified for use and when its authorization expired.

[User guide](https://mohitkumarrostock.github.io/CertHead/) · [Model selection and authorization](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html)

[PDF manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) · [Single-page HTML manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.html)

<a id="try-the-verifier"></a>

## Verify model selection and authorization

Download the wheel below and run these commands in a Python 3.10+ virtual environment. The wheel has no third-party runtime dependencies.

```sh
python -m pip install --no-index certhead-2.1.0-py3-none-any.whl
python -m certhead verify
python -m certhead report --out report.html
```

The third evaluation in `report.html` shows why CertHead selected a different model even though the previous model still met all nine requirements. The source archive includes synthetic examples in `examples/`.

<a id="evidence-and-limits"></a>

## What do the nine certificates establish?

In a simulation using historical wind turbine measurements, CertHead evaluated 12 models in each of five periods. The model selected in each period met all nine requirements. The seven performance bounds hold simultaneously with probability at least 96% over the privacy noise for the fixed evaluation sets.

Central differential privacy protects each record in the disjoint data sets under replacement of one record (ε ≤ 1, δ = 0). Local differential privacy protects the input to one authorized prediction under a fixed model (ε ≤ 2, δ = 0). Verifying the recorded results consumes no additional privacy budget.

The simulation uses assumed costs and label delays. The results do not establish future performance or authorize equipment control.

## Cite the work

**Software** · Mohit Kumar (2026). [CertHead v2.1.0](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/CITATION.cff).

**Scientific framework** · Mohit Kumar and Somayeh Kargaran (2026). [Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework](https://arxiv.org/abs/2612.36569v1).

The original code is licensed under Apache 2.0 and original documentation under CC BY 4.0. See the [third-party notices](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/THIRD_PARTY.md).
