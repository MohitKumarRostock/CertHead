# CertHead — Risk and Privacy Certificates for Trustworthy AI

CertHead trains a task-specific model on features from a fixed encoder. It bounds the model’s expected squared error on a labeled evaluation set.

CertHead **v2.1.0** supports binary classification and bounded regression. In binary classification, the target has two possible values. In bounded regression, the target is a numerical value within a specified range. An encoder maps each input to features. The task-specific model fitted to these features is called a *prediction head*.

Central differential privacy protects individual records during screening, training and evaluation. At inference, the input and its features stay on the device. The device sends one message using randomized response. Under a fixed model, this mechanism provides local differential privacy for that input.

The service checks authorization on every prediction request. CertHead supports up to five scheduled evaluations, including the first. Each evaluation uses a separate set of labeled records to determine which models, if any, qualify to issue predictions.

[Try the interactive demo](https://mohitkumarrostock.github.io/CertHead/demo/) · [Build a classifier](docs/tutorial.md) · [Documentation](https://mohitkumarrostock.github.io/CertHead/) · [PyPI v2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) · [Scientific paper](https://arxiv.org/abs/2612.36569v1)

[PDF manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) · [Single-page HTML manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.html)

**Language-model services.** The separate [Phase 12.0 research report and replay](https://github.com/MohitKumarRostock/CertHead/tree/main/research/language-services) examine when a service can limit disclosure, workload and failures without review. One restricted laboratory service received approval. Two assessments of a second service withheld approval. These experiments leave the v2.1.0 guarantees unchanged.

<a id="how-certhead-works"></a>

## How does CertHead train, evaluate and authorize a model?

CertHead trains a prediction head on features from a fixed encoder. It evaluates each candidate against the same nine requirements and checks authorization before each prediction.

For example, consider a classifier that flags bearings for inspection. Its encoder calculates how far the bearing temperature exceeds room temperature. The prediction head uses this temperature difference to assign a score to the bearing.

1. **Screening and training.** Screening assesses whether a candidate could reduce prediction risk by the required amount relative to a reference model. If training can proceed, CertHead adds noise to summary statistics from a separate training set. It uses these statistics to fit candidate prediction heads.
2. **Evaluation.** CertHead evaluates the fixed candidates on a separate set of labeled records. One candidate must satisfy all nine requirements. CertHead computes that candidate’s seven performance bounds on the same records.
3. **Inference.** The prediction head assigns an index to the input. The device uses *randomized response* to send the assigned index or an alternative. The recipient converts this message into a prediction score and uses the score to decide whether to request human review.
4. **Monitoring.** The service checks the model’s authorization for every request. When all labels for a scheduled evaluation are available within the prescribed time window, the application can initiate the evaluation. If authorization expires before the next decision, the service withholds predictions.

![A fixed encoder processes the input locally. The receiver obtains one randomized message. A reviewer can separately verify the evaluation results.](docs/flow.svg)

The [architecture](docs/architecture.md) shows where each computation runs. The [Python API](docs/api.md) documents the corresponding functions. The [monitoring guide](docs/operations.md) explains when authorization expires and which conditions allow renewal.

## What does CertHead certify?

A certificate states a mathematical guarantee under specified assumptions. For regression, CertHead clips the target to the specified range and rescales it to [0, 1]. A normalized score of at least 0.5 triggers review. To compute recall and the false positive rate, CertHead treats a regression target at or above the midpoint of its range as a positive case.

| Certificate | What CertHead checks |
|---|---|
| 1. Prediction risk | The upper bound on mean squared error, averaged over randomized predictions on the evaluation set, is at most 0.10. |
| 2. Excess risk | The upper bound on the difference between the candidate’s risk and the lowest risk in a predefined family of prediction rules is at most 0.01. |
| 3. Central differential privacy | The released statistics satisfy differential privacy when one record at a fixed position is replaced (ε ≤ 1, δ = 0). The screening, training and evaluation sets must be disjoint. |
| 4. Local differential privacy | One authorized randomized message protects the input under a fixed model (ε ≤ 2, δ = 0). |
| 5. Recall | The lower bound on the expected fraction of positive cases flagged for review is at least 70%. |
| 6. False positive rate | The upper bound on the expected fraction of negative cases flagged for review is at most 20%. |
| 7. Relative risk reduction | A paired comparison on the same records establishes a reduction of at least 5% relative to a public reference model with positive risk. |
| 8. Expected cost savings | The lower bound on the reference model’s expected cost minus the candidate’s expected cost is strictly positive. The calculation includes errors and reviews. |
| 9. Expected review workload | The upper bound on the expected fraction of cases flagged for review is at or below the limit specified in the evaluation plan. |

For the fixed evaluation datasets, the probability that all seven performance bounds hold together is **at least 96%**. This probability refers to the noise added for differential privacy. It gives no accuracy guarantee for an individual prediction or for future data. The privacy guarantees follow separately from the [privacy mechanisms and their assumptions](docs/privacy.md).

If the entire interval for a performance measure violates its threshold, the candidate fails that requirement. If the interval includes values on both sides of the threshold, the result is inconclusive. Either outcome prevents the candidate from qualifying. The [nine decision rules](docs/certificates.md) specify how each measure is tested. The [scope and limitations](docs/limitations.md) explain which conclusions require additional evidence.

<a id="when-can-nine-passes-still-leave-a-question-open"></a>

<a id="why-averages-need-context"></a>

<a id="what-can-average-recall-and-workload-conceal"></a>

## What do overall recall and expected workload tell us?

Overall recall can conceal differences between subgroups. The expected workload alone cannot establish how often the number of requests will exceed review capacity.

In a synthetic inspection example, 4,000 defective parts fell in the upper feature interval and 200 in the lower interval. Expected recall was **84.44%** across all 4,200 defective parts. In the lower interval, the model flagged only **11.93%** of the defective parts in expectation.

In a separate batch of 100 parts, 20 fell in the upper interval and 80 in the lower interval. The expected number of reviews was **27.16**. A team with 28 slots still had a **33.17% probability** of receiving at least 29 review requests.

The [worked examples](docs/assurance.md) give the probabilities and calculations for both cases. In separate tests, the project team checked whether a prototype detected encoder changes and record reuse, and whether a suspension persisted after a restart. The [evaluation results](docs/evidence.md) distinguish these internal, AI-assisted experiments from the nine guarantees in CertHead v2.1.0.

<a id="how-a-fixed-encoder-fits-into-the-system"></a>

## Which encoders can I use?

CertHead is **model-agnostic** in the sense that different encoder architectures can supply the features. The encoder, preprocessing and choice of feature must be fixed independently of the protected records. The scheduled evaluation divides the selected feature into two to four intervals. The [encoder guide](docs/own-data.md#choose-an-encoder) covers numeric features, local functions and pretrained models.

CertHead supports research and supervised *shadow evaluation*, in which the model runs alongside the existing process without influencing operational decisions. The guarantees do not cover the encoder’s original training, a person’s entire history of linked records, subgroup fairness, end-to-end security or the safety of autonomous decisions.

<a id="get-started"></a>

## Install CertHead and train a model

CertHead requires Python 3.10 or later and has no required third-party runtime dependencies. The distribution name is **certhead-ai**. The Python import name is `certhead`. The PyPI package named `certhead` is unrelated. On Windows PowerShell, use `.venv\Scripts\Activate.ps1` for activation.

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

The examples use synthetic data. A temporary database records how much of the privacy budget each procedure uses. In an operational study, use disjoint datasets and keep the privacy ledger in trusted storage across runs. The ledger records privacy expenditure. For offline installation, save the [wheel](https://pypi.org/project/certhead-ai/2.1.0/#files) and install it with `python -m pip install --no-index certhead_ai-2.1.0-py3-none-any.whl`.

<a id="explore-three-applications"></a>

## Classification, regression and model selection

| Task | Exercise | Notebook |
|---|---|---|
| [Binary classification](notebooks/02-private-head.ipynb) | Train a classifier on synthetic bearing temperatures and vary the review limit. | [Open 02 in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) |
| [Bounded regression](notebooks/03-monitor-renew.ipynb) | Compare four evaluations of a power estimator as the limit on expected reviews changes. | [Open 03 in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) |
| [Model selection and authorization](notebooks/01-verify-wind.ipynb) | Reproduce the selection decisions from a wind power simulation and check whether the verifier detects an altered report count. | [Open 01 in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb) |

Use the supplied public or synthetic data in hosted notebooks. The [model selection example](docs/wind.md) uses historical wind turbine measurements to estimate power. The simulation uses hypothetical costs and label delays. The service withheld 36 predictions during the nine days between expiry and the next authorization decision.

```sh
python -m certhead verify
python -m certhead report --out wind.html
```

The installation package includes the recorded results. Successful verification returns `"verified": true` and `"deployable": false`. The report command requires an unused output path. Open the local report or [inspect model selection and authorization online](https://mohitkumarrostock.github.io/CertHead/explorer.html). The [verification guide](docs/verification.md) lists the expected counts and evidence identifier.

> **Verification and authorization.** Verification confirms that the five recorded decisions can be reconstructed from the published statistics. Issuing a prediction requires current authorization and an unused privacy allowance for that input.

<a id="test-a-claim-independently"></a>

## Independent evaluation

- **Mathematics and privacy.** The [independent review worksheet](validation/INDEPENDENT_REVIEW.md) asks you to find the minimum prediction risk and compare the probabilities of each possible message across input indices. For an independent mathematical review (V3), record both calculations before consulting the source code, protocol or reference answers.
- **Reproducibility.** [Download and verify the evaluation kit](https://mohitkumarrostock.github.io/CertHead/reproduce.html). Run `python -I reproduce.py` in the extracted folder. Report installation, verification of the original results and the test on an intentionally modified copy. Include any failures.
- **Application studies.** [Specify the task and encoder](validation/APPLICATION_PLAN.md) before accessing protected records. The [supervised evaluation procedure](validation/SHADOW_TRIAL.md) describes a prospective study.

[Choose an evaluation](docs/participate.md) · [Hugging Face demo](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Evaluation guide](docs/evaluation.md) · [Protocol](docs/validation.md) · [Report template](validation/REPORT_TEMPLATE.md) · [Dashboard](https://mohitkumarrostock.github.io/CertHead/dashboard.html)

Share only an approved, non-sensitive summary through the [submission form that requires no GitHub account](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or a [public issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml). Public listing requires separate consent. Use [private reporting](SECURITY.md) for suspected disclosure or incorrect certification.

[Community guide](docs/community.md) · [Discussions](https://github.com/MohitKumarRostock/CertHead/discussions)

## Scientific basis

The [research by Mohit Kumar and Somayeh Kargaran](https://arxiv.org/abs/2612.36569v1) studies privacy-preserving task adaptation. The [scientific foundations](docs/foundations.md) explain the sampling assumptions and identify which results the software implements.

## Cite the software and the research separately

**Software** · Mohit Kumar (2026). *CertHead: Private prediction and risk certificates for fixed encoders*, version 2.1.0. Zenodo. [DOI 10.5281/zenodo.25585259](https://doi.org/10.5281/zenodo.25585259) · [CITATION.cff](CITATION.cff) · [BibTeX](CITATION.bib)

**Scientific framework** · Mohit Kumar and Somayeh Kargaran (2026). [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). [DOI](https://doi.org/10.48550/arXiv.2612.36569) · [Reference experiments](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc)

CertHead extends this research with scheduled evaluations on fixed datasets and controls on when a model can issue predictions. See [how to cite a result](docs/citation.md).

## Development and licensing

Read [the contribution guide](CONTRIBUTING.md) for instructions on running tests, building the documentation and packaging the software. See [security reporting](SECURITY.md) and [release notes](CHANGELOG.md).

Original code is licensed under [Apache 2.0](LICENSE). Original documentation is licensed under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See [third-party notices](THIRD_PARTY.md) for exclusions and provenance.
