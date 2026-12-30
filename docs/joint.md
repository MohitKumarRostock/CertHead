---
title: Joint assessment of privacy, risk and cost
description: CertHead assesses whether a rule for retrieving missing evidence limits disclosure, controls failures and reduces expected cost under incomplete evidence about two sites.
---

<a id="joint-privacy-and-risk-certification-under-uncertain-dependence"></a>
<a id="when-does-asking-for-help-improve-an-ai-decision"></a>

# Joint assessment of privacy, risk and cost

A language-model service judges whether a passage supports a statement. Suppose the service needs the passage before it can return the judgment. A second site may supply a passage that the first site lacks. Both sites store the same judgment, so retrieving a passage cannot correct an error in that judgment.

A **call** to the second site incurs a charge and may reveal that the first site lacks the passage. The rule for making a call and using the response defines the **intervention**. CertHead 2.2.0 assesses whether this rule limits disclosure, controls the probability of failure and costs less on average than each site used alone.

The [introductory example](guide.md) illustrates how the overlap between missing records affects the value of a call. When this overlap is uncertain, several distributions of errors and missing passages may fit the evidence. The same rule can meet the performance requirements under some distributions and fail under others.

<a id="how-does-the-service-decide-when-to-call"></a>

## Decision rule for consulting a second source

For each request, the first site sends a randomized report. A positive report indicates that the passage is missing. A negative report indicates that it is available. The report is correct with probability 4/5. Each request uses independent randomness.

Under the five-request rule, the service selects at most one request for a call. For a given request, let *j* count the positive reports among the other four. When the given request has a positive report, its probability of selection is *a*<sub>j</sub>. A negative report gives one quarter of that probability.

| Other positive reports, *j* | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Selection probability, *a*<sub>j</sub> | 781/2560 | 499/2560 | 376/2560 | 304/2560 | 256/2560 |

The five possible selections are mutually exclusive. Their probabilities sum to 1/2 when at least one report is positive and to 781/2048 otherwise. The remaining probability corresponds to making no call.

The service **switches** to the second site if the selected request has a positive report and the response arrives on time. It then uses the second site even if that site lacks the passage. In every other case the service retains the first site’s result. A call still incurs a charge when the service retains the original result.

### One call per block of ten

The second schedule divides a block of ten consecutive requests into two halves of five. The same selection probabilities apply within each half, with one exception. When all five reports in a half are negative, each request in that half has selection probability 1/10. Each half now accounts for probability 1/2. A single draw selects exactly one request in the block.

These [two schedules](research/12.26/CertHead-Phase-12.25.pdf#page=3) impose different capacity constraints. Under the five-request rule, the expected number of calls per request is at most 1/10. The second schedule guarantees one call per aligned block of ten. A moving window of ten requests can cross a block boundary and contain two calls.

<a id="which-fact-does-the-privacy-guarantee-protect"></a>

## Privacy of the decision to contact a second site

The protected fact is whether the first site has the passage for one request. Two batches are **neighbors** when they differ only in that fact. The observer may see the instruction identifying the selected request or indicating that no call occurs. Another observer may also see the reports or learn which site supplied the result.

For a specified observation, the **privacy factor** is the smallest number *B* ≥ 1 for which every observable event has probability in one batch at most *B* times its probability in the other. The inequality must hold for every neighboring pair in both directions. A finite factor gives pure differential privacy with parameter ln *B* for that observation.

### The instruction alone

For the five-request rule, the other four reports have the same distribution in both batches. Conditional on those reports, the probability of calling the affected request averages over its two possible reports.

| Passage at the first site | Probability of selecting the affected request |
|---|---|
| Missing | (4/5) × *a*<sub>j</sub> + (1/5) × *a*<sub>j</sub>/4 = 17*a*<sub>j</sub>/20 |
| Available | (1/5) × *a*<sub>j</sub> + (4/5) × *a*<sub>j</sub>/4 = 2*a*<sub>j</sub>/5 |

The ratio is **17/8** for every value of *j*, so averaging over the other reports preserves it. For another request, changing the affected report moves the selection probability between adjacent table entries, with the same multiplier for its own report. The largest ratio is 781/499. The probability of making no call is either 1/2 or 1267/2048, giving a ratio at most 1267/1024. Both bounds are below 17/8.

The instructions are mutually exclusive. Summing their probabilities extends the inequality to every observable event. Selection of the affected request attains the bound, so the exact factor is 17/8.

For ten requests, the exception for five negative reports changes this calculation. [Enumerating the instructions](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/recipient.py#L68-L132) gives an exact factor of **160000/75337**. The largest ratio occurs when the other four passages in the affected half are all missing. Both schedules meet a ceiling of 17/8.

### Additional observations

Seeing all reports and the instruction gives a factor of 4. For the affected request, a positive report has probability 4/5 when the passage is missing and 1/5 when it is present. The remaining reports and the subsequent selection add no further disclosure conditional on that report.

Observing which site the service used reveals whether a switch occurred. A limit of 5% late calls overall allows delays to concentrate on rare batches. In the synthetic example below, the probability that all five passages are missing at the first site is (1/8)⁵. Delaying every call in these batches uses less than 0.01% of all calls.

A switch can then be impossible when all five passages are missing and possible when only four are missing. This event has zero probability in one batch and positive probability in its neighbor. **No finite privacy factor** covers that observation under the overall delay limit.

The [privacy analysis](privacy.md#disclosure-when-a-service-consults-a-second-source) applies to one decision and the specified observer. Passage text, timing traces, logs, repeated decisions and the evidence files require separate protection.

<a id="evidence-and-protected-observation"></a>
<a id="why-does-it-matter-when-the-two-sites-fail-together"></a>

## Dependence between errors and missing answers

A wrong judgment or a missing passage counts as a failure. Three indicators describe the outcome. Each equals one when its event occurs and zero otherwise.

| Indicator | Event | Probability within a group |
|---|---|---|
| *W* | The shared judgment is wrong. | *e*, which may differ between groups |
| *S* | The first site lacks the passage. | *m* |
| *T* | The second site lacks the passage. | *m* |

The **case file** gives the probabilities above for two groups of requests. It also bounds the pairwise and three-way intersections. Each group has eight possible combinations of *W*, *S* and *T*. Two probability tables, one per group, are **compatible** if each has nonnegative entries summing to one and meets every evidence constraint.

The absence probability *m* is common to both sites and groups. Requests are independent given their groups. The share of requests in the second group ranges from 1/4 to 3/4. The two tables stay fixed as this share varies. Their weighted average describes a randomly chosen request.

### Failures prevented and caused by a switch

The two sites alone fail with probabilities *P* = Pr(*W* = 1 or *S* = 1) and *Q* = Pr(*W* = 1 or *T* = 1), respectively. A switch affects success only when the judgment is correct and exactly one site has the passage.

A report is positive with probability *q* = (1 + 3*m*)/5. The number of positive reports among the other four requests has a binomial distribution with four trials and probability *q*. Averaging *a*<sub>j</sub> over this distribution gives the call probability *a* given a positive report. If all calls arrived on time, a switch would prevent a failure with probability *C* and cause one with probability *H*.

**<i>C</i> = (4<i>a</i>/5) Pr(<i>W</i> = 0, <i>S</i> = 1, <i>T</i> = 0).**

**<i>H</i> = (<i>a</i>/5) Pr(<i>W</i> = 0, <i>S</i> = 0, <i>T</i> = 1).**

The two factors 4/5 and 1/5 correspond to correct and incorrect reports of absence, respectively.

### Effect of delays

The call probability per request is *c* = *qa* + (1 − *q*)*a*/4 for five requests and *c* = 1/10 for ten. If at most a fraction *η* of calls arrive late overall, delays can prevent up to *ηc* corrections per request while leaving all harmful switches timely. The smallest reduction in failure probability is therefore

**Δ = max(0, <i>C</i> − <i>ηc</i>) − <i>H</i>.**

The greatest failure probability after intervention is *F* = *P* − Δ. Under a [different timing assumption](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md#evidence-and-terms), the probability of timely delivery lies between *l* and *u* in every state in which a positive report leads to a call. The smallest reduction is then *lC* − *uH*. An overall delay rate alone cannot establish these conditional limits.

<a id="interpretation-and-limits"></a>
<a id="which-requirements-must-hold-together"></a>

## Requirements for certification

The **agreement file** specifies the observer, the privacy ceiling and the additional charges. The five performance tests concern a request chosen uniformly from the batch.

### Prediction and service reliability

Before any switch, the report determines a score *D* that predicts failure at the first site. The indicator *Y* equals one for a failure at that site and zero otherwise.

| Requirement | Quantity assessed | Limit |
|---|---|---|
| Accuracy of the forecast | Mean squared error E[(*D* − *Y*)²] | At most 0.20 |
| Reliability after intervention | Probability of a wrong or missing answer | Below 0.20 |
| Reliability without a call | Probability of a wrong or missing answer conditional on that request receiving no call | Below 0.20 |

The third test can detect failures that an overall average conceals. A request that receives a call is outside this group even if the service retains the first site’s result.

### Expected cost relative to each site

One unit represents the cost of a failure. A price multiplier *λ* between 0 and 1 scales the site charges. The intervention costs 1/250 per request to operate. The agreement adds *h* per request and *v* per call.

| Procedure | Expected cost per request at the least favorable timing |
|---|---|
| First site alone | *P* + *λ*/100 |
| Second site alone | *Q* + *λ*/50 |
| Intervention | *F* + *λ*/100 + *λc*/50 + 1/250 + *h* + *vc* |

The fourth and fifth tests require strictly positive savings against each site alone. Costs are compared at the same prices, group share and distribution. Subtracting failure rates maximized under different conditions can give an incorrect saving.

The operating charges independent of *λ* total *K* = 1/250 + *h* + *vc*. For fixed tables and group share, the minimum savings over the price range are

**<i>G</i><sub>1</sub> = Δ − <i>K</i> − <i>c</i>/50.**

**<i>G</i><sub>2</sub> = Δ + <i>Q</i> − <i>P</i> − <i>K</i>.**

The saving against the first site decreases with *λ* and reaches its minimum *G*<sub>1</sub> at 1. The saving against the second increases with *λ* and reaches its minimum *G*<sub>2</sub> at 0. Breaking even fails either test. CertHead compares exact fractions before rounding for display.

## Joint feasibility under incomplete evidence

A pair of tables **qualifies** if it satisfies all five requirements at every permitted group share, delay pattern and price. CertHead tests privacy separately. It rejects inconsistent evidence before classifying the rule.

| Privacy requirement | Pairs that qualify | Decision |
|---|---|---|
| Met | All compatible pairs | Supported |
| Met | Some, but fewer than all | Unresolved |
| Met | None | Excluded |
| Violated | Any number | Excluded |

### Universal support and joint feasibility

Each test has a margin, such as 0.20 minus the failure probability. For support, the minimum forecast margin must be nonnegative. The other four minima must be positive. Different tables can attain these minima.

If a minimum fails its test, CertHead checks whether **any single pair of tables** meets all five requirements. An [earlier research example](research/12.26/CertHead-Phase-12.26.pdf#page=7) illustrates the distinction using uncertainty in error counts. Each test held for at least one of 1,521 possible pairs of counts, yet no pair passed all five.

The [version 2.2.0 calculation](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/robust.py#L145-L180) first checks whether any pair meets the forecast limit throughout the operating range. Among those pairs, it maximizes a common lower bound on the four strict margins. A qualifying pair exists exactly when this bound can be positive.

For the overall delay limit, a positive saving against the first site requires *C* − *ηc* > 0. The maximum in Δ then selects *C* − *ηc*. With fixed tables, each margin now equals a constant plus a multiple of the group share. Testing the same pair at both endpoints suffices for feasibility. The separate worst-case calculations retain the full range of shares and the maximum in Δ.

## Illustration with synthetic evidence

The group error rates are 1/20 and 3/50. Each site lacks the passage with probability 1/8. Within each group, the shared error is independent of each site’s absence considered separately. The five-request rule uses scores 1/4 and 1/2 for negative and positive reports. At most 5% of calls may be late overall. The charges *h* and *v* are 1/1000 and 1/160. The privacy ceiling is 17/8.

| Upper limit on joint absence | Observer sees | Minimum saving¹ | Decision |
|---|---|---:|---|
| 1/51 | Instruction | +0.038155 | Supported |
| 1/48 | Instruction | −0.115345 | Unresolved |
| 1/51 | Instruction and supplying site | +0.038155 | Excluded |

¹ Cost units per 1,000 requests relative to the first site. The limit applies in each group.

Relaxing the limit to 1/48 admits some distributions that fail the cost test. The original distributions still qualify. In the last row, all compatible pairs qualify, but disclosing the supplying site violates privacy.

## Illustration with language-model judgments

A quantized DeBERTa-v3-small classifier judged whether a passage implied a statement in 2,147 cases from the Stanford Natural Language Inference corpus (SNLI). The [recorded judgments](language-models.md#recorded-judgments-and-errors) contained 60 errors in 1,127 cases with low word overlap and 61 in 1,020 cases with high overlap. The calculation treats these fractions as fixed group error probabilities.

### Assumptions about the service

In each group, each site lacks the passage with probability 0.12. Both lack it with probability at most 0.02. For either site within a group, the probability of an error and an absence together differs from the product of their probabilities by at most 0.00025. At most 5% of calls may arrive late overall.

The scores are 0 for a negative report and 0.5 for a positive report. The additional charges are 0.0005 per request and 0.005 per call. The permitted privacy factor is 17/8. The following amounts are minimum expected savings in cost units per 1,000 requests.

| Schedule | Observer sees | Against first site | Against second site | Decision |
|---|---|---:|---:|---|
| Up to one call per five | Instruction | +0.008461 | +1.516200 | Supported |
| One call per ten | Instruction | −0.355474 | +1.249314 | Unresolved |
| Up to one call per five | Instruction and site | +0.008461 | +1.516200 | Excluded |
| One call per ten | Instruction and site | −0.355474 | +1.249314 | Excluded |

### Why the schedule changes the decision

Under the five-request rule, the maximum mean squared forecast error is 0.133146. The maximum failure probabilities are 16.4462% overall and 16.1070% among requests without a call. The smallest expected reduction against the first site is 6.887149 failures per 1,000 requests. Operating charges absorb 6.878688 cost units, leaving a minimum saving of 0.008461.

The ten-request schedule raises expected calls per 1,000 requests from 95.147526 to 100. The extra calls follow negative reports and cannot trigger a switch. At the highest price, they cost an additional 0.121312 units. The 5% limit now allows delays to prevent another 0.242624 corrections per 1,000 requests in the worst case. Together these effects reduce the minimum saving against the first site by 0.363936 units.

### When retrieval cannot meet the reliability requirement

The [earlier SciTail study](research/12.26/CertHead-Phase-12.26.pdf#page=10) reported 127 errors in 606 cases and 83 in 394 after a retrospective split by word overlap. Both rates exceed 20%. Every shared judgment error causes a failure regardless of which site is used. The failure probability therefore exceeds 20% at every permitted group share.

A new calculation with version 2.2.0 substitutes these counts for the SNLI counts under the same service assumptions. With five requests and only the instruction visible, privacy holds but the rule is **excluded**. The archived judgments establish no guarantee of future performance or [financial return](application.md).

<a id="how-can-i-reproduce-a-decision"></a>

## Reproducible calculation

The [intervention kit for 2.2.0](evaluate.md) contains the synthetic study, the language-model inputs and their exact reference results. The [intervention register](intervention-results.md) identifies the evidence for each calculation.

The [Python package](https://pypi.org/project/certhead-ai/2.2.0/) requires Python 3.10 or later. The [release archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) includes the distribution files and their checksums. The following commands run in a fresh environment with unused output filenames. They reproduce the first synthetic case and verify the record against the evidence and agreement.

```sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
python -m certhead joint example tighter --out case.json
python -m certhead joint example terms --out terms.json
python -m certhead joint issue case.json terms.json --out record.json
python -m certhead joint verify case.json terms.json record.json --require-supported
```

The second synthetic case uses `separate` in place of `tighter`. The third uses `tighter` with `supplier` in place of `terms`. With `--require-supported`, a verified unresolved or excluded result returns exit code 3. Invalid input returns 2.

### Language-model calculations

The following example uses [`check_cost.py`](https://github.com/MohitKumarRostock/CertHead/blob/c5c9cbdd162869eca9fb6e0b385e0c1605e429a7/evaluation/2.2.0/check_cost.py) from the [evaluation kit](evaluate.md). It runs in the directory containing that file. Only aggregate error counts enter the calculations.

```python
from fractions import Fraction
from certhead import joint
from check_cost import examples, group

_, case, terms = next(row for row in examples() if row[0] == "language")

def assess(data, agreement):
    record = joint.issue(data, agreement)
    result = joint.verify(data, agreement, record)
    savings = [1000 * Fraction(record["minima"][key]["margin"])
               for key in ("primary", "alternative")]
    print(result["status"], result["factor"], result["qualifying"],
          *(f"{float(x):+.6f}" for x in savings))

for schedule in ("expected", "blocks"):
    for observer in ("instruction_only", "instruction_and_supplier"):
        assess(dict(case, schedule=schedule), dict(terms, observer=observer))

scitail = dict(case, groups=[group(127, 606), group(83, 394)])
assess(scitail, terms)
```

### What verification establishes

The [decision record](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md#decisions-and-witnesses) provides a feasible solution and a matching bound for each optimization. The [verifier](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/linear.py#L14-L21) checks both with exact fractions without solving the optimization problems again. It also recomputes the privacy factor. An exclusion can therefore be verified.

The field `verified` confirms the calculation for the supplied inputs. The field `status` gives the decision, and `operating_permission` remains false. The [96% coverage guarantee for scheduled prediction](certificates.md) does not apply to this intervention. Estimating the input constraints from service data requires a separate uncertainty analysis.

[Mathematical foundations](foundations.md) · [Cost calculator](intervention/cost.html) · [Earlier research](research-integrated.md) · [Software versions](releases.md) · [Citation](citation.md)
