# CertHead

**Private prediction and verifiable risk certificates for fixed encoders**

CertHead fits a small task-specific model on the output of an existing encoder. It helps you decide whether to train, whether a candidate meets a set of requirements and when to withhold predictions. A separate verifier can reconstruct the decisions from released evidence without seeing the input records.

**Version 2.1.0** · Python 3.10+ · No required runtime dependencies · Human-supervised shadow evaluation

[Documentation](https://mohitkumarrostock.github.io/CertHead/) · [Interactive wind study](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Download v2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · [Scientific paper](https://arxiv.org/abs/2612.36569v1)

## Install from PyPI

Use Python 3.10 or later in a fresh virtual environment. The distribution
is **certhead-ai**. Its Python module is `certhead`. The PyPI project named
`certhead` is unrelated. Keep the two packages in separate environments.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install certhead-ai==2.1.0
python -m certhead verify
python -m certhead report --out wind.html
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. The
[original GitHub release](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0) has the same Python package files and
historical evidence. Its wheel uses the original distribution name. Install
one distribution per environment.

Open `wind.html` locally. The verifier checks **60 model evaluations, five decisions and 3,461 journal entries** from a historical wind-farm simulation. It requires no downloads or new private measurements. The interactive report lets you inspect all 12 candidates and follow individual prediction requests from issue to delayed label. Choose a new filename for each export.

## Train on synthetic data

Download the [source examples](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0/examples) and run these commands from the extracted source root.

From the source directory, run both examples in the activated environment.

```sh
python examples/first_task.py
python examples/renewal19_demo.py
```

The first example runs regression and binary prediction. The second demonstrates a cost-based switch, a suspension and recovery. Both use fresh randomization and temporary ledgers for artificial data. A real pilot requires one durable, trusted authority.

| If you want to… | Read |
|---|---|
| Run a model and interpret its output | [Quickstart](https://mohitkumarrostock.github.io/CertHead/quickstart.html) |
| Adapt your own encoder and data | [Data integration](https://mohitkumarrostock.github.io/CertHead/own-data.html) and [Python API](https://mohitkumarrostock.github.io/CertHead/api.html) |
| Understand the scientific basis | [Paper-to-code map](https://mohitkumarrostock.github.io/CertHead/foundations.html) and [the nine certificates](https://mohitkumarrostock.github.io/CertHead/certificates.html) |
| Assess trust and privacy assumptions | [Architecture](https://mohitkumarrostock.github.io/CertHead/architecture.html) and [privacy](https://mohitkumarrostock.github.io/CertHead/privacy.html) |
| Operate a supervised pilot | [Monitoring and recovery](https://mohitkumarrostock.github.io/CertHead/operations.html) and [limitations](https://mohitkumarrostock.github.io/CertHead/limitations.html) |
| Audit the demonstration | [Wind trial](https://mohitkumarrostock.github.io/CertHead/wind.html) and [verification](https://mohitkumarrostock.github.io/CertHead/verification.html) |

## What a pass means

The scheduled workflow checks normalized squared risk, excess risk, central and local privacy, recall, false positive rate, relative risk improvement, expected savings and review capacity. The seven performance checks apply jointly to fixed assessment records, with at least 96% coverage over release noise. The privacy bounds hold under the declared mechanisms and trust assumptions. The default industrial profile limits central epsilon to 1 per disjoint record and local epsilon to 2 per fresh authorized input, both with delta zero.

A historical pass supplies evidence about completed cohorts. Live permission can expire. The recorded trial used genuine wind measurements and simulated timing and costs. It established no future accuracy, real financial savings or safety approval for equipment control.

## Cite the software and the research separately

**Software** · Mohit Kumar (2026). *CertHead: Private prediction and risk certificates for fixed encoders*, version 2.1.0. Zenodo. [DOI 10.5281/zenodo.25585259](https://doi.org/10.5281/zenodo.25585259) · [CITATION.cff](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/CITATION.cff) · [BibTeX](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/CITATION.bib)

**Scientific framework** · Mohit Kumar and Somayeh Kargaran (2026). [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). [DOI](https://doi.org/10.48550/arXiv.2612.36569) · [Reference experiments](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc)

CertHead extends this research with fixed-cohort industrial checks and operational controls. See [how to cite a result](https://mohitkumarrostock.github.io/CertHead/citation.html).

## Development and licensing

Read [the contribution guide](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/CONTRIBUTING.md) for the tests, documentation build and packaging steps. See [security reporting](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/SECURITY.md) and [release notes](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/CHANGELOG.md).

Original code is licensed under [Apache 2.0](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/LICENSE). Original documentation is licensed under [CC BY 4.0](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/LICENSES/CC-BY-4.0.txt). See [third-party notices](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/THIRD_PARTY.md) for exclusions and provenance.
