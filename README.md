# CertHead — Risk and Privacy Certificates for Trustworthy AI

*A model-agnostic framework for private task adaptation and verifiable prediction guarantees.*

**Keep your encoder. Adapt privately. Verify the guarantees.**

CertHead fits a small prediction rule, called a *head*, for binary classification or bounded regression. It bounds prediction risk, protects training and assessment records with differential privacy, and protects each fresh input with local differential privacy. An independent reviewer can replay the decision from released evidence without seeing the original records.

**Model-agnostic** refers to the encoder architecture. You choose the encoder and fix its weights and preprocessing independently of protected records. The certificates cover the adapted head and its specified protocol. The nine-check workflow uses one preselected feature split into two to four intervals.

[Five-minute tutorial](https://mohitkumarrostock.github.io/CertHead/tutorial.html) · [Documentation](https://mohitkumarrostock.github.io/CertHead/) · [PyPI](https://pypi.org/project/certhead-ai/2.1.0/) · [Software DOI](https://doi.org/10.5281/zenodo.25585259) · [Research paper](https://arxiv.org/abs/2612.36569v1)

## Try CertHead without a GitHub account

[Hugging Face Space](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Wind demo](https://mohitkumarrostock.github.io/CertHead/demo/) · [Evaluation kit and instructions](https://mohitkumarrostock.github.io/CertHead/evaluation.html) · [Report a result](https://certhead-evaluation.coyswordfish5.chatgpt.site/) · [Participation and evidence](https://mohitkumarrostock.github.io/CertHead/dashboard.html#phase-3-outreach)

Explore the nine checks and a simulated gap in authorization. Use the standalone kit to reproduce the release locally. The form accepts a short summary for maintainer review, with separate consent for public listing.

## Open call for independent evaluation

[Reproduce the five wind decisions](https://mohitkumarrostock.github.io/CertHead/reproduce.html) with **CertHead 2.1.0**. Download the kit, verify its checksum and run `python -I reproduce.py` in the extracted folder. One local record covers the clean install, historical replay and deliberately altered copy. A separate reader checks the released intervals and journal without importing CertHead. You can report a successful, failed or blocked attempt without a GitHub account.

For an independent calculation, [start with the problem statement](validation/INDEPENDENT_REVIEW.md) before reading reference results. Industrial teams can [plan a human-supervised shadow trial](validation/SHADOW_TRIAL.md). Keep private data on site.

## Run a notebook or check a claim

| Start with | Run in Colab | What to look for |
|---|---|---|
| [Wind evidence](notebooks/01-verify-wind.ipynb) | [Open 01](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb) | Reproduce five decisions and reject a changed copy |
| [Binary classification](notebooks/02-private-head.ipynb) | [Open 02](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) | Change review capacity and test a stopped screen |
| [Bounded regression](notebooks/03-monitor-renew.ipynb) | [Open 03](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) | Follow renewal, suspension and recertification |

Use a fresh kernel with the supplied public or synthetic data. Keep private records out of hosted notebooks and public issues.

**Evaluate CertHead 2.1.0.** Pick one [validation experiment](https://mohitkumarrostock.github.io/CertHead/validation.html), record the result in the [report template](validation/REPORT_TEMPLATE.md) and [share an approved summary](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml). The [dashboard](https://mohitkumarrostock.github.io/CertHead/dashboard.html) separates project benchmarks from external reports. Unexpected outcomes and blockers are welcome.

[Community guide](https://mohitkumarrostock.github.io/CertHead/community.html) · [Discussions](https://github.com/MohitKumarRostock/CertHead/discussions) · [Private reporting](SECURITY.md)

## Try it on a real dataset

Why would a model pass all nine checks and still withhold a prediction? In a simulation using historical ENGIE wind measurements, authorization expired while the service waited for labels. The sender withheld **36 requests over nine days**. The next assessment qualified a different head.

[![Five wind cohorts. Head 6 was certified and renewed, then replaced by head 0, which was renewed twice. All five decisions passed nine checks.](docs/decisions.svg)](https://mohitkumarrostock.github.io/CertHead/explorer.html)

[Explore the interactive study](https://mohitkumarrostock.github.io/CertHead/explorer.html) or reproduce it locally with Python 3.10 or newer. The package has no required runtime dependencies. Use a fresh environment. **Install `certhead-ai` and import `certhead`**. The project named `certhead` on PyPI is unrelated.

On Windows PowerShell, replace the activation command with `.venv\Scripts\Activate.ps1`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install certhead-ai==2.1.0
python -m certhead verify
python -m certhead report --out wind.html
```

For offline installation, download the [PyPI wheel](https://pypi.org/project/certhead-ai/2.1.0/#files) in advance. In its directory, replace the installation command with `python -m pip install --no-index certhead_ai-2.1.0-py3-none-any.whl`. The wheel includes the historical evidence.

Open `wind.html` locally. The verifier checks **60 model evaluations, five decisions and 3,461 journal entries** from a historical wind-farm simulation. It requires no downloads or new private measurements. The interactive report lets you inspect all 12 candidates and follow individual prediction requests from issue to delayed label. Choose a new filename for each export.

## Fit your own head

The [five-minute tutorial](docs/tutorial.md) uses the published package and a synthetic bearing sensor. Change the review capacity to see how the same task can lead to a different decision. For a prefit model, [choose a fixed encoder](docs/own-data.md#choose-an-encoder) and register its feature order before training.

Download and extract the [v2.1.0 source archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) for the example scripts. Keep the PyPI environment active, open the directory containing `examples/` and run both examples.

```sh
python examples/first_task.py
python examples/renewal19_demo.py
```

The first example runs regression and binary prediction. The second demonstrates a cost-based switch, a suspension and recovery. Both use fresh randomization and temporary ledgers for artificial data. A real pilot requires one durable, trusted authority.

| If you want to… | Read |
|---|---|
| Run a model and interpret its output | [Quickstart](docs/quickstart.md) |
| Adapt your own encoder and data | [Data integration](docs/own-data.md) and [Python API](docs/api.md) |
| Understand the scientific basis | [Paper-to-code map](docs/foundations.md) and [the nine certificates](docs/certificates.md) |
| Assess trust and privacy assumptions | [Architecture](docs/architecture.md) and [privacy](docs/privacy.md) |
| Operate a supervised pilot | [Monitoring and recovery](docs/operations.md) and [limitations](docs/limitations.md) |
| Audit the demonstration | [Wind trial](docs/wind.md) and [verification](docs/verification.md) |

## What a pass means

All nine checks must pass for **one head on one cohort**. The [industrial profile](docs/certificates.md) groups them as follows.

| Question | Certificates |
|---|---|
| How much error does the head incur? | 1. Prediction risk · 2. Excess risk within the comparison family |
| Whose data are protected? | 3. Central privacy for disjoint records (ε ≤ 1) · 4. Local privacy for one message per fresh input (ε ≤ 2). Both use δ = 0. |
| Can the review team use the result? | 5. Recall · 6. False positive rate · 7. Risk reduction vs. benchmark · 8. Expected savings · 9. Review capacity |

The seven performance bounds have at least 96% simultaneous coverage over private release noise on the scheduled fixed cohorts. The two privacy bounds follow from the mechanisms and their [assumptions](docs/privacy.md). A pass describes the assessed records. A separate live check determines whether a new prediction is authorized.

The wind study simulated the timing and costs. Its results establish neither future accuracy nor realized savings. CertHead 2.1.0 supports research and human-supervised shadow evaluation. Equipment control is outside its scope.

## Cite the software and the research separately

**Software** · Mohit Kumar (2026). *CertHead: Private prediction and risk certificates for fixed encoders*, version 2.1.0. Zenodo. [DOI 10.5281/zenodo.25585259](https://doi.org/10.5281/zenodo.25585259) · [CITATION.cff](CITATION.cff) · [BibTeX](CITATION.bib)

**Scientific framework** · Mohit Kumar and Somayeh Kargaran (2026). [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). [DOI](https://doi.org/10.48550/arXiv.2612.36569) · [Reference experiments](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc)

CertHead extends this research with fixed-cohort industrial checks and operational controls. See [how to cite a result](docs/citation.md).

## Development and licensing

Read [the contribution guide](CONTRIBUTING.md) for the tests, documentation build and packaging steps. See [security reporting](SECURITY.md) and [release notes](CHANGELOG.md).

Original code is licensed under [Apache 2.0](LICENSE). Original documentation is licensed under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See [third-party notices](THIRD_PARTY.md) for exclusions and provenance.
