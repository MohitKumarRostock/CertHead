<a id="certhead-assessing-privacy-and-risk-in-trustworthy-ai"></a>

# CertHead · Joint privacy and risk certification for trustworthy AI

CertHead is an open-source framework for assessing whether an AI system can make a useful decision while limiting what that decision reveals. It addresses two practical questions. **Which prediction model meets the requirements? When is it worth asking a second source for help?**

A **certificate** states which decision was assessed, what an observer can see and which outcomes count as errors. It records the evidence, assumptions and result so another team can check the calculation.

[How to read a certificate](https://mohitkumarrostock.github.io/CertHead/guide.html) · [Interactive examples](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Assess a proposed use](docs/application.md) · [All releases](docs/releases.md)

## Scientific basis

A service may reduce errors by asking for help. Yet a call can reveal that a record is missing. **Joint certification** evaluates disclosure and risk for the same rule. If evidence is incomplete, the assessment considers the different ways in which errors and missing records could occur together. A rule can meet every requirement in all of these cases, in only some of them or in none.

## Illustration with a language-model service

A language model judged whether a passage supported a statement. Two sites could return the same judgment, but either might lack the supporting record. A second site could fill a gap. It could not correct a mistake in the shared judgment.

The [worked example](https://mohitkumarrostock.github.io/CertHead/language-models.html) combines **2,147 recorded judgments** with assumptions about missing records, delays and costs. The rule can request help once for a group of five requests or skip the call.

| What changes? | What the certificate shows |
| --- | --- |
| The observer sees only the call instruction. | The rule meets the requirements under every allowed condition at the assumed prices. |
| The fee rises by 0.089 units per 1,000 calls. | Some allowed conditions still yield a saving. Others do not. |
| The original prices apply, but the observer also learns which site supplied the answer. | The cost result is unchanged. The rule fails the privacy requirement. |

One unit is the cost assigned to one failed request. The initial minimum saving is just 0.008461 units per 1,000 requests. A team considering a second source therefore needs local estimates of fees, delays and how often the same records are missing at both sites. The example establishes neither a return on investment nor the privacy of generated text.

<a id="scope-of-the-assessment"></a>

## What can I assess?

| Question | What CertHead checks | Starting point |
| --- | --- | --- |
| Which model should make a prediction? | How often the model makes errors, how much review it needs and how it protects records and individual messages | [First classification example](docs/tutorial.md) |
| When should a service ask for help? | Whether a second source can reduce cost while keeping failures and disclosure within limits | [Three decisions explained](docs/joint.md) |
| Can I reproduce a result? | Whether the evidence and the stated requirements lead to the recorded conclusion | [Evaluation kit](https://mohitkumarrostock.github.io/CertHead/evaluate.html) |

<a id="get-started"></a>

<a id="installation-and-first-assessment"></a>

## A first example with Python

[CertHead v2.2.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) requires Python 3.10 or later. It runs without third-party dependencies. The [package on PyPI](https://pypi.org/project/certhead-ai/2.2.0/) is called `certhead-ai`. Python code imports it as `certhead`. The commands below assume a fresh virtual environment.

~~~sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
~~~

This separate example uses synthetic evidence. Suppose two sites hold copies of the same answer. Each site lacks the answer on one request in eight. If the sites usually lack the **same** answers, the second site can fill very few gaps. A service therefore needs evidence about how often both sites lack the answer together.

In the example below, the service handles five requests at a time. It uses a randomized signal for each request to decide whether to contact the second site. It can make at most one call. Up to 5% of calls may arrive late overall. An incorrect or missing answer counts as a failure.

**Reading the code.** The case describes what is known about the two sites. The agreement specifies what an observer sees and what the service must achieve. `issue` calculates a decision. `verify` checks the record against both inputs. The three pairs of names select built-in examples with synthetic data.

~~~python
from certhead import joint

for name, agreement in (("tighter", "terms"), ("separate", "terms"), ("tighter", "supplier")):
    case = joint.example(name)
    terms = joint.example(agreement)
    record = joint.issue(case, terms)
    receipt = joint.verify(case, terms, record)
    print(name, agreement, receipt["verified"], receipt["status"], receipt["factor"])
~~~

### Why do the three results differ?

| What changes? | What the observer sees | Privacy factor | Decision |
| --- | --- | --- | --- |
| Both sites lack the answer on at most 1 in 51 requests in each group | Which request receives a call, or that none does | 17/8 | `supported` |
| The limit rises to 1 in 48 | The same instruction | 17/8 | `unresolved` |
| The limit returns to 1 in 51 | The instruction and which site supplied the answer | No finite bound | `excluded` |

The same rule applies in all three cases. In the first, the evidence supports the rule under every permitted condition. In the second, the evidence allows both success and failure. In the third, the rule still meets the performance requirements, but the extra information can reveal a protected fact.

The **privacy factor** compares two batches that differ only in whether the first site has one answer. A factor of 17/8 means that any event the observer can see is at most 2.125 times as likely in either batch as in the other. In the third case, an allowed pattern of delays makes an event possible in one batch and impossible in the other. No finite factor can cover that difference.

This comparison covers one decision. It gives no protection for text, repeated observations, logs or evidence files. All three records verify. All return `operating_permission=false`. The operator is responsible for deciding whether a system may run.

[Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html) · [Command-line example](docs/joint.md) · [Input format and mathematical specification](src/certhead/joint/METHOD.md) · [Check an installation](RELEASE.md) · [Distribution checksums](release/2.2.0/SHA256SUMS)

<a id="how-certhead-works"></a>
<a id="how-a-fixed-encoder-fits-into-the-system"></a>

<a id="private-prediction-with-a-fixed-encoder"></a>

## How does CertHead assess a prediction model?

An **encoder** converts an input such as a sentence into numbers called features. A small model called a **prediction head** uses these numbers to predict a category or a value within a specified range. The encoder, data preparation, features and interval boundaries are chosen independently of the protected records.

CertHead checks [nine requirements](docs/certificates.md) together. Two concern privacy. During development, a trusted system adds random noise to summary statistics to limit the effect of replacing one record. During prediction, the device sends a randomized message to limit what the recipient can infer about one input.

The other seven requirements cover performance, including prediction error, cost and demand for human review. Under the [stated assumptions](docs/privacy.md), all seven bounds hold together with probability at least 96% for the fixed evaluation records. The probability concerns the noise added during screening and evaluation. It gives no accuracy rate for future predictions or confidence level for the example above.

[Classification tutorial](docs/tutorial.md) · [Predicting a number](docs/quickstart.md) · [Preparing inputs](docs/own-data.md) · [Python API](docs/api.md) · [Monitoring and renewal](docs/operations.md)

<a id="when-can-nine-passes-still-leave-a-question-open"></a>
<a id="why-averages-need-context"></a>
<a id="what-can-average-recall-and-workload-conceal"></a>

<a id="interpretation-of-operational-evidence"></a>

## Can a team handle the predicted workload?

A team can review 28 cases in a batch of 100. In a [synthetic example](docs/assurance.md), the average is 27.16. Even so, the chance of receiving at least 29 cases is 33.17% for the stated mix of inputs and independent random choices. Planning for the average alone would leave the team short of capacity in about one batch in three.

<a id="how-does-the-framework-apply-to-language-model-services"></a>
<a id="explore-three-applications"></a>
<a id="classification-regression-and-model-selection"></a>

<a id="illustrations-and-reproducible-evidence"></a>

## Illustrations with recorded data

**Language models.** The [study assumptions](docs/joint.md) specify the limits on missing records and delays. The [cost comparison](https://mohitkumarrostock.github.io/CertHead/intervention/cost.html) shows how the minimum saving changes with the fees per request and per call. The [reproducible example](docs/language-models.md) explains why a saving can coexist with a failure of privacy.

**Wind power.** A [simulation](docs/wind.md) combined historical turbine measurements with delays in learning the actual power output. A model qualified at each of five assessments. The simulation still withheld 36 predictions over nine days because permission to predict had expired. The following commands check the evidence and write a local report. The filename must be unused.

~~~sh
python -m certhead verify
python -m certhead report --out wind.html
~~~

[Selection notebook](notebooks/01-verify-wind.ipynb) · [Classification notebook](notebooks/02-private-head.ipynb) · [Renewal notebook](notebooks/03-monitor-renew.ipynb) · [Evidence and limitations](docs/evidence.md)

<a id="test-a-claim-independently"></a>

<a id="evaluation-and-attribution"></a>

## How to check or cite the work

The [evaluation guide](docs/participate.md) describes how to repeat a calculation, check a proof or plan a study. The [external evaluation form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) covers the v2.1.0 prediction protocol. Suspected privacy or certification faults require [private reporting](SECURITY.md).

The [paper by Mohit Kumar and Somayeh Kargaran](https://arxiv.org/abs/2612.36569v1) explains how to adapt a model to a new task while protecting information about the inputs. The [software and research references](docs/citation.md) identify the implementations, extensions and empirical studies separately.

Original software is available under [Apache 2.0](LICENSE). Original documentation is available under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). The [source and attribution record](THIRD_PARTY.md) identifies third-party material and its terms.

[Contributions](CONTRIBUTING.md) · [Public discussions](https://github.com/MohitKumarRostock/CertHead/discussions) · [Software versions and compatibility](CHANGELOG.md)
