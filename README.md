# CertHead

**Private prediction and verifiable risk certificates for fixed encoders**

CertHead fits a small task-specific model on the output of an existing encoder. It helps you decide whether to train, whether a candidate meets a set of requirements and when to withhold predictions. A separate verifier can reconstruct the decisions from released evidence without seeing the input records.

**Version 2.1.0** · Python 3.10+ · No required runtime dependencies · Human-supervised shadow evaluation

[Documentation](https://mohitkumarrostock.github.io/CertHead/) · [Interactive wind study](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Download v2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · [Scientific paper](https://arxiv.org/abs/2612.36569v1)

## Start with the evidence

**Package name.** The project called `certhead` on PyPI is unrelated. Use a fresh virtual environment for this framework and avoid installing both projects together. The Python import for this release is `certhead`.

Download the source code from the [v2.1.0 release](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) and extract it. Open a terminal in the directory containing `pyproject.toml`. On Windows PowerShell, replace the activation command with `.venv\Scripts\Activate.ps1`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install .
python -m certhead verify
python -m certhead report --out wind.html
```

For an offline installation, download the wheel from the same release. In its directory, use `python -m pip install --no-index certhead-2.1.0-py3-none-any.whl` in place of the source installation command. The wheel includes the historical evidence. The tutorials below use files from the source tree.

Open `wind.html` locally. The verifier checks **60 model evaluations, five decisions and 3,461 journal entries** from a historical wind-farm simulation. It requires no downloads or new private measurements. The interactive report lets you inspect all 12 candidates and follow individual prediction requests from issue to delayed label. Choose a new filename for each export.

## Train on synthetic data

From the source directory, run both examples in the activated environment.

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

The scheduled workflow checks normalized squared risk, excess risk, central and local privacy, recall, false positive rate, relative risk improvement, expected savings and review capacity. The seven performance checks apply jointly to fixed assessment records, with at least 96% coverage over release noise. The privacy bounds hold under the declared mechanisms and trust assumptions. The default industrial profile limits central epsilon to 1 per disjoint record and local epsilon to 2 per fresh authorized input, both with delta zero.

A historical pass supplies evidence about completed cohorts. Live permission can expire. The recorded trial used genuine wind measurements and simulated timing and costs. It established no future accuracy, real financial savings or safety approval for equipment control.

## Cite the software and the research separately

**Software** · Mohit Kumar (2026). *CertHead: Private prediction and risk certificates for fixed encoders*, version 2.1.0. Zenodo. [DOI 10.5281/zenodo.25585259](https://doi.org/10.5281/zenodo.25585259) · [CITATION.cff](CITATION.cff) · [BibTeX](CITATION.bib)

**Scientific framework** · Mohit Kumar and Somayeh Kargaran (2026). [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). [DOI](https://doi.org/10.48550/arXiv.2612.36569) · [Reference experiments](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc)

CertHead extends this research with fixed-cohort industrial checks and operational controls. See [how to cite a result](docs/citation.md).

## Development and licensing

Read [the contribution guide](CONTRIBUTING.md) for the tests, documentation build and packaging steps. See [security reporting](SECURITY.md) and [release notes](CHANGELOG.md).

Original code is licensed under [Apache 2.0](LICENSE). Original documentation is licensed under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See [third-party notices](THIRD_PARTY.md) for exclusions and provenance.
