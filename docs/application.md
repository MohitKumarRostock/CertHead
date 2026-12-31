---
title: Assessment of a proposed application
description: A document review service weighs the cost of a second source against the failures it could prevent. A worked example shows how volume, delivery times and uncertainty can change the purchase decision.
---

<a id="would-certhead-fit-your-application"></a>

# Assessment of a proposed application

A certificate can establish that a decision rule reduces expected operating costs. A purchasing decision also depends on the volume of requests and the fixed cost of adopting the rule. The following example applies the [CertHead framework](foundations.md) to both questions.

A document review service must return the passage on which a language model based its judgment. When the first site lacks the passage, a second site may still have a copy. The buyer is considering whether to pay for access to that site.

Under the assumptions of the [language-model example](language-models.md), the rule for contacting the second site meets the privacy, reliability and operating cost requirements. At one million eligible requests a year, its minimum expected operating saving is **$846.11**. A one-time integration charge of **$1,000** leaves a first-year minimum of **−$153.89**. A buyer who requires a positive minimum in the first year would decline this offer.

These are [hypothetical purchasing terms](#illustration-of-a-purchasing-decision). The example shows which service measurements and contract terms could change the decision.

<a id="which-comparison-fits-the-decision"></a>

## Choice of comparison

The two sites store the same judgment. A **call** asks the second site for a passage. A **switch** means the service uses the second site’s result. A switch can recover missing evidence, but an incorrect judgment persists at either site.

CertHead 2.2.0 [compares the rule](joint.md) with each site used alone. It assumes two groups of requests and the same probability of a missing passage at both sites in both groups. If the current service already combines sources or refers cases to staff, the purchasing decision also needs a comparison with that procedure on the same requests.

Routing the request to another model introduces the possibility that the models disagree. Even with identical access to the passage, the second model could correct a judgment or introduce an error. That comparison requires evidence about both models’ judgments on the same cases. A separate [prediction assessment](certificates.md) concerns a predictor using fixed features and a reference predictor.

<a id="evidence-required-for-a-decision"></a>
<a id="what-evidence-would-a-team-need"></a>

## Evidence required for assessment

| Decision | Evidence needed |
|---|---|
| Which requests qualify? | Eligibility criteria, annual volume, group composition and the current response to a missing passage. |
| What counts as a failure? | Independent judgments of correctness, response deadlines and the consequences of wrong, missing and late answers. |
| What can an observer learn? | The protected fact and each recipient’s access to instructions, reports, source identities, logs, text and timing. |
| Which costs change? | Site prices, charges per request and per call, staff time, integration costs and the buyer’s required return. |

In this example a wrong judgment or a missing passage counts as one failure, even when both occur. The buyer assigns the same cost to either outcome. If the consequences differ materially, a single cost per failure can distort the comparison.

<a id="interpretation-of-cost-and-uncertainty"></a>
<a id="how-much-can-a-call-cost-before-the-advantage-disappears"></a>

## Cost of obtaining additional evidence

One cost unit represents the assigned cost of one failure. The [cost calculator](intervention/cost.html) uses the smaller of the two minimum expected savings, one against each site. This amount, *M*, is approximately 0.008461 units per 1,000 eligible requests in the example.

Charges per call and charges per request affect the buyer differently. The rule generates about 95.15 calls for every 1,000 eligible requests. An extra fee of 0.089 units per 1,000 calls therefore adds about 0.008468 units per 1,000 requests. This exceeds the minimum saving.

More generally, the supplier may charge *u* extra units per 1,000 requests and *v* extra units per 1,000 calls. When the call probability *c* per request stays constant throughout the assessment, the revised minimum expected saving is

**<i>M</i> − <i>u</i> − <i>cv</i> cost units per 1,000 eligible requests.**

Here *c* is approximately 0.095148. With no extra charge per request, the fee per 1,000 calls must be strictly below *M*/*c*, about 0.088926 cost units. At equality, the rule breaks even in the least favorable comparison and fails the strict savings requirement.

<a id="prospective-comparison"></a>

## Illustration of a purchasing decision

The buyer values one avoided failure at $100 and pays $1,000 once for integration. The service can make at most one call per batch of five requests. The observer sees only the instruction identifying the selected request or indicating that no call occurs. At most 5% of calls may arrive late overall.

The buyer requires a supported rule and a strictly positive minimum expected saving in the first year against both alternatives. The dollar conversion preserves the ratios of all modeled prices to the cost of a failure. For *N* eligible requests, *D* dollars per failure and *I* dollars in fixed costs, the minimum expected first-year saving at the original prices is

**(<i>N</i>/1,000) × <i>D</i> × <i>M</i> − <i>I</i> dollars.**

The [purchasing calculator](intervention/purchasing.html) compares volumes, integration costs and premiums per 1,000 calls. It fixes the cost of a failure at $100. The [underlying calculations](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/check_commercial.py) use exact fractions before rounding for display.

### Effect of eligible volume

The fixed cost is paid once. Doubling eligible volume doubles expected operating savings if service conditions remain unchanged.

| Eligible requests in year one | Minimum operating saving | After integration | Buyer’s criterion |
|---|---:|---:|---|
| 1,000,000 | $846.11 | −$153.89 | Fails |
| 2,000,000 | $1,692.23 | +$692.23 | Passes |

The smallest annual volume yielding a positive minimum after integration is **1,181,880 eligible requests** in complete batches of five. The conclusion depends on maintaining the assumed prices, error rates, availability and delivery times under the higher workload.

### Price of a tighter limit on late calls

At one million eligible requests, the service expects about 95,148 calls. Reducing the permitted fraction of late calls from 5.00% to 4.99% lowers the maximum expected number of late calls by about 9.51. In the least favorable case, each such delay prevents a correction. At $100 per failure, the tighter limit raises the minimum operating saving by $951.48 before any premium.

| Late calls, at most | Premium per 1,000 calls | Minimum operating saving | After integration |
|---|---:|---:|---:|
| 5.00% | $0 | $846.11 | −$153.89 |
| 4.99% | $0 | $1,797.59 | +$797.59 |
| 4.99% | $8 | $1,036.41 | +$36.41 |
| 4.99% | $9 | $941.26 | −$58.74 |

All four offers meet the operating requirements under their respective assumptions. Each extra dollar per 1,000 calls costs about $95.15 a year. At 4.99%, the largest premium in whole cents that preserves a positive minimum after integration is **$8.38 per 1,000 calls**.

The $8 offer passes the buyer’s test by $36.41. A further $37 in first-year expenses would reverse the decision. The buyer also needs evidence that the supplier can meet the tighter delivery limit under the proposed workload.

## Evidence that could change the decision

At the original terms and one million requests, the least favorable comparison with the first site values the expected reduction in failures at **$688,714.93**. Additional operating charges total **$687,868.82**, including $450,000 in charges on all requests and $237,868.82 for calls. Less than one additional dollar per 1,000 requests would absorb the entire operating saving.

### Records missing from both sites

In a sample of 10,000 requests from one group, each site lacks 1,200 passages. If both sites lack the same 200 passages, the second site can supply 1,000 of the 1,200 missing from the first. If only 190 are missing from both, it can supply 1,010. Site totals alone cannot distinguish these cases. The study needs paired observations of availability for each request.

Each row below changes one assumption in the [language-model example](language-models.md). The comparison retains the original prices, one million eligible requests, $100 per failure and the $1,000 integration charge. The resulting costs show sensitivity to the assumptions. A negative minimum means that some permitted conditions yield an expected loss.

| Assumption | Operating decision | Minimum saving in units per 1,000 requests | After integration |
|---|---|---:|---:|
| Original assumptions | Supported | +0.008461 | −$153.89 |
| At most 1.90% missing from both sites in each group, down from 2.00% | Supported | +0.134207 | +$12,420.68 |
| At most 2.01% missing from both sites in each group, up from 2.00% | Unresolved | −0.004113 | −$1,411.34 |
| At most 5.01% late calls, up from 5.00% | Unresolved | −0.001054 | −$1,105.36 |
| 62 errors in 1,020 high-overlap judgments, up from 61 | Unresolved | −0.002634 | −$1,263.41 |

The last row assumes one additional classification error. The observed count remains 61. The [bounds on the probability of an error and a missing passage](language-models.md#assumptions-about-the-service) retain their width and center on the revised error rate times 0.12. The change in the decision illustrates why uncertainty in observed error rates matters.

### What further evidence can establish

A credible upper limit of 1.90% on the probability that both sites lack a passage would raise the minimum first-year saving by $12,574.56. Observing a frequency of 1.90% leaves uncertainty about the underlying probability. Two hypothetical studies illustrate how the same frequency can lead to different decisions.

Each study fixes its sample size in advance and checks both sites on every sampled request. Within each group, the observations are independent and the probability of joint absence stays constant. The two studies represent alternative designs. All other inputs retain their original values.

| Requests missing the passage at both sites, per group | Upper limit in each group | Decision | Minimum saving in year one |
|---|---:|---|---:|
| 190 of 10,000 | 2.188% | Unresolved | −$23,794.07 |
| 1,900 of 100,000 | 1.987% | Supported | +$1,480.81 |

The larger sample gives a tighter upper limit. That limit still exceeds the observed 1.90%, but it is low enough for the proposed purchase to meet the buyer’s criterion.

The limits come from a separate [exact binomial calculation](https://itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm). For *x* observed joint absences in *n* requests, the upper limit *p* solves Pr(*X* ≤ *x*) = 0.025, where *X* has the binomial distribution with *n* trials and probability *p*. The calculation rounds each limit upward to the next 0.001 percentage point before supplying it to CertHead.

Each limit has a probability of at most 2.5% of falling below the true group probability. Both limits therefore cover their respective probabilities with at least 95% confidence. This statement covers only the two joint absence probabilities. The example assumes the other inputs are known. It gives no assurance that a particular field study will find a saving.

The value of commissioning a study depends on the likelihood of each finding, the decision it would change and the study cost. An increase in the minimum calculated saving alone cannot establish that value.

<a id="how-would-a-study-work-without-changing-normal-operations"></a>

## Prospective evaluation alongside an existing service

In a **shadow evaluation**, the existing service continues to determine what users receive. The study records what the proposed rule would have done on the same requests. The [field study plan](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/field-plan.md) distinguishes permission to collect evidence from permission to operate the rule. Contacting another site during the study can itself disclose information and requires authorization.

### Design and analysis

| Stage | Evidence and decision criteria |
|---|---|
| Before observation | The protocol defines the study period, sampling unit, sample size, eligible requests, groups, deadlines, current procedure, prices and stopping criteria. It identifies the operator and the information visible to each recipient. |
| Paired assessment | The same requests receive independent reference judgments and availability checks at both sites. Sampling covers requests with and without calls. The analysis records missing outcomes, reasons for missingness and any differences in sampling probability. |
| Service conditions | The study checks the shared judgment, common absence probability, group mix, batching and dependence across requests. Delivery measurements include late replies and nonresponses under the proposed workload. Simulating calls alone provides no evidence of supplier response times. |
| Uncertainty | The analysis accounts for repeated requests and common outages. It constructs a joint range of plausible error rates, absences and delays. A claim covering the entire range requires the criteria to hold throughout it. |

Version 2.2.0 treats the group error probabilities and the common absence probability as fixed. Its optimization covers the permitted dependence between errors and missing passages. A separate analysis must account for uncertainty in fixed inputs. Testing selected values leaves the intervening range unexamined.

### Interpretation of the result

A pair of group distributions qualifies if it meets all performance requirements throughout the permitted operating range. For consistent evidence, **supported** means privacy holds and every compatible pair qualifies. **Unresolved** means privacy holds and only some pairs qualify. **Excluded** means privacy fails or no pair qualifies. A change in the observer, rule or contract requires reassessment.

The field report records the original decision, any change resulting from the study and the costs actually incurred or avoided. The operator remains responsible for authorization, monitoring, expiry and suspension. The [prediction study](validation.md) and [application plan](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md) cover the separate case of a predictor using fixed features.

<a id="how-can-i-discuss-a-proposed-use"></a>

## Technical enquiries

[Public discussions](https://github.com/MohitKumarRostock/CertHead/discussions) are suitable for methodological questions and synthetic examples. Confidential records, credentials, private service addresses and personal details belong outside public channels. The [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/SECURITY.md) covers suspected security, privacy and certification faults.
