# CertHead — Risk and Privacy Certificates for Trustworthy AI

**Develop task-specific AI models with mathematically certified prediction risk, privacy-preserving training and inference, and continuous operational monitoring.**

CertHead **v2.1.0** fits a small prediction rule, called a *head*, on a fixed encoder for binary classification or bounded regression. The device keeps a new input and its features local. It sends a single randomized symbol from which the receiver derives both a score and a review flag.

The scheduled workflow bounds average risk on assessed cohorts. The service checks authorization on each request and reassesses performance when scheduled labels arrive. A passing result cannot guarantee the next prediction.

[Try the interactive demo](https://mohitkumarrostock.github.io/CertHead/demo/) · [Build a classifier](docs/tutorial.md) · [Documentation](https://mohitkumarrostock.github.io/CertHead/) · [PyPI v2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) · [Scientific paper](https://arxiv.org/abs/2612.36569v1)

## What does CertHead certify?

A model can have low average error and still refer more cases than a team can review. CertHead evaluates both requirements alongside privacy and the value of the model relative to a public benchmark. In the scheduled workflow, **the same head must pass all nine checks on the same assessment cohort**.

| Decision | Certificates in v2.1.0 |
|---|---|
| How much error can the head incur? | **1** Normalized squared risk and **2** excess risk relative to the best rule in the registered family |
| What does the protocol protect? | **3** Central differential privacy for one record in disjoint roles (ε ≤ 1) and **4** local differential privacy for one authorized message per fresh input (ε ≤ 2). Both have δ = 0. |
| Can a team use the model within its review policy? | **5** Recall, **6** false positive rate, **7** risk reduction against the benchmark, **8** expected cost savings and **9** expected review workload |

The seven performance bounds have at least **96% simultaneous coverage** over the noise added for differential privacy for the scheduled fixed cohorts. The two privacy guarantees follow from the mechanisms under their [assumptions](docs/privacy.md). An inconclusive check blocks qualification. [See all thresholds](docs/certificates.md) and [interpret the limits](docs/limitations.md).

The [research by Mohit Kumar and Somayeh Kargaran](https://arxiv.org/abs/2612.36569v1) establishes the framework for privacy-preserving task adaptation. The [paper-to-code map](docs/foundations.md) explains the sampling assumptions and how CertHead extends the research with operational checks, monitoring and recertification.

## When can nine passes still leave a question open?

Consider a synthetic inspection task. The qualified head had **84.44% expected recall overall** and **11.93% in the low-signal interval**. In a separate 100-input illustration, a mean of 27.16 reviews still left a **33.17% chance of exceeding 28 slots**. A team needs to know which groups and which review windows matter before assessing a model.

| Where to start | What you can check |
|---|---|
| [Scientific foundations](docs/foundations.md) | How randomized prediction connects privacy with squared loss |
| [The nine certificates](docs/certificates.md) | Which bounds a head must meet together |
| [Trustworthy AI assurance](docs/assurance.md) | Why a subgroup or a busy shift may need additional evidence |
| [Validation and reproducibility](docs/evidence.md) | Which results the public release can reproduce and where the evidence ends |
| [Independent evaluation](docs/participate.md) | How to check one claim, record an inconclusive result or plan a new application |

**Experimental work.** A separate Phase 6.2 prototype examined group performance, overload probability, encoder identity, persistent suspension and reuse of identities across roles. The project’s AI-assisted tests carry no independent validation credit. The released package retains its nine certificates and privacy budgets.

## How a fixed encoder fits into the system

**Model-agnostic** means that the encoder architecture can vary. Freeze the encoder, preprocessing and score selection independently of the protected records. The scheduled workflow uses one preselected score split into two to four intervals. [Choose an adapter](docs/own-data.md#choose-an-encoder) for numeric features, a local function or a pretrained model.

![A trusted sender checks authorization and sends a single randomized symbol. A separate verifier reconstructs a decision from the released evidence and a retained identifier.](docs/flow.svg)

A reviewer can reconstruct a decision without the original records. A live request still needs current authorization and an unused allowance for that input. If authorization expires while labels are delayed, the sender withholds predictions. [System architecture](docs/architecture.md) · [Monitoring and recertification](docs/operations.md) · [Python API](docs/api.md)

CertHead supports research and human-supervised shadow evaluation. The checks do not establish future accuracy, end-to-end security, subgroup fairness or the safety of autonomous decisions. They give no privacy guarantee for the encoder’s original training or for an entire history of linked records.

## Get started

Use Python 3.10 or newer. The package has no required runtime dependencies. Install **certhead-ai** and import **certhead**. The PyPI package named `certhead` is unrelated. On Windows PowerShell, use `.venv\Scripts\Activate.ps1` for activation.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install certhead-ai==2.1.0
```

Start with the [five-minute classification tutorial](docs/tutorial.md) or the [regression and classification quickstart](docs/quickstart.md). To run the scripts, extract the [v2.1.0 source archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) and run these commands from its root.

```sh
python examples/first_task.py
python examples/renewal19_demo.py
```

The examples use artificial data, fresh randomization and temporary ledgers. A real pilot requires a durable trusted ledger and disjoint rosters. For offline installation, save the [wheel](https://pypi.org/project/certhead-ai/2.1.0/#files) and install it with `python -m pip install --no-index certhead_ai-2.1.0-py3-none-any.whl`.

## Explore three applications

| Task | Exercise | Notebook |
|---|---|---|
| [Binary classification](notebooks/02-private-head.ipynb) | Fit a head on synthetic bearing temperatures. Tighten the workload limit and inspect the outcome. | [Open 02 in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) |
| [Bounded regression](notebooks/03-monitor-renew.ipynb) | Follow a synthetic estimator through renewal, suspension and recertification. | [Open 03 in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) |
| [Historical wind evidence](notebooks/01-verify-wind.ipynb) | Reproduce five decisions and test whether a deliberately changed count is detected. | [Open 01 in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb) |

Use the supplied public or synthetic data in hosted notebooks. The [wind study](docs/wind.md) uses historical measurements with simulated delays and costs. The service withheld 36 requests after authorization expired even though the selected heads had passed all nine checks.

```sh
python -m certhead verify
python -m certhead report --out wind.html
```

The wheel contains the evidence. Expect `verified: true` and `deployable: false`. Choose a fresh output filename, then open the local report or [explore it online](https://mohitkumarrostock.github.io/CertHead/explorer.html). The [verification guide](docs/verification.md) lists the expected counts and evidence identifier.

## Test a claim independently

- **Check the mathematics or privacy accounting.** Start with the [worksheet](validation/INDEPENDENT_REVIEW.md). For V3, save your own calculation before consulting the source, protocol or reference results.
- **Reproduce the release.** [Download and verify the kit](https://mohitkumarrostock.github.io/CertHead/reproduce.html). Run `python -I reproduce.py` in the extracted folder. Report installation, replay and the altered-copy check together, including any failures.
- **Evaluate a new application.** [Register a task and fixed encoder](validation/APPLICATION_PLAN.md) before accessing protected records. For a prospective site evaluation, use the [human-supervised shadow procedure](validation/SHADOW_TRIAL.md).

[Choose an evaluation](docs/participate.md) · [Hugging Face demo](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Evaluation guide](docs/evaluation.md) · [Protocol](docs/validation.md) · [Report template](validation/REPORT_TEMPLATE.md) · [Dashboard](https://mohitkumarrostock.github.io/CertHead/dashboard.html)

Share only an approved, non-sensitive summary through the [form without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or a [public issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml). Public listing requires separate consent. Use [private reporting](SECURITY.md) for suspected disclosure or incorrect certification. [Community guide](docs/community.md) · [Discussions](https://github.com/MohitKumarRostock/CertHead/discussions)

## Cite the software and the research separately

**Software** · Mohit Kumar (2026). *CertHead: Private prediction and risk certificates for fixed encoders*, version 2.1.0. Zenodo. [DOI 10.5281/zenodo.25585259](https://doi.org/10.5281/zenodo.25585259) · [CITATION.cff](CITATION.cff) · [BibTeX](CITATION.bib)

**Scientific framework** · Mohit Kumar and Somayeh Kargaran (2026). [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). [DOI](https://doi.org/10.48550/arXiv.2612.36569) · [Reference experiments](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc)

CertHead extends this research with fixed-cohort industrial checks and operational controls. See [how to cite a result](docs/citation.md).

## Development and licensing

Read [the contribution guide](CONTRIBUTING.md) for the tests, documentation build and packaging steps. See [security reporting](SECURITY.md) and [release notes](CHANGELOG.md).

Original code is licensed under [Apache 2.0](LICENSE). Original documentation is licensed under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See [third-party notices](THIRD_PARTY.md) for exclusions and provenance.
