---
title: Joint assessment of privacy, risk and cost
description: CertHead evaluates a rule for retrieving missing evidence. The decision depends on what an observer can see, how often retrieval prevents or causes failures and how much each call costs.
---

<a id="joint-privacy-and-risk-certification-under-uncertain-dependence"></a>
<a id="when-does-asking-for-help-improve-an-ai-decision"></a>

# Joint assessment of privacy, risk and cost

The [CertHead framework](foundations.md) can assess a decision even when several patterns of failures agree with the available evidence. The question is whether one rule meets the privacy, risk and cost requirements across all those patterns.

A [document review service](language-models.md) uses a language model to decide whether a passage supports a claim. The reader needs the passage to check the judgment. The service therefore counts a wrong judgment, a missing passage or both as one **failure**.

The service stores the judgment and the passage at two sites. If the first site loses access to its copy, a request to the second site may recover the passage. Both sites store the same judgment. An error in that judgment persists even when the reader receives the passage.

Each request to the second site is a **call**. It costs money and can reveal that the first site lacks a particular passage. The rule that determines when to call and whether to use the reply defines the **intervention**.

CertHead 2.2.0 evaluates a specified rule. It checks what an observer can infer, how often the service fails and whether the expected cost falls below that of each site used alone. The [introductory example](guide.md) shows why the answer depends on which passages both sites lack.

<a id="how-does-the-service-decide-when-to-call"></a>

## Decision rule for consulting a second source

If calls occurred only for missing passages, an observer could infer that any passage requested from the second site was missing at the first. To limit this disclosure, the first site randomizes its report of availability. For each request, it reports the true status with probability 4/5 and the opposite status with probability 1/5. The random choices are independent across requests.

A **positive report** indicates that a passage is missing. A **negative report** indicates that it is available. These reports concern access to the passage. The model’s judgment concerns the claim in the text.

### Up to one call for five requests

The service uses five reports to select one request or to make no call. For any given request, *j* counts the positive reports among the other four. The selection probability for the given request is *a*<sub>j</sub> after a positive report and *a*<sub>j</sub>/4 after a negative report.

| Other positive reports, *j* | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Selection probability after a positive report, *a*<sub>j</sub> | 781/2560 | 499/2560 | 376/2560 | 304/2560 | 256/2560 |

For example, if only one report is positive, its request has probability 781/2560 of selection. Each of the other four has probability 499/10240. The sum is 1/2, leaving probability 1/2 for no call. The total probability of a call is 1/2 whenever at least one report is positive. With five negative reports, it is 781/2048.

The service pays for every call. It **switches** to the second site only when the selected request has a positive report and the reply arrives on time. In that case, the service uses the second site’s result even if the passage is missing there. In all other cases it retains the first site’s result.

### One call per block of ten

A second schedule divides ten consecutive requests into two groups of five. The same selection probabilities apply within each half, with one exception. If all five reports in a half are negative, each request in that half has selection probability 1/10. Each half now accounts for probability 1/2. One draw selects exactly one request in the block.

The [two schedules](research/12.26/CertHead-Phase-12.25.pdf#page=3) give different capacity guarantees. For batches of five, the service makes at most 0.1 calls per request on average. For fixed blocks of ten, it makes exactly one call in each block. A moving window of ten requests can cross a block boundary and contain two calls.

<a id="which-fact-does-the-privacy-guarantee-protect"></a>

## Privacy of the decision to contact a second site

The protected fact is whether the first site has the passage for one request. Two batches are **neighbors** if they differ only in that fact. The assessment specifies which information reaches the observer. For example, the observer may see only an instruction naming the selected request or indicating that no call occurs.

A **privacy factor** of *B* means that an event visible to the observer is at most *B* times as likely in one batch as in the other. This must hold for every event and every neighboring pair in both directions. CertHead computes the smallest such factor. A finite *B* gives pure differential privacy with parameter ln *B* for that observation.

### The instruction alone

For the five-request rule, the other four reports have the same distribution in both batches. With these reports held fixed, the affected request can be selected after either a positive or a negative report.

| Passage at the first site | Probability of selecting the affected request |
|---|---|
| Missing | (4/5) × *a*<sub>j</sub> + (1/5) × *a*<sub>j</sub>/4 = 17*a*<sub>j</sub>/20 |
| Available | (1/5) × *a*<sub>j</sub> + (4/5) × *a*<sub>j</sub>/4 = 2*a*<sub>j</sub>/5 |

The ratio is **17/8** for every *j*. Averaging over the other four reports preserves this ratio.

For a different request, changing the affected report moves the selection probability between adjacent entries of the table, with the same multiplier for that request’s own report. The largest ratio between adjacent entries is 781/499. The probability of no call is either 1/2 or 1267/2048, so its ratio is at most 1267/1024. Both bounds are below 17/8.

The instructions are mutually exclusive. Adding their probabilities extends the bound to every set of instructions. Selecting the affected request attains the bound, so 17/8 is exact.

For ten requests, the special treatment of five negative reports changes the calculation. [Enumerating the instructions](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/recipient.py#L68-L132) gives the exact factor **160000/75337**. The largest ratio occurs when the other four passages in the affected half are all missing. Both schedules meet a ceiling of 17/8.

### Additional observations

An observer who sees all reports and the instruction has a privacy factor of **4**. For the affected request, a positive report has probability 4/5 when the passage is missing and 1/5 when it is present. Given that report, the other reports and the selection add no further information about the protected fact.

An observer who also learns which site supplied the result can detect a switch. An agreement allowing up to 5% of calls to arrive late overall permits delays to concentrate on rare batches. In the [synthetic example](#illustration-with-synthetic-evidence), the probability that all five passages are missing at the first site is (1/8)⁵. Delaying every call in those batches uses less than 0.01% of all calls.

With those delays, a switch is impossible when all five passages are missing. A switch remains possible in a neighboring batch with four missing passages. The same observable event has zero probability in one batch and positive probability in the other. **No finite privacy factor** can cover that observation under these assumptions.

The [privacy analysis](privacy.md#disclosure-when-a-service-consults-a-second-source) covers one decision and the declared observation. Passage text, logs, timing traces, evidence files and repeated decisions require separate protection.

<a id="evidence-and-protected-observation"></a>
<a id="why-does-it-matter-when-the-two-sites-fail-together"></a>

## Dependence between errors and missing answers

In a collection of 100 passages, each site lacks 12. If the same 12 are missing at both sites, retrieval can recover none. If only two are missing at both, the second site holds ten of the twelve missing at the first. The number of failures a switch can prevent also depends on how often the model judged those ten cases correctly.

Three indicators describe each request. Each equals 1 when the corresponding event occurs and 0 otherwise.

| Indicator | Event | Probability within a group |
|---|---|---|
| *W* | The shared judgment is wrong. | *e*, which may differ between groups |
| *S* | The first site lacks the passage. | *m* |
| *T* | The second site lacks the passage. | *m* |

The **case file** describes two groups of requests. In the language-model example, the groups differ in how many words the claim and passage share. Both sites have the same absence probability *m* in both groups. Requests are independent given their groups.

For each group, the case file fixes *e* and *m* and bounds the probabilities of the events occurring together. A probability table assigns a number to each of the eight combinations of *W*, *S* and *T*. Two tables, one per group, are **compatible** with the evidence if the entries of each are nonnegative, sum to one and satisfy every stated constraint.

For example, the [input specification](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md#evidence-and-terms) allows a bound on how often all three events occur. If *g* is the probability that both sites lack the passage, then *eg* is the probability of all three events under independence of a judgment error and a joint absence. The file can bound the actual probability by specified multiples of *eg*.

The second group’s share of requests can range from 1/4 to 3/4. A single pair of tables stays fixed as this share varies. For a randomly chosen request, each event probability is the weighted average of the two group probabilities.

### Failures prevented and caused by a switch

The first site alone fails with probability *P* = Pr(*W* = 1 or *S* = 1). The second alone fails with probability *Q* = Pr(*W* = 1 or *T* = 1). A switch changes success into failure or failure into success only when the judgment is correct and exactly one site has the passage.

The probability of a positive report is *q* = (4/5)*m* + (1/5)(1 − *m*) = (1 + 3*m*)/5. The number of positive reports among the other four requests has a binomial distribution with four trials and probability *q*. Averaging *a*<sub>j</sub> over this distribution gives the probability *a* of a call given a positive report.

If every reply arrived on time, a switch would prevent a failure with probability *C* and cause a failure with probability *H* per request.

**<i>C</i> = (4<i>a</i>/5) Pr(<i>W</i> = 0, <i>S</i> = 1, <i>T</i> = 0).**

**<i>H</i> = (<i>a</i>/5) Pr(<i>W</i> = 0, <i>S</i> = 0, <i>T</i> = 1).**

The first case requires a correct report of absence, which occurs with probability 4/5. The second requires an incorrect report of absence, which occurs with probability 1/5.

### Effect of delays

The call probability *c* per request is *qa* + (1 − *q*)*a*/4 for the five-request rule and 1/10 for the ten-request rule. If at most a fraction *η* of calls arrive late overall, delays can prevent up to *ηc* corrections per request. The greatest risk occurs when all harmful switches go ahead and delays prevent as many useful switches as permitted. The smallest reduction in failure probability relative to the first site is therefore

**Δ = max(0, <i>C</i> − <i>ηc</i>) − <i>H</i>.**

The greatest failure probability after intervention is *F* = *P* − Δ. A negative Δ means that switching can increase the failure probability.

Under a [different timing assumption](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md#evidence-and-terms), the probability of a timely response lies between *l* and *u* in every situation in which a positive report leads to a call. The smallest reduction is then *lC* − *uH*. An overall limit on delays cannot establish these conditional bounds.

<a id="interpretation-and-limits"></a>
<a id="which-requirements-must-hold-together"></a>

## Requirements for certification

The **agreement file** specifies the observer, the largest permitted privacy factor and the extra charges. CertHead checks privacy and five performance requirements. Each performance measure concerns a request drawn uniformly from the batch.

### Prediction and service reliability

The service uses the availability report to forecast failure at the first site before any switch. The case file assigns a score *D* to each report. The outcome *Y* equals 1 if the first site alone would fail and 0 otherwise.

| Requirement | Quantity assessed | Limit |
|---|---|---|
| Accuracy of the forecast | Mean squared error E[(*D* − *Y*)²] | At most 0.20 |
| Reliability after intervention | Probability of a wrong or missing answer | Below 0.20 |
| Reliability without a call | Probability of a wrong or missing answer among requests that receive no call | Below 0.20 |

The third test can detect failures concealed by the overall average. Its numerator is the probability that a request receives no call and fails at the first site. The denominator is the probability 1 − *c* of receiving no call. A late call still counts as a call even though the service retains the first site’s result.

### Expected cost relative to each site

One cost unit represents the assigned cost of one failure. A price multiplier *λ* between 0 and 1 scales the site charges. Operating the rule costs 1/250 per request. The agreement adds *h* per request and *v* per call.

| Procedure | Expected cost per request at the least favorable timing |
|---|---|
| First site alone | *P* + *λ*/100 |
| Second site alone | *Q* + *λ*/50 |
| Intervention | *F* + *λ*/100 + *λc*/50 + 1/250 + *h* + *vc* |

The fourth and fifth tests require strictly positive savings against each site alone. Each comparison uses the same prices, group share and probability tables for both procedures. Subtracting costs maximized under different conditions can misstate the saving.

The charges independent of *λ* total *K* = 1/250 + *h* + *vc*. For fixed tables and group share, the minimum expected savings over the price range are

**<i>G</i><sub>1</sub> = Δ − <i>K</i> − <i>c</i>/50.**

**<i>G</i><sub>2</sub> = Δ + <i>Q</i> − <i>P</i> − <i>K</i>.**

Against the first site, higher prices increase the cost of calls. The saving reaches its minimum *G*<sub>1</sub> at *λ* = 1. Against the second, the saving increases with *λ* because *c* ≤ 1/10. It reaches its minimum *G*<sub>2</sub> at *λ* = 0. Breaking even fails either test. CertHead compares exact fractions before rounding.

## Joint feasibility under incomplete evidence

A pair of tables **qualifies** if it meets all five performance requirements at every permitted group share, delay pattern and price. CertHead checks privacy separately. If the evidence admits no compatible pair, the input is inconsistent and the program returns no decision.

| Privacy requirement | Pairs that qualify | Decision |
|---|---|---|
| Met | All compatible pairs | Supported |
| Met | Some, but fewer than all | Unresolved |
| Met | None | Excluded |
| Violated | Any number | Excluded |

### Universal support and joint feasibility

A **margin** measures how far a result lies on the acceptable side of a threshold. For example, the overall failure margin is 0.20 − *F*. For the test among uncalled requests, the software multiplies the conditional margin by 1 − *c*. This avoids division and preserves the sign because *c* ≤ 1/10.

For universal support, the smallest forecast margin must be nonnegative and the other four minima must be positive. Different pairs of tables can attain the five minima. A failing minimum gives a counterexample to universal support. Another pair might still meet all five requirements.

An [earlier research example](research/12.26/CertHead-Phase-12.26.pdf#page=7) illustrates why one pair has to pass every test. The evidence allowed 1,521 pairs of error counts. Each test passed for at least one pair. The only pair that met the forecast requirement failed the other four tests. Version 2.2.0 addresses a different source of uncertainty. It fixes the group error rates and allows variation in how errors and absences occur together.

The [version 2.2.0 calculation](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/robust.py#L145-L180) first checks whether any pair satisfies the forecast limit throughout the operating range. Among such pairs, it finds the largest common lower bound on the four strict margins. A qualifying pair exists exactly when that bound is positive.

### Why two group shares suffice for the existence test

Under the overall delay limit, a positive saving against the first site requires *C* − *ηc* > 0. Otherwise Δ ≤ 0 and the operating charges rule out a saving. For a qualifying pair, Δ therefore equals *C* − *ηc* − *H*. With the tables fixed, each margin is then a constant plus a multiple of the second group’s share.

If the same pair passes at shares 1/4 and 3/4, it passes at every intermediate share. The conditional timing model also gives linear dependence on the share. This argument concerns the **existence** of a qualifying pair. The [separate worst-case calculations](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/robust.py#L130-L156) retain the full range of shares and, under the overall delay limit, the maximum in Δ.

## Illustration with synthetic evidence

This constructed example isolates two changes. The first weakens the evidence about passages missing at both sites. The second changes what an observer sees.

The group error rates are 1/20 and 3/50. Each site lacks a passage with probability 1/8. Within each group, the judgment error is independent of each site’s absence considered separately. The five-request rule assigns forecasts of 1/4 and 1/2 to negative and positive reports, respectively. At most 5% of calls may arrive late overall. The charges *h* and *v* are 1/1000 and 1/160. The privacy ceiling is 17/8.

| Upper limit on joint absence in each group | Observer sees | Minimum saving per 1,000 requests against the first site | Decision |
|---|---|---:|---|
| 1/51 | Instruction | +0.038155 | Supported |
| 1/48 | Instruction | −0.115345 | Unresolved |
| 1/51 | Instruction and supplying site | +0.038155 | Excluded |

The savings are in units of the cost of one failure. Raising the joint absence limit to 1/48 admits distributions that fail the cost test. The original distributions still qualify. In the last row all compatible pairs meet the performance requirements, yet disclosing the supplying site violates privacy.

## Illustration with language-model judgments

A quantized DeBERTa-v3-small classifier assessed whether each of 2,147 passages in the Stanford Natural Language Inference (SNLI) validation sample supported its paired statement. The [recorded judgments](language-models.md#recorded-judgments-and-errors) contained 60 errors among 1,127 pairs with low word overlap and 61 among 1,020 pairs with high overlap. The calculation uses these two fractions as fixed group error probabilities.

### Assumptions about the service

The two-site service is hypothetical. In each group, each site lacks the passage with probability 0.12. Both lack it with probability at most 0.02. For each site, the probability of an error and an absence together differs from the product of their probabilities by at most 0.00025. The case file adds no further restriction on the probability that both sites lack the passage and the judgment is wrong.

At most 5% of calls arrive late overall. The rule assigns a forecast of 0 to a negative report and 0.5 to a positive report. The charges are 0.0005 per request and 0.005 per call in addition to the operating and site charges. The privacy ceiling is 17/8.

The table reports **minimum expected savings per 1,000 eligible requests** in units of the cost of one failure. Each savings column compares the intervention with one site used alone.

| Schedule | Observer sees | Against first site | Against second site | Decision |
|---|---|---:|---:|---|
| Up to one call per five | Instruction | +0.008461 | +1.516200 | Supported |
| One call per ten | Instruction | −0.355474 | +1.249314 | Unresolved |
| Up to one call per five | Instruction and site | +0.008461 | +1.516200 | Excluded |
| One call per ten | Instruction and site | −0.355474 | +1.249314 | Excluded |

### Why the schedule changes the decision

Under the five-request rule, the maximum mean squared forecast error is 0.133146. The maximum failure probabilities are 16.4462% overall and 16.1070% among requests without a call. Relative to the first site, the smallest expected reduction is 6.887149 failures per 1,000 requests. At the highest price, additional charges absorb 6.878688 cost units, leaving a minimum saving of 0.008461.

The ten-request rule raises the expected number of calls per 1,000 requests from 95.147526 to 100. The extra calls follow negative reports and cannot trigger a switch. At the highest price they cost an additional 0.121312 units. Applying the same 5% delay limit to more calls allows delays to prevent another 0.242624 corrections per 1,000 requests in the worst case. Together these effects reduce the minimum saving against the first site by about 0.363936 units.

### When retrieval cannot meet the reliability requirement

The [earlier SciTail study](research/12.26/CertHead-Phase-12.26.pdf#page=10) reported 127 errors in 606 cases and 83 in 394 after a retrospective split of training examples by word overlap. Both rates exceed 20%. Each shared judgment error causes a failure even when both sites have the passage. At these rates the failure probability exceeds 20% at every permitted group share.

Substituting these counts for the SNLI counts in version 2.2.0 leaves the service assumptions unchanged. With batches of five and only the instruction visible, privacy holds and the rule is **excluded**. The study concerns classification of supplied text pairs. Any claim about future performance or [financial return](application.md) requires additional evidence.

<a id="how-can-i-reproduce-a-decision"></a>

## Reproducible calculation

The [intervention kit for 2.2.0](evaluate.md) contains the synthetic study, language-model inputs and exact reference results. The [intervention register](intervention-results.md) identifies the evidence for each calculation.

The [Python package](https://pypi.org/project/certhead-ai/2.2.0/) requires Python 3.10 or later. The [release archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) includes the distribution files and their checksums. In a fresh environment with unused output filenames, the following commands reproduce the first synthetic case and verify the decision record against the case and agreement files.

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

The following example uses [`check_cost.py`](https://github.com/MohitKumarRostock/CertHead/blob/c5c9cbdd162869eca9fb6e0b385e0c1605e429a7/evaluation/2.2.0/check_cost.py) from the [evaluation kit](evaluate.md). It runs in the directory containing that file. The only model outputs used in these calculations are the aggregate error counts.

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

The [decision record](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md#decisions-and-witnesses) shows how each optimum can be attained and supplies a matching bound. For a minimum saving, for example, one compatible pair attains the stated value and the bound shows that no compatible pair can give a smaller saving.

The [verifier](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/linear.py#L14-L21) checks the solutions and bounds with exact fractions and recomputes the privacy factor. It can verify an exclusion without solving the optimization problems again. Issuing and verifying a record use the same mathematical specification. An error in that shared specification could survive both checks.

The field `verified` confirms the calculation for the supplied inputs. The field `status` gives the decision. The field `operating_permission` remains false. The [96% coverage guarantee for scheduled prediction](certificates.md) applies to a different procedure. Estimating the input constraints from service data requires its own uncertainty analysis.

[Mathematical foundations](foundations.md) · [Cost calculator](intervention/cost.html) · [Earlier research](research-integrated.md) · [Software versions](releases.md) · [Citation](citation.md)
