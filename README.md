<a id="certhead-assessing-privacy-and-risk-in-trustworthy-ai"></a>

# CertHead · Joint privacy and risk certification for trustworthy AI

CertHead assesses whether **one prediction model or decision rule** meets requirements for privacy, risk and cost together. The open-source Python package supports private prediction with a fixed feature extractor and the assessment of a rule for consulting a second source of evidence.

A document review service uses a language model to decide whether a passage supports a claim. For example, a report that 120 people completed a study supports the claim that more than 100 completed it. Readers receive the judgment and the passage so they can check the evidence.

If the first site loses access to the passage, a **call** to a second site may recover a copy. Every call incurs a charge. If the service called only for missing passages, the call would disclose which passage the first site lacked. CertHead 2.2.0 evaluates a rule that sometimes calls even when the passage is available.

[Certificate guide](https://mohitkumarrostock.github.io/CertHead/guide.html) · [Python example](#reproducible-assessment-in-python) · [Hugging Face demonstrations](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Intervention kit · 2.2.0](https://mohitkumarrostock.github.io/CertHead/evaluate.html) · [Releases](docs/releases.md)

<a id="how-does-the-framework-apply-to-language-model-services"></a>

## Illustration with a language-model service

### Recorded judgments

A quantized [DeBERTa-v3-small classifier](https://huggingface.co/Xenova/nli-deberta-v3-small/tree/6bc2a55c7c0f7e2bc68de60bb248e523e2612abb) judged whether a passage implied a statement. The [archived study](research/12.26/ATTRIBUTION.txt) used 2,147 validation pairs from the [Stanford Natural Language Inference corpus](https://aclanthology.org/D15-1075/) (SNLI). Pairs with at least half the distinct words of the statement in the passage formed the high-overlap group. The classifier made 60 errors in 1,127 low-overlap pairs and 61 in 1,020 high-overlap pairs.

The [worked assessment](docs/language-models.md) treats these two error fractions as fixed probabilities. Both sites store the same judgment. Retrieving the passage cannot correct an error in that judgment. A wrong judgment, an unavailable passage or both count as one failure.

### Assumptions about the service

In each group, each site lacks the passage with probability 12%. Both sites lack it with probability at most 2%. The [service assumptions](docs/language-models.md#assumptions-about-the-service) also constrain how often judgment errors and missing passages occur together. At most 5% of calls may arrive late overall. These conditions and the prices are hypothetical.

For each batch of five requests, the first site reports whether each passage is missing. Each report is truthful with probability 4/5, independently of the others. The service can call the second site for at most one request. The instruction identifies that request or states that no call occurs.

The service switches sites only when the selected report indicates a missing passage and the reply arrives in time. A false report of absence can therefore cause the service to replace an available passage with a missing one.

### Reliability, cost and disclosure

An availability report also provides a forecast of failure at the first site. The rule assigns a forecast of 0.5 to a report of absence and 0 to a report of availability. Under the stated assumptions, the maximum mean squared forecast error is 0.133146, below the limit of 0.20. After the decision, the maximum failure probabilities are 16.4462% overall and 16.1070% among requests without a call. Both are below the 20% limit.

Relative to the first site alone, the minimum expected reduction is **6.887149 failures per 1,000 requests**. One cost unit equals the assigned cost of one failure. At the highest price, additional operating charges absorb 6.878688 units per 1,000 requests. On the same basis, the minimum expected saving is 0.008461 units against the first site and 1.516200 against the second site, each used alone.

The rule must reduce expected cost relative to each site alone, so the table reports the smaller minimum. The service makes about **95.15 calls per 1,000 requests** in expectation. The fee applies to calls and the saving averages over all eligible requests.

| Observer sees | Extra fee per 1,000 calls | Minimum saving per 1,000 requests | Decision |
|---|---:|---:|---|
| Instruction | 0 | +0.008461 | Supported |
| Instruction | 0.088 | +0.000088 | Supported |
| Instruction | 0.089 | −0.000007 | Unresolved |
| Instruction and site used | 0 | +0.008461 | Excluded |

At an extra fee of 0.089, some permitted patterns of missing passages and errors yield a saving and others yield a loss. The fee comparison uses exact fractions before rounding.

The agreement limits the [privacy factor](#effect-of-the-evidence-and-the-observation) to 17/8 for one decision. The protected fact is whether the first site has a particular passage. Disclosing the site used leaves costs unchanged and violates the privacy requirement. Text, logs, timing traces and repeated decisions require separate analysis.

### Purchasing decision

In this example, the buyer expects one million eligible requests in the first year, assigns USD 100 to each failure and pays USD 1,000 for integration. The observer sees only the instruction. The following offers all satisfy the operating requirements under their stated conditions.

| Maximum fraction of late calls | Premium per 1,000 calls (USD) | Minimum expected operating saving (USD) | After integration (USD) |
|---|---:|---:|---:|
| 5.00% | 0 | 846.11 | −153.89 |
| 4.99% | 8 | 1,036.41 | +36.41 |
| 4.99% | 9 | 941.26 | −58.74 |

At 4.99%, one extra dollar per 1,000 calls raises the expected annual cost by about USD 95.15. Only the USD 8 offer leaves a positive minimum after integration. A [purchasing assessment](docs/application.md#illustration-of-a-purchasing-decision) requires evidence about local costs, delays and access at both sites on the same requests. The figures describe a hypothetical purchase. The archived judgments measure classification of supplied text pairs. Evaluating generated answers requires separate evidence.

[Operating cost calculator](https://mohitkumarrostock.github.io/CertHead/intervention/cost.html) · [Purchasing calculator](https://mohitkumarrostock.github.io/CertHead/intervention/purchasing.html) · [Evaluation materials](evaluation/2.2.0/README.md)

## Scientific basis

**Risk** is expected loss. Assigning a loss of one to failure and zero to success makes the risk equal to the probability of failure. In numerical prediction, the loss can be the squared difference between the target and a randomized score.

**Risk of a fitted model and of its alternatives.** A fitted model may miss an accuracy target that another model using the same features can meet. Kumar and Kargaran’s [hierarchy of risk certificates](https://arxiv.org/abs/2611.33333v1) compares the error of a fitted predictor with the best error achievable under a specified restriction on how rapidly predictions can change with the features.

**Private prediction.** A device sends a randomized message that a recipient converts to a score. The message probabilities determine both the disclosure about the input and the contribution of randomization to expected squared error. Kumar and Kargaran [characterized when a summary preserves optimal private prediction risk](https://arxiv.org/abs/2612.17990). Their [task adaptation preprint](https://arxiv.org/abs/2612.36569v1) studies how to select a prediction model from protected records and bound the improvement still attainable within a specified family.

**Intervention under incomplete evidence.** The [subsequent intervention research](docs/research-integrated.md) addresses a fixed rule for accessing a second source. The [release specification](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) gives the assumptions and verification criteria for the distributed software. CertHead 2.2.0 represents errors and missing passages by one joint distribution for each of two groups. Several pairs of distributions may agree with the evidence. A pair qualifies only if it meets every risk and cost requirement across the permitted operating conditions. Separate examples of a low failure rate and a positive saving may concern different pairs.

**Verification.** For each minimum, the [decision record](src/certhead/joint/METHOD.md#decisions-and-witnesses) gives a pair of distributions attaining it and a matching mathematical bound. The verifier checks both with exact fractions and recomputes the privacy factor. Verification establishes what follows from the supplied inputs. The operator remains responsible for their accuracy and for permission to operate.

<a id="scope-of-the-assessment"></a>
<a id="what-can-i-assess"></a>

## Scope of the software

| Decision | Evidence and scope | Guide |
|---|---|---|
| Population risk | Independent training and assessment samples from the same population support bounds on that population’s risk. | [Scientific foundations](docs/foundations.md) |
| Risk on fixed records | One sample can supply noisy counts for fitting and assessment. With a separate holdout, the risk describes the holdout alone. | [Sample and holdout functions](docs/api.md#population-and-fixed-pool-comparisons) |
| Further training on a fixed pool | A uniform sample without replacement provides evidence about the improvement still possible across the pool. | [Fixed-pool comparison](docs/foundations.md#further-training-on-a-fixed-pool) |
| Scheduled prediction | A single model must satisfy two privacy and seven performance requirements in the same evaluation. | [Nine requirements](docs/certificates.md) |
| Intervention | The assessment covers a fixed call rule, the specified observer and the distributions consistent with the evidence. | [Mathematical model](docs/joint.md) |

<a id="get-started"></a>
<a id="installation-and-first-assessment"></a>
<a id="a-first-example-with-python"></a>

## Reproducible assessment in Python

[CertHead 2.2.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) requires Python 3.10 or later and has no third-party runtime dependencies. The [PyPI distribution](https://pypi.org/project/certhead-ai/2.2.0/) is `certhead-ai`. The import name is `certhead`. The commands assume a fresh virtual environment.

```sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
```

The package includes **synthetic examples** with different inputs from the language-model study. Each site lacks a record with probability 1/8. The evidence limits how often both sites lack the same record in each group. The agreement specifies the observer’s information, the privacy limit and the charges.

```python
from certhead import joint

for name, agreement in (("tighter", "terms"), ("separate", "terms"), ("tighter", "supplier")):
    case = joint.example(name)
    terms = joint.example(agreement)
    record = joint.issue(case, terms)
    receipt = joint.verify(case, terms, record)
    print(name, agreement, receipt["verified"], receipt["status"], receipt["factor"])
```

<a id="why-do-the-three-results-differ"></a>

### Effect of the evidence and the observation

| Maximum probability of joint absence in each group | Observer sees | Privacy factor | Decision |
|---|---|---:|---|
| 1/51 | Instruction | 17/8 | `supported` |
| 1/48 | Instruction | 17/8 | `unresolved` |
| 1/51 | Instruction and site used | No finite bound | `excluded` |

The **privacy factor** compares batches differing only in the availability of one record at the first site. For the instruction alone, the probability of each observable event in either batch is at most 17/8 times its probability in the other. Under the overall limit of 5% late calls, delays can prevent every switch in one rare batch while permitting a switch in a neighboring batch. Observing the site used then reveals an event with zero probability in one batch and positive probability in the other.

When privacy holds, `supported` means that every compatible pair of group distributions meets all risk and cost requirements. The result is `unresolved` if only some pairs qualify and `excluded` if none qualify. A privacy violation also excludes the rule. All three records verify, and all three receipts report `operating_permission=False`.

The [2.2.0 assessment archive](https://mohitkumarrostock.github.io/CertHead/intervention/CertHead-2.2.0-Assessment.zip) includes `check_language.py` for the four language-model cases and `check_commercial.py` for the purchasing calculations. The [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluate.html) provides the checksum and instructions. These checks use aggregate counts. Recomputing the underlying classifier scores requires the separate [model and data sources](research/12.26/ATTRIBUTION.txt).

[Command-line example](docs/joint.md#reproducible-calculation) · [Input specification](src/certhead/joint/METHOD.md) · [Installation checks](RELEASE.md) · [Distribution checksums](release/2.2.0/SHA256SUMS)

<a id="how-certhead-works"></a>
<a id="how-a-fixed-encoder-fits-into-the-system"></a>
<a id="private-prediction-with-a-fixed-encoder"></a>
<a id="how-does-certhead-assess-a-prediction-model"></a>

## Private prediction and model selection

An **encoder** converts an input into numerical features. A **prediction head** uses those features to estimate an outcome. With the encoder fixed, CertHead can compare heads using noisy statistics for the regions of a public decision tree. The [mathematical foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html) explain how the software bounds risk for a fitted head and for the best head in its comparison family.

For scheduled prediction, a trusted process adds noise to summaries of disjoint sets of records. This limits disclosure about one record. A separate mechanism randomizes one message about a new input. Under the [stated assumptions](docs/privacy.md), the [seven performance bounds](docs/certificates.md) hold simultaneously across all fitted candidates and up to five scheduled evaluations with probability at least 96%. This probability concerns the screening and evaluation noise on fixed records. The guarantee applies to scheduled prediction only.

[Classification tutorial](docs/tutorial.md) · [Numerical prediction](docs/quickstart.md) · [Data preparation](docs/own-data.md) · [Python API](docs/api.md) · [Monitoring and renewal](docs/operations.md)

<a id="when-can-nine-passes-still-leave-a-question-open"></a>
<a id="why-averages-need-context"></a>
<a id="what-can-average-recall-and-workload-conceal"></a>
<a id="interpretation-of-operational-evidence"></a>
<a id="can-a-team-handle-the-predicted-workload"></a>

## Illustration of review capacity

In a [synthetic example](docs/assurance.md), a team can review 28 cases per batch of 100. The expected workload is 27.16 reviews. With the specified mix of inputs and independent referral decisions, the probability of receiving at least 29 referrals is 33.17%. The team can therefore expect to exceed capacity in about one batch in three.

<a id="explore-three-applications"></a>
<a id="classification-regression-and-model-selection"></a>
<a id="illustrations-and-reproducible-evidence"></a>
<a id="illustrations-with-recorded-data"></a>

## Evidence from recorded observations

A [historical wind simulation](docs/wind.md) used ENGIE La Haute Borne turbine measurements. A model qualified at each of five assessments. The simulated service withheld 36 predictions over nine days after authorization expired.

A [retrospective prototype study](docs/evidence.md#retrospective-assessment-of-model-selection) applied additional criteria to the same 258,392 evaluation records. It required evidence for individual wind speed ranges and a bound on the probability of exceeding review capacity. Under those requirements, the prototype would have withheld predictions in all five periods.

The installed package includes the original simulation evidence. The following commands verify it and write a local report to an unused filename.

```sh
python -m certhead verify
python -m certhead report --out wind.html
```

[Selection notebook](notebooks/01-verify-wind.ipynb) · [Classification notebook](notebooks/02-private-head.ipynb) · [Renewal notebook](notebooks/03-monitor-renew.ipynb) · [Evidence and limitations](docs/evidence.md)

<a id="test-a-claim-independently"></a>
<a id="evaluation-and-attribution"></a>
<a id="how-to-check-or-cite-the-work"></a>

## Independent evaluation and citation

The [evaluation guide](docs/participate.md) distinguishes an independent mathematical derivation, a software replay and a study of an operating service. A reproducible report identifies the date, software version, inputs and checks performed. A replay with supplied counts establishes a different result from running the classifier on the source texts.

The [2.2.0 intervention register](https://mohitkumarrostock.github.io/CertHead/intervention-results.html) and the [2.1.0 prediction register](https://mohitkumarrostock.github.io/CertHead/dashboard.html) record the two assessments separately. The [external evaluation form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) covers the 2.1.0 prediction protocol. Suspected privacy or certification faults require [private reporting](SECURITY.md).

The [citation guide](docs/citation.md) and [BibTeX entries](CITATION.bib) identify the scientific papers, software releases and research studies separately. Mohit Kumar’s original software is available under [Apache 2.0](LICENSE). Original documentation is available under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). The [source and attribution record](THIRD_PARTY.md) identifies third-party material and its terms.

[Contributions](CONTRIBUTING.md) · [Public discussions](https://github.com/MohitKumarRostock/CertHead/discussions) · [Software versions and compatibility](CHANGELOG.md)
