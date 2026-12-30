<a id="joint-privacy-and-risk-certification-under-uncertain-dependence"></a>

<a id="when-does-asking-for-help-improve-an-ai-decision"></a>

# Joint assessment of privacy, risk and cost

An **intervention** changes how a service responds to a request. CertHead v2.2.0 evaluates an intervention in which a service that normally relies on one site can consult a second site. Both sites use the same underlying answer. They may differ in whether they can supply it. Consulting the second site can restore access to an answer, but it cannot correct an error common to both sites.

The decision to consult the second site can itself disclose information. If the service contacts that site only when an answer is unavailable, anyone who observes the contact learns that the first site lacks the answer. The assessment examines whether a randomized decision rule can limit this disclosure, keep the probability of failure below a specified threshold and reduce the expected cost relative to using either site alone.

[First example without code](guide.md) · [Evaluation kit](evaluate.md) · [Compare costs](intervention/cost.html)

<a id="how-does-the-service-decide-when-to-call"></a>

## Decision rule for consulting a second source

A **call** is a request for an answer from the second site. In this example, the service processes five requests together. It can make at most one call for the group of five.

1. For each request, the first site sends a randomized signal to the service. A positive signal reports that the answer is missing. A negative signal reports that it is available. The signal is correct with probability 4/5. The random choices are independent.
2. The service uses the five signals to select a request or skip the call. For each request, the [selection probability](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/worksheet.md#request-population-and-selection-rule) depends on its own signal and the number of other positive signals. With the other four signals fixed, a positive signal makes selection four times as likely as a negative signal.
3. The service switches to the second site if the response arrives in time and the signal indicated that the first site lacked the answer. The switch applies even if the second site cannot supply the answer. All other requests retain the first site’s result.

An incorrect or missing answer counts as a failure. Randomization limits what the observer can infer from a call. An inaccurate signal can also cause the service to replace an available answer with a missing one.

<a id="evidence-and-protected-observation"></a>

<a id="why-does-it-matter-when-the-two-sites-fail-together"></a>

## Dependence between errors and missing answers

The software receives two files. The first, the **case file**, describes the evidence for two groups of requests. For each group it gives the error probability and a common rate of missing answers at the two sites. It also limits how often the following three events overlap.

- The underlying answer is incorrect.
- The first site lacks the answer.
- The second site lacks the answer.

Different patterns of overlap can fit the same evidence. Each pattern assigns probabilities to every combination of the three events in each group. Together, two such tables, one for each group, define a **compatible distribution** if they satisfy all the evidence constraints.

Requests are independent once their group memberships are specified. The proportion from the second group can vary from one quarter to three quarters. To pass, the same pair of tables must satisfy the requirements at every permitted proportion.

<a id="which-fact-does-the-privacy-guarantee-protect"></a>

## Privacy of the decision to contact a second site

The second input, the **agreement file**, describes what an observer sees, the largest permitted privacy factor and the added charges. The privacy factor bounds the ratio of the probabilities of any observable event in two batches that differ only in whether the first site has the answer to one request. The bound applies in both directions.

**The service sees the signals.** For the affected request, the probability of a positive signal is 4/5 if the answer is missing and 1/5 if it is available. The ratio is 4. The other four signals have the same distribution in both batches.

**The observer sees only the instruction.** The instruction identifies one request or indicates that no call occurs. Suppose that, for given signals from the other four requests, a positive signal leads to selection with probability *p*. A negative signal then leads to selection with probability *p*/4. Averaging over the two signals gives the selection probabilities for the affected request.

| Availability at the first site | Probability of selecting the affected request |
| --- | --- |
| Missing | (4/5) × *p* + (1/5) × *p*/4 = 17*p*/20 |
| Available | (1/5) × *p* + (4/5) × *p*/4 = 2*p*/5 |

The ratio is **17/8** for every configuration of the other signals, so averaging over them gives the same ratio. Selecting another request or skipping the call gives a smaller ratio, as the [full derivation](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/solution.md#privacy-of-the-selection-instruction) shows. The pure differential privacy parameter for this one instruction is therefore ln(17/8).

**The observer also sees which site the service used.** A switch requires a timely response. Under the [overall limit on delays](privacy.md#disclosure-when-a-service-consults-a-second-source) in the examples below, an allowed pattern of delays can prevent every switch for one batch while permitting a switch for the other. No finite privacy factor then covers this observation.

The guarantee covers the stated observation. Answer text, repeated decisions, logs and the input files need separate analysis.

<a id="interpretation-and-limits"></a>

<a id="which-requirements-must-hold-together"></a>

## Requirements for certification

Risk measures expected loss. Here the model predicts the probability of failure at the first site, and the assessment measures the accuracy of this prediction as well as the frequency of actual failures under the rule. One cost unit represents the cost of one failure. The comparison includes charges for using the sites and operating the intervention.

| Requirement | Test |
| --- | --- |
| Predicting failure at the first site | The mean squared difference between the predicted probability of failure and the actual failure indicator must be at most 1/5. The indicator is one for failure and zero otherwise. |
| Avoiding failure after the decision | The probability of a wrong or missing answer across all requests must be strictly below 1/5. |
| Failure among requests without a call | Among these requests, the failure probability must also be strictly below 1/5. |
| Reducing cost | The rule must cost strictly less on average than each site used alone for every allowed price multiplier. Breaking even fails this test. |
| Limiting disclosure | The privacy factor must stay within the limit in the agreement. |

CertHead checks whether each compatible distribution meets **all** the risk and cost requirements together. A distribution that meets the risk limit and a different one that yields a saving cannot by themselves establish [joint feasibility](foundations.md#dependence-between-failures-at-two-sources).

When privacy holds, the result is **supported** if all compatible distributions qualify, **unresolved** if some qualify and others do not, and **excluded** if none qualify. A failure of privacy also excludes the rule. The software rejects inconsistent evidence before classifying the rule.

<a id="reproducible-calculation"></a>

<a id="how-can-i-reproduce-a-decision"></a>

## Reproducible calculation

The [GitHub release](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) and [PyPI](https://pypi.org/project/certhead-ai/2.2.0/) provide the Python package. The [build guide and checksums](https://github.com/MohitKumarRostock/CertHead/tree/v2.2.0/release/2.2.0) identify the files and explain how to rebuild them.

The commands below use Python 3.10 or later in a fresh virtual environment. The three output filenames must be unused. The first two commands install the software and show its version. The next two create the example evidence and requirements. The final pair calculates the decision and checks it against both input files.

```sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
python -m certhead joint example tighter --out case.json
python -m certhead joint example terms --out terms.json
python -m certhead joint issue case.json terms.json --out record.json
python -m certhead joint verify case.json terms.json record.json --require-supported
```

For offline installation, the first command becomes `python -m pip install --no-index --no-deps certhead_ai-2.2.0-py3-none-any.whl` in the directory containing the verified package file.

The output distinguishes verification, support for the intervention and permission to operate.

| Field | Interpretation |
| --- | --- |
| `verified=true` | The calculation agrees with the two supplied inputs. The check cannot establish whether the inputs are accurate or where they came from. |
| `status=supported` | The rule meets the requirements under all conditions allowed by these inputs. |
| `operating_permission=false` | The calculation grants no permission to use the rule in a service. |

## Illustration with synthetic evidence

The probability of an error in the underlying answer is 1/20 in the first group and 3/50 in the second. Each site lacks the answer with probability 1/8. Within each group, whether a site lacks an answer is independent of whether the underlying answer is wrong. This holds for each site separately. It still leaves uncertainty about whether **both** sites lack the answer together. At most 5% of calls may be late overall.

The code below changes one assumption at a time. The names `tighter` and `separate` select two limits on how often both sites lack the answer. The agreements `terms` and `supplier` differ in what the observer sees.

```python
from certhead import joint

for data, agreement in [("tighter", "terms"), ("separate", "terms"), ("tighter", "supplier")]:
    case = joint.example(data)
    terms = joint.example(agreement)
    record = joint.issue(case, terms)
    receipt = joint.verify(case, terms, record)
    print(data, agreement, receipt["verified"], receipt["status"], receipt["factor"])
```

| Maximum probability that both sites lack the answer in each group | Observer sees | Privacy factor | Decision |
| --- | --- | --- | --- |
| 1/51 | Call instruction | 17/8 | Supported |
| 1/48 | Call instruction | 17/8 | Unresolved |
| 1/51 | Instruction and source of the answer | No finite bound | Excluded |

**Supported.** With the limit at 1/51, all permitted patterns of overlap meet the risk and cost requirements. Compared with the first site alone, the smallest expected saving is about 0.03815 failure units per 1,000 requests.

**Unresolved.** Raising the limit to 1/48 allows enough overlap for the rule to fail in some cases. It still passes in others. The minimum saving against the first site falls to about −0.11535 units per 1,000 requests. A negative saving means an increase in cost.

**Excluded.** Restoring the limit to 1/51 restores the original performance result. In this comparison, the observer also learns which site supplied the answer. A permitted pattern of delays can prevent a switch in one batch and allow it in the other. An observable event can then have positive probability in one batch and zero probability in the other. No finite privacy factor suffices.

The verifier confirms all three decisions, including the exclusion. With `--require-supported`, an unresolved or excluded result returns exit code 3. Invalid input returns 2. The [mathematical specification](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) gives the exact costs, file format, timing assumptions and proof checks.

The [nine checks for a prediction model](certificates.md) address a different question. Their statistical guarantee does not apply to this intervention.

## Illustration with language-model judgments

The [language-model example](language-models.md) follows one rule from the evidence to its privacy and cost conclusions. A DeBERTa-v3-small classifier judged whether a passage implied a statement in 2,147 cases from the validation set of the [Stanford Natural Language Inference corpus](https://aclanthology.org/D15-1075/). The model made 60 errors in 1,127 cases with low word overlap and 61 errors in 1,020 cases with high overlap.

The study used those two fractions as fixed error rates. It did not estimate a confidence interval for future requests. The following conditions were **assumed** for the service.

- Each site lacked an answer with probability 3/25. In each group, the probability that both sites lacked it was at most 1/50.
- In each group and for each site, the probability of an error and a missing answer together could differ from the product of their individual probabilities by at most 1/4,000. This limits the absolute covariance of the two indicators.
- At most 5% of calls could be late overall. The additional charges were 1/2,000 failure units per request and 1/200 per call.

| Calls allowed | Observer sees | Minimum saving against the first site per 1,000 requests | Decision |
| --- | --- | --- | --- |
| Up to one per five requests | Instruction | +0.00846 | Supported |
| Exactly one per ten requests | Instruction | −0.35547 | Unresolved |
| Up to one per five requests | Instruction and source | +0.00846 | Excluded |
| Exactly one per ten requests | Instruction and source | −0.35547 | Excluded |

The table shows the comparison with the first site. A rule must also cost less than the second site used alone. The software tests both comparisons before rounding the amounts for display. The small positive saving can disappear with [additional charges](application.md). These conclusions apply to the decision to contact the second site under the assumed conditions. The study establishes neither the privacy of generated text nor a financial return in operation.

[Software and study versions](releases.md) · [Earlier intervention study](research-integrated.md) · [Citation and reuse](citation.md)
