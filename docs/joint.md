<a id="joint-privacy-and-risk-certification-under-uncertain-dependence"></a>

# When does asking for help improve an AI decision?

A service can sometimes recover a missing answer by contacting a second site. It can also lose a correct answer by switching to a site that has no answer. Asking for help may itself reveal sensitive information. CertHead v2.2.0 tests whether **one rule** limits disclosure, keeps failures low and costs less than using either site alone.

An improvement in access to evidence can reduce failures even when the model stays fixed. CertHead calls this change an **intervention**. The model studied here assumes that two sources can provide the same underlying answer. If that answer is wrong, both sources would give the same wrong answer when available. A second source can restore access. It cannot correct a shared error.

[First example without code](guide.md) · [Evaluation kit](evaluate.md) · [Compare costs](intervention/cost.html)

## How does the service decide when to call?

In the main example, the service processes five requests together. It can call the second site for one request or skip the call.

1. For each request, the first site signals whether it lacks the answer. The signal is correct with probability 4/5. Otherwise it reports the opposite. The random choices are independent.
2. The service uses these signals to choose whether to call and which request to select. Even a request whose signal indicates an available answer can receive a call.
3. The service uses the second site only when a call arrives in time and the selected signal indicated a missing answer. In that case it uses the second site even if the answer there is missing. All other requests retain the first site’s result.

An incorrect or missing answer counts as a failure. The signal can occasionally be misleading by design. This randomness limits what a call can reveal, but it can also cause an unnecessary switch.

<a id="evidence-and-protected-observation"></a>

## Why does it matter when the two sites fail together?

The **case file** describes two groups of requests. For each group it gives the error probability and a common rate of missing answers at the two sites. It also limits how often the following three events overlap.

- The underlying answer is incorrect.
- The first site lacks the answer.
- The second site lacks the answer.

Different patterns of overlap can fit the same evidence. Each pattern assigns probabilities to every combination of the three events in each group. The technical term for one such pair of probability tables is a **compatible distribution**.

Requests are independent once their group memberships are specified. The proportion from the second group can vary from one quarter to three quarters. To pass, the same pair of tables must satisfy the requirements at every permitted proportion.

## Which fact does the privacy guarantee protect?

The **agreement file** describes what an observer sees, the largest permitted privacy factor and the added charges. In the first example, the observer sees only which request receives a call, or that the service skipped the call.

Consider two batches that differ only in whether the first site has the answer to one request. For every event visible to the observer, its probability in either batch must be at most 17/8 times its probability in the other. The test covers every pattern of delay allowed by the agreement. The factor 17/8 corresponds to a pure differential privacy parameter of ln(17/8) for this single decision.

The guarantee covers the stated observation. Answer text, repeated decisions, logs and the input files need separate analysis.

<a id="reproducible-calculation"></a>

## How can I reproduce a decision?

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

The output answers three different questions.

| Field | What it tells you |
| --- | --- |
| `verified=true` | The calculation agrees with the two supplied inputs. The check cannot establish whether the inputs are accurate or where they came from. |
| `status=supported` | The rule meets the requirements under all conditions allowed by these inputs. |
| `operating_permission=false` | The calculation grants no permission to use the rule in a service. |

## Illustration with synthetic evidence

Each site lacks the answer with probability 1/8. Within each group, whether a site lacks an answer is independent of whether the underlying answer is wrong. This holds for each site separately. It still leaves uncertainty about whether **both** sites lack the answer together. At most 5% of calls may be late overall.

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

**Supported.** With the limit at 1/51, all permitted patterns of overlap meet the risk and cost requirements. Compared with the first site alone, the smallest expected saving is about 0.03815 failure units per 1,000 requests. One unit is the cost assigned to one failure.

**Unresolved.** Raising the limit to 1/48 allows enough overlap for the rule to fail in some cases. It still passes in others. The minimum saving against the first site falls to about −0.11535 units per 1,000 requests. A negative saving means an increase in cost.

**Excluded.** Restoring the limit to 1/51 restores the original performance result. But now the observer also knows which site supplied the answer. A permitted pattern of delays can prevent a switch in one batch and allow it in the other. An observable event can then have positive probability in one batch and zero probability in the other. No finite privacy factor suffices.

<a id="interpretation-and-limits"></a>

## Which requirements must hold together?

| Requirement | Test |
| --- | --- |
| Predicting failure at the first site | The mean squared difference between the predicted probability of failure and the actual failure indicator must be at most 1/5. The indicator is one for failure and zero otherwise. |
| Avoiding failure after the decision | The probability of a wrong or missing answer across all requests must be strictly below 1/5. |
| Protecting requests that receive no call | Among these requests, the failure probability must also be strictly below 1/5. |
| Reducing cost | The rule must cost strictly less on average than each site used alone for every allowed price multiplier. Breaking even fails this test. |
| Limiting disclosure | The privacy factor must stay within the limit in the agreement. |

All three examples verify. With `--require-supported`, an unresolved or excluded result returns exit code 3. Invalid input returns 2. Inconsistent evidence cannot support a decision. The [mathematical specification](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) gives the exact costs, file format, timing assumptions and proof checks.

The [nine checks for a prediction model](certificates.md) address a different question. Their statistical guarantee does not apply to this intervention.

## Illustration with language-model judgments

The [language-model example](language-models.md) follows one rule from the evidence to its privacy and cost conclusions. A language model judged whether a passage supported a statement. The study used 2,147 recorded judgments on the [Stanford Natural Language Inference corpus](https://aclanthology.org/D15-1075/). The two groups differed in how many words the passage and statement shared. The model made 60 errors in 1,127 cases in one group and 61 in 1,020 in the other.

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

The table shows the comparison with the first site. A rule must also cost less than the second site used alone. The software tests both comparisons before rounding the amounts for display. The small positive saving can disappear with [additional charges](application.md). These results concern a rule for requesting help under hypothetical conditions. They give no guarantee about generated text or actual financial returns.

[Software and study versions](releases.md) · [Earlier intervention study](research-integrated.md) · [Citation and reuse](citation.md)
