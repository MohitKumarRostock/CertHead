---
title: Assessment of a proposed application
description: A language-model example shows how eligible volume, fixed costs and a supplier’s limit on late calls affect the case for purchasing access to a second source of evidence.
---

<a id="would-certhead-fit-your-application"></a>

# Assessment of a proposed application

A service that checks statements against supporting passages is considering a second source of evidence. The [language-model assessment](language-models.md) finds a small reduction in expected operating cost under the stated assumptions. The [purchasing decision](#illustration-of-a-purchasing-decision) depends on how many requests qualify for the service and how much the buyer must spend to integrate it.

<a id="which-comparison-fits-the-decision"></a>

## Choice of comparison

The [intervention assessment](joint.md) applies when both sites store the same judgment but may lack different passages. Version 2.2.0 assumes two groups of requests and the same absence probability at each site in each group. A request to the second site is a **call**. CertHead 2.2.0 compares the rule for making calls with each site used alone. A buyer whose current procedure combines sources or refers cases to staff also needs a comparison with that procedure on the same requests.

Routing a request to another model that generates a different answer changes the problem. The two models can make different errors even when both have the passage. A study of that service needs evidence about both judgments. The separate [prediction assessment](certificates.md) compares a predictor using fixed features with a reference predictor under specified privacy and risk requirements.

<a id="evidence-required-for-a-decision"></a>

<a id="what-evidence-would-a-team-need"></a>

## Evidence required for assessment

| Decision | Evidence needed |
|---|---|
| Eligible requests | Eligibility criteria, annual volume, group composition and the action taken when a passage is missing. |
| Outcomes | Independent judgments of correctness, deadlines and the consequences of wrong, missing and late answers. |
| Disclosure | The protected fact and access to instructions, reports, source identities, logs, text and timing. |
| Incremental costs | Comparable site prices, staff time, incremental charges, integration costs and the buyer’s required return. |

<a id="interpretation-of-cost-and-uncertainty"></a>

<a id="how-much-can-a-call-cost-before-the-advantage-disappears"></a>

## Cost of obtaining additional evidence

One cost unit represents the cost of one failure. CertHead calculates the minimum expected saving against each site alone. The [cost calculator](intervention/cost.html) uses the smaller of these two values, <i>M</i>, per 1,000 eligible requests. Suppose a supplier adds <i>u</i> units per 1,000 requests and <i>v</i> units per 1,000 calls. If the call probability <i>c</i> per request stays constant across the assessment, the revised minimum is

**<i>M</i> − <i>u</i> − <i>cv</i> cost units per 1,000 eligible requests.**

In the example, <i>c</i> is approximately 0.095148. When <i>u</i> is zero, the extra fee per 1,000 calls must be strictly below <i>M</i>/<i>c</i>, approximately 0.088926 cost units. At equality the rule loses its strict cost advantage.

<a id="prospective-comparison"></a>

## Illustration of a purchasing decision

The example assumes one million eligible requests a year at the first site. The buyer assigns $100 to a failure and would pay $1,000 once for integration. The service can make at most one call per five requests. The observer sees only the call instruction. The buyer requires both a supported operating rule and a strictly positive minimum expected saving in the first year against each site alone.

The hypothetical dollar amounts preserve the ratios of all modeled prices to the cost of a failure. For <i>N</i> eligible requests, a cost of <i>D</i> dollars per failure and a fixed cost of <i>I</i> dollars, the minimum first-year saving at the original prices is

**(<i>N</i>/1,000) × <i>D</i> × <i>M</i> − <i>I</i> dollars.**

The [purchasing calculator](intervention/purchasing.html) compares offers at a chosen volume, integration cost and premium per 1,000 calls. It holds the cost of a failure at $100.

### Effect of eligible volume

| Eligible requests in year one | Minimum operating saving | After integration | Buyer’s criterion |
|---|---:|---:|---|
| 1,000,000 | $846.11 | −$153.89 | Fails |
| 2,000,000 | $1,692.23 | +$692.23 | Passes |

The smallest annual volume with a positive minimum after integration is **1,181,880 eligible requests** in complete batches of five. The calculation uses exact fractions before rounding. It assumes unchanged service conditions at the higher volume. If increased demand causes more delays, the original assessment may cease to apply.

### Price of a tighter limit on late calls

At one million requests the rule generates about 95,148 calls in expectation. Tightening the limit on late calls from 5.00% to 4.99% lowers the maximum expected number of late calls by about 9.51. In the least favorable case each such delay would prevent a correction. At $100 per failure, the change raises the minimum operating saving by $951.48 before any premium.

| Late calls, at most | Premium per 1,000 calls | Minimum operating saving | After integration |
|---|---:|---:|---:|
| 5.00% | $0 | $846.11 | −$153.89 |
| 4.99% | $0 | $1,797.59 | +$797.59 |
| 4.99% | $8 | $1,036.41 | +$36.41 |
| 4.99% | $9 | $941.26 | −$58.74 |

All four offers meet the operating requirements under their respective assumptions. At 4.99%, the largest premium quoted in whole cents that preserves a positive minimum after integration is **$8.38 per 1,000 calls**. An extra dollar per 1,000 calls costs about $95.15 a year, which explains the difference between the last two offers.

An additional first-year expense of $37 would eliminate the minimum saving under the $8 offer. The conclusion depends on evidence that the tighter delay limit holds for these calls at the proposed volume.

## Evidence that could change the decision

At one million requests, the least favorable comparison with the first site assigns **$688,714.93** to the expected reduction in failures. The additional operating charges amount to **$687,868.82**. They include $450,000 in charges that apply to every request and $237,868.82 for calls. A change of less than one dollar per 1,000 requests can absorb the entire operating saving.

### Records missing from both sites

Suppose that each site lacks 1,200 passages among the same 10,000 requests in one group. The sites could both lack the passage for 200 requests or for 190. The second arrangement leaves ten more passages available for retrieval when the first site lacks them. Distinguishing these arrangements requires paired observations.

The table varies one input at a time in the [language-model example](language-models.md). Each row retains the original prices, one million eligible requests, $100 per failure and the $1,000 integration cost. The changes are hypothetical sensitivity calculations.

| Assumption | Operating decision | Minimum saving per 1,000 requests in cost units | After integration |
|---|---|---:|---:|
| Original assumptions | Supported | +0.008461 | −$153.89 |
| At most 1.90% joint absence in each group, down from 2.00% | Supported | +0.134207 | +$12,420.68 |
| At most 5.01% late calls, up from 5.00% | Unresolved | −0.001054 | −$1,105.36 |
| 62 high-overlap errors in 1,020 judgments, up from 61 | Unresolved | −0.002634 | −$1,263.41 |

The last row assumes one additional error in the high-overlap group. The bounds on the joint probability of error and absence retain their width and center on the revised error rate multiplied by 0.12. The observed count remains 61. The change in the decision illustrates the importance of accounting for sampling uncertainty.

### What further evidence can establish

A credible 1.90% upper bound on joint absence would raise the minimum first-year saving by $12,574.56. Observing 190 joint absences in 10,000 requests gives a sample frequency of 1.90%. It cannot by itself justify that upper bound for future requests. A buyer deciding whether to fund a study would also need to estimate how likely each finding is, how it would affect the purchase and what the study would cost.

<a id="how-would-a-study-work-without-changing-normal-operations"></a>

## Prospective evaluation alongside an existing service

A **shadow evaluation** records what the proposed rule would have done while operators retain control of the existing service. The [field study plan](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/field-plan.md) separates the decision to collect evidence from the decision to operate the rule. Contacting a second site during the study can itself disclose information and requires authorization.

### Design and analysis

| Stage | Evidence and decision criteria |
|---|---|
| Before observation | The protocol defines the study period, eligible requests, groups, deadlines, current procedure, prices and stopping criteria. It identifies the responsible operator and each recipient’s view. |
| Paired assessment | For the same eligible requests, the study records access at both sites and obtains independent reference judgments. Sampling includes requests without a call. Missing outcomes and reasons for missingness remain visible in the analysis. |
| Service conditions | The study checks the shared judgment, common absence probability, group mix, batching and dependence across requests. Response times must reflect the proposed call policy and workload. Simulated instructions alone provide no measurement of supplier latency. |
| Uncertainty | The analysis accounts for repeated requests and common outages. A joint uncertainty analysis covers error rates, absences and delays. A claim for the whole range requires the criteria to hold throughout that range. |

Version 2.2.0 treats the supplied group error probabilities and common absence probability as fixed. Its optimization covers the permitted dependence between events. A separate analysis must address uncertainty in those fixed inputs. Testing a few alternative values illustrates sensitivity and leaves the rest of the range unexamined.

### Interpretation of the result

**Supported** means that privacy holds and every compatible pair of group distributions meets all performance requirements over the specified operating range. **Unresolved** means that privacy holds and only some pairs qualify. **Excluded** means that privacy fails or no pair qualifies. A different observer, rule or contract requires reassessment.

Even a supported rule requires a separate purchasing decision. The operator remains responsible for authorization, monitoring, expiry and suspension. The [prediction study](validation.md) and [application plan](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md) address the separate case of a predictor using fixed features.

<a id="how-can-i-discuss-a-proposed-use"></a>

## Technical enquiries

[Public discussions](https://github.com/MohitKumarRostock/CertHead/discussions) are suitable for methodological questions and synthetic examples. Confidential records, credentials, private service addresses and personal details belong outside public channels. The [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/SECURITY.md) covers suspected security, privacy and certification faults.
