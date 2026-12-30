# CertHead — Risk and Privacy Certificates for Trustworthy AI

CertHead studies whether an AI service can limit what a message reveals about an input, handle a required share of cases automatically and control the error rate among those cases. A certificate identifies the service, the population, the observations available to each recipient and the assumptions on which the guarantee depends.

## Joint privacy and risk under uncertain dependence

[GitHub release](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) · [PyPI](https://pypi.org/project/certhead-ai/2.2.0/) · [Reconstruct the v2.2.0 distribution](release/2.2.0/) · [Package guide](PACKAGE.md) · [Release notes](release/2.2.0/notes.md)

**CertHead v2.2.0** adds a separate offline assessment to the fixed-encoder tools. Suppose two procedures can supply the same underlying answer. A randomized report of primary absence can trigger a call to the alternative. Substitution is possible only if the report is positive and the call is timely. The comparison asks whether this fixed rule meets the risk limits, costs less than either procedure used alone and respects what a specified recipient may learn.

In a synthetic example each procedure is unavailable with probability 1/8. Knowing the two rates leaves open how often both procedures are unavailable. The following calculation changes one assumption at a time.

In a new Python environment, install the distribution with `python -m pip install certhead-ai==2.2.0`. The distribution uses the import name `certhead`. Keep existing installations and their privacy ledgers separate.

The following example compares three agreements.

```python
from certhead import joint

for name, observer in (("tighter", "terms"), ("separate", "terms"), ("tighter", "supplier")):
    case = joint.example(name)
    terms = joint.example(observer)
    record = joint.issue(case, terms)
    receipt = joint.verify(case, terms, record)
    print(name, observer, receipt["verified"], receipt["status"], receipt["factor"])
```

| Joint absence cap in each group | Visible information | Status | Likelihood ratio bound |
| --- | --- | --- | --- |
| 1/51 | Instruction | `supported` | 17/8 |
| 1/48 | Instruction | `unresolved` | 17/8 |
| 1/51 | Instruction and supplier | `excluded` | No finite bound under the pooled delay assumption |

All three records verify. The first supports the rule for every compatible distribution. The second admits both qualifying and failing distributions. The third fails the privacy requirement. Only the first has `robust_supported=true`. Every receipt has `operating_permission=false`.

For a file-based assessment, use `python -m certhead joint --help`. Keep the original case and terms separately from the resulting record. The installed `certhead/joint/METHOD.md` defines the two-group model, timing assumptions and exact input format. The privacy bound applies to one change in primary absence within one decision. Text, repeated disclosures and additional observations require separate analysis. The assessment does not protect its input files.

The existing nine requirements concern prediction heads on fixed evaluation records. Their statistical coverage does not extend to the intervention example. The optional language-model comparison uses a separate research environment and stored judgments.

## Earlier software and research

**CertHead v2.1.0** evaluates prediction models for binary classification and bounded regression. A fixed encoder converts each input into numerical features. A task-specific model, called a *prediction head*, uses these features to predict a target. The software bounds the model’s expected squared error on a fixed set of labeled records.

A prediction head qualifies only if it meets seven performance requirements and two privacy requirements in the same evaluation. Central differential privacy protects individual records during screening, training and evaluation. Local differential privacy limits what a recipient can infer about an input from one authorized randomized message under a fixed model.

**[Integrated research candidate 0.1.0rc3](research/12.26/)** assesses private prediction and intervention under limits on risk, call capacity and cost. A language-model illustration shows when complementary access to evidence helps and when the same rule fails. The project has checked the calculations internally. Independent technical evaluation remains open.

[Volunteer for a review](docs/integrated-evaluation.md) · [Review package](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/research/12.26/CertHead-Phase-12.26-Review.zip) · [Qualification study](research/12.26/CertHead-Phase-12.26.pdf) · [Interactive illustration](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-Demonstration.html) · [Offline software](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/research/12.26/CertHead-Phase-12.25-RC3.zip) · [Earlier candidate RC2](https://mohitkumarrostock.github.io/CertHead/research/12.19/)

**[Research Release 12.5, Revision 1](https://mohitkumarrostock.github.io/CertHead/research/12.5/)** derives two exact risk bounds for a fixed population with known groups, a randomized review instruction and imperfect reference judgments. The first determines when the evidence excludes every permitted rule. The second determines when one rule meets the requirements under every compatible assignment of true labels. Assessing a fixed service for future use requires separate evidence.

[Report, research kit and proposed pilot](research/12.5/README.md) · [Original Phase 12.0 study](https://mohitkumarrostock.github.io/CertHead/language-services/)

[Scientific foundations](docs/foundations.md) · [Nine certificates](docs/certificates.md) · [Scope and limitations](docs/limitations.md) · [Documentation](https://mohitkumarrostock.github.io/CertHead/) · [PyPI v2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) · [Scientific paper](https://arxiv.org/abs/2612.36569v1)

[PDF manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) · [Single-page HTML manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.html)

## Scientific basis

The [research by Mohit Kumar and Somayeh Kargaran](https://arxiv.org/abs/2612.36569v1) studies privacy-preserving task adaptation. The [scientific foundations](docs/foundations.md) explain the sampling assumptions and identify which results the software implements.

<a id="how-certhead-works"></a>

## Training, assessment and authorization of a prediction head

The encoder, feature and decision rules are specified independently of the protected records. The software supports up to five scheduled evaluations, including the first. Each uses a separate set of labeled records.

1. **Screening and training.** Screening assesses whether a candidate could reduce prediction risk by the required amount relative to a reference model. If training can proceed, CertHead adds noise to summary statistics from a separate training set. It uses these statistics to fit candidate prediction heads.
2. **Evaluation.** CertHead evaluates the fixed candidates on a separate set of labeled records. One candidate must satisfy all nine requirements. CertHead computes that candidate’s seven performance bounds on the same records.
3. **Inference.** The input and its features stay on the device. The prediction head assigns an index to the input. The device uses *randomized response* to send the assigned index or an alternative. The recipient converts this message into a prediction score and uses the score to decide whether to request human review.
4. **Monitoring.** The service checks the model’s authorization and the input’s remaining privacy allowance for every request. When all labels for a scheduled evaluation are available within the prescribed time window, the application can initiate the evaluation. If authorization expires before the next decision, the service withholds predictions.

![A fixed encoder processes the input locally. The receiver obtains one randomized message. A reviewer can separately verify the evaluation results.](docs/flow.svg)

The [architecture](docs/architecture.md) shows where each computation runs. The [Python API](docs/api.md) documents the corresponding functions. The [monitoring guide](docs/operations.md) explains when authorization expires and which conditions allow renewal.

## Requirements for private prediction

A certificate states a mathematical guarantee under specified assumptions. For regression, CertHead clips the target to the specified range and rescales it to [0, 1]. A normalized score of at least 0.5 triggers review. To compute recall and the false positive rate, CertHead treats a regression target at or above the midpoint of its range as a positive case.

The privacy parameter ε limits the change in output probabilities. The additive allowance δ is zero for both mechanisms. For each permitted comparison of records or inputs, the probability of any output event can increase by at most a factor of exp(ε).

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

<a id="how-a-fixed-encoder-fits-into-the-system"></a>

## Choice of encoder

CertHead is **model-agnostic** in the sense that different encoder architectures can supply the features. The encoder, preprocessing and choice of feature must be fixed independently of the protected records. The scheduled evaluation divides the selected feature into two to four intervals. The [encoder guide](docs/own-data.md#choose-an-encoder) covers numeric features, local functions and pretrained models.

CertHead supports research and supervised *shadow evaluation*, in which the model runs alongside the existing process without influencing operational decisions. The guarantees do not cover the encoder’s original training, a person’s entire history of linked records, subgroup fairness, end-to-end security or the safety of autonomous decisions.

<a id="get-started"></a>

<a id="how-does-the-framework-apply-to-language-model-services"></a>

## Illustration with language-model services

A service can retain the request and its answer locally while sending a randomized review instruction to a coordinator. The [research assessment](https://github.com/MohitKumarRostock/CertHead/tree/main/research/language-services) limits the information disclosed by that instruction and by the assessment decision. It examines the expected fraction of requests sent for review and the probability of failure among those left without review.

For a specified distribution of simulated requests, one assessment approved a service that retrieved publication dates and citations. Two assessments withheld approval for a service that retrieved procedure sections. These examples illustrate decisions about fixed services. The results provide no authorization for deployment.

<a id="when-can-nine-passes-still-leave-a-question-open"></a>

<a id="why-averages-need-context"></a>

<a id="what-can-average-recall-and-workload-conceal"></a>

## Interpretation of recall and expected workload

Overall recall can conceal differences between subgroups. The expected workload alone cannot establish how often the number of requests will exceed review capacity.

In a synthetic inspection example, 4,000 defective parts fell in the upper feature interval and 200 in the lower interval. Expected recall was **84.44%** across all 4,200 defective parts. In the lower interval, the model flagged only **11.93%** of the defective parts in expectation.

In a separate batch of 100 parts, 20 fell in the upper interval and 80 in the lower interval. The expected number of reviews was **27.16**. A team with 28 slots still had a **33.17% probability** of receiving at least 29 review requests.

The [worked examples](docs/assurance.md) give the probabilities and calculations for both cases. In separate tests, the project team checked whether a prototype detected encoder changes and record reuse, and whether a suspension persisted after a restart. The [evaluation results](docs/evidence.md) distinguish these internal, AI-assisted experiments from the nine guarantees in CertHead v2.1.0.

## Reproduce the v2.1.0 prediction examples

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

<a id="classification-regression-and-model-selection"></a>

## Illustrations of the framework

The [interactive demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) presents the nine requirements and their assumptions. The [language-service demonstration](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) illustrates how the mix of requests changes the expected review workload. The notebooks below use synthetic data or historical measurements to illustrate individual decisions.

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

## Cite the software and the research separately

**Software** · Mohit Kumar. *CertHead: Joint privacy and risk certification for trustworthy AI systems*, version 2.2.0. [Citation file](CITATION.cff) · [BibTeX](CITATION.bib)

**Earlier software** · Mohit Kumar (2026). *CertHead: Private prediction and risk certificates for fixed encoders*, version 2.1.0. Zenodo. [DOI 10.5281/zenodo.25585259](https://doi.org/10.5281/zenodo.25585259) · [v2.1.0 citation](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/CITATION.cff)

**Scientific framework** · Mohit Kumar and Somayeh Kargaran (2026). [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). [DOI](https://doi.org/10.48550/arXiv.2612.36569) · [Reference experiments](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc)

CertHead extends this research with scheduled evaluations on fixed datasets and controls on when a model can issue predictions. See [how to cite a result](docs/citation.md).

**CertHead project (2026).** [*Qualification of joint privacy and risk assessments under incomplete evidence*](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26.pdf). Phase 12.26. [Joint certification for decision services](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25.pdf) · [Research software 0.1.0rc3](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.26) · [Citation metadata](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/CITATION.cff)

**CertHead project (2026).** [*Joint privacy and risk certification for trustworthy AI. Necessary conditions for private intervention and verification of a consolidated research implementation*](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19.pdf). Phase 12.19, public evaluation in Phase 12.20. [Research software 0.1.0rc2](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.19) · [Citation metadata](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.19/CITATION.cff)

**CertHead project (2026).** [*Joint Privacy and Risk Certification for Trustworthy AI*](https://mohitkumarrostock.github.io/CertHead/research/12.5/). Research Release 12.5, Revision 1, 29 December 2026. [Research kit](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.5) · [BibTeX](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.5/CITATION.bib) · [Original 12.5 release](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5)

**Language-service research** · CertHead (2026). [*Joint Privacy and Risk Certificates for Trustworthy Language-Model Services*](https://mohitkumarrostock.github.io/CertHead/language-services/). CertHead research series, Phase 12.0. [Research materials and citation](https://github.com/MohitKumarRostock/CertHead/tree/main/research/language-services)

## Development and licensing

Read [the contribution guide](CONTRIBUTING.md) for instructions on running tests, building the documentation and packaging the software. See [security reporting](SECURITY.md) and [release notes](CHANGELOG.md).

Original code is licensed under [Apache 2.0](LICENSE). Original documentation is licensed under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See [third-party notices](THIRD_PARTY.md) for exclusions and provenance.
