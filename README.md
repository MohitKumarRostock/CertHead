# CertHead · Joint privacy and risk certification for trustworthy AI

CertHead assesses whether a prediction or an intervention meets specified requirements for privacy, risk and cost. Each certificate identifies the protected input, what a recipient can observe, the population covered by the assessment and the assumptions needed for the conclusion.

A service may call a second procedure when the first cannot supply an answer. A call can reduce failures and still reveal a protected fact. CertHead evaluates both questions for the same rule. When the evidence admits conflicting conclusions, the assessment identifies the uncertainty.

[Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html) · [Interactive examples](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Application assessment](docs/application.md) · [Software and research releases](docs/releases.md)

[Evaluation kit for researchers and service teams](https://mohitkumarrostock.github.io/CertHead/evaluate.html) · [Interactive cost comparison](https://mohitkumarrostock.github.io/CertHead/intervention/cost.html)

## Scope of the assessment

| Decision | Evidence | Result |
| --- | --- | --- |
| Does a prediction model qualify? | A fixed encoder, a reference model, disjoint records and a privacy budget | [Seven performance bounds and two privacy guarantees](docs/certificates.md) for the specified evaluation |
| Does a rule for seeking assistance qualify? | Bounds on the dependence between errors and missing answers, timing assumptions, costs and a description of the recipient's observation | [A joint assessment](docs/joint.md) of privacy, prediction loss, failures and savings for a fixed rule |
| Can the decision be reproduced? | The original inputs, the agreement and the resulting record | [Verification](RELEASE.md) of the calculation under the stated assumptions |

A verified record can explain why a rule fails. Approval for operational use requires separate evidence and authorization.

<a id="get-started"></a>

## Installation and first assessment

[CertHead v2.2.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) runs on Python 3.10 or later without third-party runtime dependencies. The [PyPI distribution](https://pypi.org/project/certhead-ai/2.2.0/) is `certhead-ai`. The Python import is `certhead`. The following commands assume a fresh virtual environment.

~~~sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
~~~

The following example uses synthetic evidence. Two procedures can supply the same underlying answer. Each lacks that answer with probability 1/8. A randomized report of primary absence guides the decision to call the alternative. The procedure may make at most one call among five positions. At most 5% of calls may be late in aggregate. A wrong or missing answer counts as a failure.

~~~python
from certhead import joint

for name, agreement in (("tighter", "terms"), ("separate", "terms"), ("tighter", "supplier")):
    case = joint.example(name)
    terms = joint.example(agreement)
    record = joint.issue(case, terms)
    receipt = joint.verify(case, terms, record)
    print(name, agreement, receipt["verified"], receipt["status"], receipt["factor"])
~~~

| Maximum probability that both answers are absent in each group | Recipient observes | Largest probability ratio | Decision |
| --- | --- | --- | --- |
| 1/51 | Call instruction | 17/8 | `supported` |
| 1/48 | Call instruction | 17/8 | `unresolved` |
| 1/51 | Instruction and identity of the supplier | No finite bound | `excluded` |

In the first case, every compatible distribution meets the performance requirements. In the second, the higher limit on simultaneous absence admits both passing and failing distributions. In the third, disclosing the supplier allows an event that is possible for one input and impossible for a neighboring input. The cost and risk calculations are the same as in the first case.

The privacy comparison changes one primary absence indicator in one decision. For either ordering of two neighboring inputs, the probability of any observed event under the first input cannot exceed the stated factor times its probability under the second. It does not cover answer text, logs, repeated observations or the evidence files. All three records verify and all three return `operating_permission=false`.

[Command-line example](docs/joint.md) · [Input format and mathematical specification](src/certhead/joint/METHOD.md) · [Distribution checksums](release/2.2.0/SHA256SUMS)

<a id="how-certhead-works"></a>
<a id="how-a-fixed-encoder-fits-into-the-system"></a>

## Private prediction with a fixed encoder

An encoder converts an input into numerical features. A task-specific model, called a *prediction head*, uses these features for binary classification or bounded regression. The evaluation plan specifies the encoder, preprocessing, feature and interval boundaries independently of the protected records.

A trusted process adds noise to the statistics used for screening, training and evaluation. Central differential privacy limits the effect of replacing one record. At inference, a device sends a randomized index. Local differential privacy limits what the recipient can learn from that message under a fixed model. For either mechanism, the privacy parameter ε bounds the change in the probability of each output event by a factor of exp(ε) under its permitted input change. The additive allowance is zero.

A model must meet all nine requirements in the same evaluation. For the fixed evaluation sets, the seven performance bounds hold simultaneously with probability at least 96% over the noise in the released screening and evaluation statistics, under the [specified conditions](docs/privacy.md). This probability does not describe accuracy on future inputs or confidence in the intervention example.

[Classification tutorial](docs/tutorial.md) · [Bounded regression](docs/quickstart.md) · [Encoder requirements](docs/own-data.md) · [Python API](docs/api.md) · [Monitoring and renewal](docs/operations.md)

<a id="when-can-nine-passes-still-leave-a-question-open"></a>
<a id="why-averages-need-context"></a>
<a id="what-can-average-recall-and-workload-conceal"></a>

## Interpretation of operational evidence

The expected number of reviews can be below capacity even when excess demand is frequent. In a [synthetic batch of 100 cases](docs/assurance.md), the expected number is 27.16. A team with 28 slots still faces a 33.17% probability of receiving at least 29 requests under the stated input mix and independent randomization. Staffing decisions therefore require evidence about the distribution of demand.

<a id="how-does-the-framework-apply-to-language-model-services"></a>
<a id="explore-three-applications"></a>
<a id="classification-regression-and-model-selection"></a>

## Illustrations and reproducible evidence

**Language-model judgments.** An illustration uses 2,147 archived judgments of whether a passage supports a statement. Under [specified assumptions on availability, dependence, delay and cost](docs/joint.md), the five-position intervention qualifies when the recipient sees only the instruction. Revealing the supplier changes the decision to exclusion. The comparison uses recorded judgments and assumed service conditions. It measures neither live service performance nor financial return.

**Model selection.** A [retrospective wind power study](docs/wind.md) uses historical turbine measurements and simulated delays in receiving labels. A model met all nine requirements in each of five evaluations. The service withheld 36 predictions during a nine-day gap in authorization. The following commands verify the published evidence and create a local report at an unused path.

~~~sh
python -m certhead verify
python -m certhead report --out wind.html
~~~

[Selection notebook](notebooks/01-verify-wind.ipynb) · [Classification notebook](notebooks/02-private-head.ipynb) · [Renewal notebook](notebooks/03-monitor-renew.ipynb) · [Evidence and limitations](docs/evidence.md)

<a id="test-a-claim-independently"></a>

## Evaluation and attribution

The [evaluation guide](docs/participate.md) distinguishes reproducing a result, checking a mathematical claim and testing a proposed application. The [external evaluation form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) covers the v2.1.0 prediction protocol. Suspected privacy or certification faults require [private reporting](SECURITY.md).

The [paper by Mohit Kumar and Somayeh Kargaran](https://arxiv.org/abs/2612.36569v1) develops the mathematical framework for private task adaptation. The [software and research references](docs/citation.md) identify the implementations, extensions and empirical studies separately.

Original software is available under [Apache 2.0](LICENSE). Original documentation is available under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). The [source and attribution record](THIRD_PARTY.md) identifies third-party material and its terms.

[Contributions](CONTRIBUTING.md) · [Public discussions](https://github.com/MohitKumarRostock/CertHead/discussions) · [Release history](CHANGELOG.md)
