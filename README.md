<a id="certhead-assessing-privacy-and-risk-in-trustworthy-ai"></a>

# CertHead · Joint privacy and risk certification for trustworthy AI

CertHead is a mathematical framework and an open-source Python package for assessing whether **the same prediction model or decision rule** meets specified requirements for privacy, risk and cost.

A human reviewer can correct some of a model’s errors. Review requires staff time. If an AI service refers cases only when the model is uncertain, a coordinator who observes a referral can infer that the model was uncertain. The choice of a referral rule therefore affects accuracy, workload and disclosure together.

[How to read a certificate](https://mohitkumarrostock.github.io/CertHead/guide.html) · [Python example](#reproducible-assessment-in-python) · [Interactive examples](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Assessment of a proposed use](docs/application.md) · [Releases](docs/releases.md)

## Scientific basis

A loss measures the consequence of an outcome. **Risk** is its expected value. When failure incurs a loss of one and success a loss of zero, risk equals the failure probability. A privacy bound limits how much a specified change to the input can alter the probability of an event visible to an observer.

**Private prediction.** A device sends a randomized message from which a recipient calculates a score. The same message probabilities determine how much the recipient can infer and how much error randomization introduces. CertHead uses protected summaries to compare prediction models. [The mathematical foundations](docs/foundations.md) relate the prediction results of Kumar and Kargaran to their implementation and distinguish guarantees for fixed records from those for future observations.

**Decisions under incomplete evidence.** A service may consult a second source when a supporting record is missing. Knowing how often each source lacks a record gives only partial information about how often both lack the same record. A pattern of missing records and errors that meets the risk limit may fail the cost limit. The [intervention assessment](docs/joint.md) determines whether all, some or none of the compatible distributions meet all performance requirements together. It also checks what an observer can learn from the decision.

**Verification.** The decision record includes exact numerical evidence for the calculated bounds. A [verifier](src/certhead/joint/METHOD.md#decisions-and-witnesses) checks those bounds against the inputs without repeating the optimization. Verification can therefore confirm that the rule qualifies, that the evidence leaves the decision unresolved or that the rule fails a requirement.

## Illustration with a language-model service

The [worked example](https://mohitkumarrostock.github.io/CertHead/language-models.html) uses 2,147 [recorded judgments](research/12.26/ATTRIBUTION.txt) from a quantized DeBERTa-v3-small classifier on the Stanford Natural Language Inference validation set. Each judgment states whether a passage implies a statement. In the hypothetical service, an answer requires both the judgment and its supporting passage. A second site can supply a passage missing at the first site. Both sites use the same judgment, so a change of site cannot correct a model error.

The service processes five requests at a time and may contact the second site for at most one of them. The instruction identifies the selected request or indicates that the service selected none. The protected fact is whether the first site has the passage for one request. The study uses assumed rates of missing passages and delays, together with illustrative prices.

One cost unit represents the assigned cost of one failed request. The rule must cost less on average than either site used alone.

| Conditions of the assessment | Result |
| --- | --- |
| The observer sees only the instruction. | **Supported.** At the assumed prices, the smallest expected saving is approximately 0.008461 units per 1,000 requests. The privacy and risk requirements also hold. |
| The fee increases by 0.089 units per 1,000 contacts with the second site. | **Unresolved.** Some patterns of missing records and errors still yield a saving. Others yield a loss. |
| The original prices apply, but the observer also learns which site supplied the answer. | **Excluded.** The rule fails the privacy requirement even though the cost comparison remains unchanged. |

The result identifies two decisions for a service operator. Limiting which actions an observer sees can determine whether the service meets the privacy requirement. The supplier’s fee and the cost of integration determine whether a reduction in failures is worth purchasing.

At one million eligible requests and an illustrative cost of $100 per failure, the smallest expected saving at the original prices is about $846. A $1,000 integration charge would exceed that amount. The [purchasing calculation](docs/application.md#illustration-of-a-purchasing-decision) shows how a buyer can assess an offer before a trial. Actual returns, privacy of generated text and decisions between models that generate different answers require separate evidence.

<a id="scope-of-the-assessment"></a>

<a id="what-can-i-assess"></a>

## Scope of the software

| Assessment | Purpose | Documentation |
| --- | --- | --- |
| Prediction | Select a model subject to constraints on privacy, error, improvement over a reference model, cost and review workload. | [Classification example](docs/tutorial.md) |
| Intervention | Evaluate a rule for consulting a second source when access to evidence is uncertain. | [Mathematical model and examples](docs/joint.md) |
| Verification | Determine whether the recorded conclusion follows from the evidence and stated requirements. | [Evaluation kit](https://mohitkumarrostock.github.io/CertHead/evaluate.html) |

<a id="get-started"></a>

<a id="installation-and-first-assessment"></a>

<a id="a-first-example-with-python"></a>

## Reproducible assessment in Python

[CertHead v2.2.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) requires Python 3.10 or later. It runs without third-party dependencies. The [package on PyPI](https://pypi.org/project/certhead-ai/2.2.0/) is called `certhead-ai`. Python code imports it as `certhead`. The commands below assume a fresh virtual environment.

~~~sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
~~~

The following example uses synthetic evidence. Each site lacks an answer with probability 1/8. The evidence specifies an upper limit on the probability that both sites lack the same answer. This limit matters because the second site can recover an answer only if it has one available.

The service can contact the second site at most once per batch of five requests. Such a contact is called a **call**. The decision depends on randomized reports of whether the first site has each answer. At most 5% of calls may arrive late overall. An incorrect or missing answer counts as a failure.

The `case` object describes the available evidence. The `terms` object specifies the observer’s information, the privacy limit and the additional charges. The function `issue` computes a decision record, and `verify` checks it against both inputs.

~~~python
from certhead import joint

for name, agreement in (("tighter", "terms"), ("separate", "terms"), ("tighter", "supplier")):
    case = joint.example(name)
    terms = joint.example(agreement)
    record = joint.issue(case, terms)
    receipt = joint.verify(case, terms, record)
    print(name, agreement, receipt["verified"], receipt["status"], receipt["factor"])
~~~

<a id="why-do-the-three-results-differ"></a>

### Effect of the evidence and the observation

| What changes? | What the observer sees | Privacy factor | Decision |
| --- | --- | --- | --- |
| Both sites lack the answer on at most 1 in 51 requests in each group | Which request receives a call, or that none does | 17/8 | `supported` |
| The limit rises to 1 in 48 | The same instruction | 17/8 | `unresolved` |
| The limit returns to 1 in 51 | The instruction and which site supplied the answer | No finite bound | `excluded` |

The first two cases differ only in the limit on simultaneous absence. Raising the limit from 1/51 to 1/48 allows the two sites to lack the same answer more often. The evidence then permits a pattern in which the intervention costs too much. The third case isolates the effect of disclosing the source of the answer.

The **privacy factor** compares two batches that differ only in whether the first site has one answer. A factor of 17/8 means that any event the observer can see is at most 2.125 times as likely in either batch as in the other. In the third case, an allowed pattern of delays makes an event possible in one batch and impossible in the other. No finite factor can cover that difference.

The guarantee concerns one decision. It excludes answer text, repeated observations, logs and evidence files. Verification succeeds in all three cases because each conclusion follows from the inputs. The field `operating_permission=false` records that authorization remains the operator’s responsibility.

[Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html) · [Command-line example](docs/joint.md) · [Input format and mathematical specification](src/certhead/joint/METHOD.md) · [Check an installation](RELEASE.md) · [Distribution checksums](release/2.2.0/SHA256SUMS)

<a id="how-certhead-works"></a>
<a id="how-a-fixed-encoder-fits-into-the-system"></a>

<a id="private-prediction-with-a-fixed-encoder"></a>

<a id="how-does-certhead-assess-a-prediction-model"></a>

## Private prediction and model selection

An **encoder** converts an input such as a sentence into numbers called features. A small model called a **prediction head** uses these numbers to predict a category or a value within a specified range. The encoder, data preparation, features and interval boundaries are chosen independently of the protected records.

CertHead checks [nine requirements](docs/certificates.md) together. Two concern privacy. During development, a trusted system adds random noise to summary statistics to limit the effect of replacing one record. During prediction, the device sends a randomized message to limit what the recipient can infer about one input.

The other seven requirements cover performance, including prediction error, cost and demand for human review. Under the [stated assumptions](docs/privacy.md), all seven bounds hold together with probability at least 96% for the fixed evaluation records. The probability concerns the noise added during screening and evaluation. The guarantee does not extend to future predictions or to the intervention assessment.

[Classification tutorial](docs/tutorial.md) · [Predicting a number](docs/quickstart.md) · [Preparing inputs](docs/own-data.md) · [Python API](docs/api.md) · [Monitoring and renewal](docs/operations.md)

<a id="when-can-nine-passes-still-leave-a-question-open"></a>
<a id="why-averages-need-context"></a>
<a id="what-can-average-recall-and-workload-conceal"></a>

<a id="interpretation-of-operational-evidence"></a>

<a id="can-a-team-handle-the-predicted-workload"></a>

## Illustration of review capacity

A bound on average workload leaves open how often a team will exceed its capacity. In a [synthetic example](docs/assurance.md), a team can review 28 cases per batch of 100. The expected number of referrals is 27.16. Under the specified mix of inputs and independent referral decisions, the probability of receiving at least 29 referrals is 33.17%. Planning for the average alone would leave the team short of capacity in about one batch in three.

<a id="how-does-the-framework-apply-to-language-model-services"></a>
<a id="explore-three-applications"></a>
<a id="classification-regression-and-model-selection"></a>

<a id="illustrations-and-reproducible-evidence"></a>

<a id="illustrations-with-recorded-data"></a>

## Evidence from recorded observations

**Language models.** The [study assumptions](docs/joint.md) specify the limits on missing records and delays. The [cost comparison](https://mohitkumarrostock.github.io/CertHead/intervention/cost.html) shows how the minimum saving changes with the fees per request and per call. The [reproducible example](docs/language-models.md) explains why a saving can coexist with a failure of privacy.

**Wind power.** A [simulation](docs/wind.md) combined historical turbine measurements with delays in learning the actual power output. A model qualified at each of five assessments. The simulated service withheld 36 predictions over nine days because permission to predict had expired.

A [retrospective prototype study](docs/evidence.md#retrospective-assessment-of-model-selection) applied additional requirements to 258,392 evaluation records. It required evidence of performance within each wind speed range and sufficient review capacity for individual batches. The prototype would have withheld predictions in all five periods. The example illustrates the consequences of setting operational requirements beyond the nine standard checks.

The following commands check the original simulation evidence in the installed package and write a local report. The filename must be unused.

~~~sh
python -m certhead verify
python -m certhead report --out wind.html
~~~

[Selection notebook](notebooks/01-verify-wind.ipynb) · [Classification notebook](notebooks/02-private-head.ipynb) · [Renewal notebook](notebooks/03-monitor-renew.ipynb) · [Evidence and limitations](docs/evidence.md)

<a id="test-a-claim-independently"></a>

<a id="evaluation-and-attribution"></a>

<a id="how-to-check-or-cite-the-work"></a>

## Independent evaluation and citation

The [evaluation guide](docs/participate.md) describes how to repeat a calculation, check a proof or plan a study. The [external evaluation form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) covers the v2.1.0 prediction protocol. Suspected privacy or certification faults require [private reporting](SECURITY.md).

The [paper by Mohit Kumar and Somayeh Kargaran](https://arxiv.org/abs/2612.36569v1) explains how to adapt a model to a new task while protecting information about the inputs. The [software and research references](docs/citation.md) identify the implementations, extensions and empirical studies separately.

Original software is available under [Apache 2.0](LICENSE). Original documentation is available under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). The [source and attribution record](THIRD_PARTY.md) identifies third-party material and its terms.

[Contributions](CONTRIBUTING.md) · [Public discussions](https://github.com/MohitKumarRostock/CertHead/discussions) · [Software versions and compatibility](CHANGELOG.md)
