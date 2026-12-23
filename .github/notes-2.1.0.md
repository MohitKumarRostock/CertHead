# CertHead v2.1.0

CertHead adapts a fixed encoder to a prediction task. It checks the expected loss, operational requirements and privacy guarantees together, and records what an independent reviewer needs to reconstruct the decision.

[User guide](https://mohitkumarrostock.github.io/CertHead/) · [Interactive wind study](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html)

## Try the verifier

Download the wheel below and run these commands in a Python 3.10+ virtual environment. The wheel has no third-party runtime dependencies.

```sh
python -m pip install --no-index certhead-2.1.0-py3-none-any.whl
python -m certhead verify
python -m certhead report --out wind.html
```

Open the local report and select the third assessment to inspect the switch between two qualifying heads. The source archive includes runnable synthetic tasks in `examples/`.

## Evidence and limits

The verifier reconstructs 60 evaluations across five fixed assessment cohorts in a wind-farm simulation. Each selected head met all nine checks. Central privacy is bounded by ε ≤ 1 per disjoint record and local privacy by ε ≤ 2 per fresh authorized input, both with δ = 0. The replay uses no additional privacy budget.

At least 96% simultaneous coverage applies to the performance checks over the release noise on those cohorts. Label timing and operating costs are simulated. This release supports human-supervised evaluation. It does not establish future performance or authorize equipment control.

## Cite the work

**Software** · Mohit Kumar (2026). [CertHead v2.1.0](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/CITATION.cff).

**Scientific framework** · Mohit Kumar and Somayeh Kargaran (2026). [Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework](https://arxiv.org/abs/2612.36569v1).

The original code is licensed under Apache 2.0 and original documentation under CC BY 4.0. See the [third-party notices](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/THIRD_PARTY.md).
