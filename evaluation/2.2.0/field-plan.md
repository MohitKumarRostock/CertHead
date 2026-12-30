<a id="prospective-assessment-of-a-proposed-intervention"></a>
<a id="could-a-second-source-help-this-service"></a>

# Prospective evaluation of a second source of evidence

A service may require a record before returning a judgment. A call to a second site can recover a missing record. The proposed study asks whether the resulting reduction in failures justifies the cost and what each recipient can infer from the call. The organization retains this plan locally.

<a id="suitability-of-the-intervention-model"></a>
<a id="does-the-model-describe-the-decision"></a>

## Applicability of the model

The two sites must use the same underlying judgment. Two independently generated answers can disagree even if the models have equal error rates. Such a service requires a different analysis.

CertHead 2.2.0 assumes two groups with the same probability of missing evidence at either site in either group. Positions are independent conditional on the groups. The second group’s share can range from one quarter to three quarters. The study documents whether the proposed service fits these assumptions, the specified batch rule, report probabilities, timing and observations. A material mismatch calls for a revised assessment.

<a id="local-plan-before-observation"></a>
<a id="what-must-the-team-agree-on-before-collecting-observations"></a>

## Study design before data collection

| Topic | Decisions to document locally |
| --- | --- |
| Scope | Eligible requests, period, groups, sampling unit, target service and current procedure |
| Rule | Batch size, selection probabilities, call limit, deadline, conditions for switching and fallback after delays |
| Outcomes | Definition of an error, missing evidence and a late call, reference assessment, treatment of disagreement and missing labels |
| Privacy | Protected change, each recipient, the information visible to that recipient, repeated observations and permitted privacy factor |
| Evidence | Paired observations, sampling probabilities, shared outages, repeated users, sample size and joint uncertainty analysis |
| Costs | Eligible volume, cost per failure, charges per request and per call, staff time, delays, fixed charges and plausible ranges |
| Requirements | Limits on risk, capacity and disclosure, minimum worthwhile net benefit and criteria for stopping |
| Responsibility | Study approval, accountable operator, access and retention rules, escalation procedure and decision date |

<a id="prospective-comparison"></a>
<a id="how-can-the-site-compare-procedures-without-changing-operations"></a>

## Comparison alongside ordinary operations

In a **shadow study**, the existing procedure continues to determine outcomes. The proposed rule records what it would have done. Study decisions have no effect on users, staff choices or equipment. Additional calls, collection of new data and disclosure of a site’s identity each require separate site authorization.

The software compares the intervention with each site used alone. If the current procedure differs from both, the team also needs a direct comparison with that procedure on the same eligible requests. Checking the second site only after the rule selects a call can bias the comparison. An authorized sample covering called and uncalled requests can provide evidence on outcomes at both sites. Otherwise the analysis needs justified bounds for missing outcomes or an unresolved conclusion.

### Measurements and denominators

For each group, the team records joint counts for three events on the same request. The judgment can be wrong, the first site can lack the passage and the second site can lack it. Eight combinations are possible. Separate absence totals cannot establish how often both sites lack the same passage. Unknown outcomes remain identifiable as missing.

| Measure | Numerator | Denominator |
| --- | --- | --- |
| Joint absence within a group | Both sites lack the passage | Eligible requests in the group |
| Call frequency | Calls, including late calls | All eligible requests |
| Late fraction | Calls after the deadline, with nonresponses handled by the agreed rule | All calls |
| Overall failure | Incorrect judgment or missing evidence after the decision, counted once | All eligible requests |
| Failure without a call | Failures on requests that received no call | Requests that received no call |

A late call still counts as a call. A zero denominator leaves the corresponding rate undefined. Missing outcomes and unequal sampling probabilities require the prespecified analysis. The team also records the forecast and the first-site failure indicator on the same requests to estimate the mean squared forecast error.

### Evidence for the assumptions

The analysis accounts for uncertainty in the input bounds jointly. Shared outages and repeated requests can invalidate an independence assumption even in a large sample. The assessment distinguishes an overall limit on late calls from a guarantee of timely response conditional on each possible state. An overall limit allows delays to concentrate on the most useful calls.

For each recipient, the site documents access to reports, instructions, supplier identities, text, timestamps, identifiers and logs. A bound for one instruction leaves repeated decisions and other disclosures outside its scope. The team records which observations require additional analysis.

## Cost and value of further evidence

The comparison uses the same requests, price and operating conditions for the intervention and each alternative. The minimum expected saving is calculated separately against each alternative. The distributions attaining the two minima may differ.

The [purchasing example](purchasing.html) distinguishes price per 1,000 calls from saving per 1,000 eligible requests. At a fixed eligible volume, the buyer values the minimum saving over that volume and deducts each additional fixed cost once. The report identifies charges already included in the certificate and any omitted implementation, staffing or study costs.

For example, lowering the assumed upper limit on joint absence from 2% to 1.9% in both groups can increase the minimum saving. This change needs evidence about paired availability. The increase in a calculated lower bound alone cannot determine how much a study is worth. That decision also depends on the probability of obtaining useful evidence, the choices it would change and the cost of collecting it.

<a id="interpretation-and-next-decision"></a>
<a id="what-can-the-operator-conclude"></a>

## Criteria for further evaluation

- **Operational review** requires a model that fits the service, an assessment of each recipient’s observations and conservative performance and cost comparisons that meet the agreed limits. The operator retains decision authority.
- **Further measurement** is useful when plausible inputs lead to different decisions. The local report identifies the missing observation or uncertain price most likely to change the decision.
- **Stopping the study** is warranted if an unauthorized disclosure occurs, the study could affect real decisions, a material assumption fails or even the most favorable credible benefit falls short. The site records the reason and follows its escalation procedure.

The [application guide](https://mohitkumarrostock.github.io/CertHead/application.html) explains how to interpret modeled savings. The [joint assessment](https://mohitkumarrostock.github.io/CertHead/joint.html) specifies the conditions tested by the software.
