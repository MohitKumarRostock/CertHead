<a id="prospective-assessment-of-a-proposed-intervention"></a>

<a id="could-a-second-source-help-this-service"></a>

# Prospective evaluation of a second source of evidence

A service may need evidence that its primary site cannot always provide. Requesting that evidence from a second site is an **intervention**. Each request to the second site is called a **call** in this plan.

The study assesses whether the intervention prevents enough failures to justify its cost and what each recipient can infer from the decision to call. A team can first describe the proposed change using a hypothetical request. The organization retains the plan locally.

<a id="suitability-of-the-intervention-model"></a>

<a id="does-the-model-describe-the-decision"></a>

## Applicability of the model

The model assumes that both sources provide the same answer whenever both have access to the evidence. For example, two sites may consult the same decision record but lose access at different times. If the sites generate answers independently, their errors may differ. This assessment then requires evidence that the common-answer assumption holds or a different model.

The v2.2.0 model describes two groups of requests. It assumes the same probability of missing evidence at both sites and in both groups. Within each group, the study needs estimates of how often three events occur separately and together. The underlying answer may be wrong, the primary site may lack evidence and the alternative site may lack evidence.

Before calculating the bounds, the team documents how the service compares with the v2.2.0 assumptions about batches, randomized reports, group proportions, timing and the information available to each recipient. A material difference requires a study with its own specification.

<a id="local-plan-before-observation"></a>

<a id="what-must-the-team-agree-on-before-collecting-observations"></a>

## Study design before data collection

| Topic | Questions for the responsible team |
| --- | --- |
| Decision | Which requests are eligible? How does the service handle them today? When would the proposed rule call the second site and when would it use that site’s answer? Who is accountable? |
| Outcome | What counts as an incorrect, missing or late answer? How will the team identify requests that receive no call? Who assesses correctness, which requests are assessed and how are disagreements resolved? |
| Privacy | Which change to an input should be protected? Which recipients see instructions, supplier identities, text, timing, identifiers or logs? Which observations recur? |
| Evidence | What are the observation period, inclusion criteria, groups and sampling unit? How will the team pair outcomes, handle missing values, account for dependence and quantify uncertainty in each bound? |
| Cost | What volume of eligible requests is expected during the contract period? What prices apply to failures, calls, requests, delays and staff time? Which fixed costs would the change introduce? What range is plausible for each amount? |
| Requirements | Which privacy, loss, failure and call limits apply? How will the team establish a strictly positive saving over each procedure alone? What minimum benefit is worth pursuing? |
| Authorization | Who approves the study and decides when to stop? What safeguards, access rules, retention period and escalation procedure apply? |

<a id="prospective-comparison"></a>

<a id="how-can-the-site-compare-procedures-without-changing-operations"></a>

## Comparison alongside ordinary operations

The site specifies its reference procedure and analysis before examining outcomes. A **shadow study** records what the proposed rule would decide while the service continues to use its existing procedure. Study decisions must have no effect on users, staff choices or equipment. Additional calls, new data collection and disclosure of a source’s identity each require separate site authorization.

The software compares the proposed rule with each site used alone. If the current procedure differs from both, the team needs a separate comparison with that procedure. All comparisons use the same eligible requests. Observing the alternative only when the service called it can bias the estimated benefit. For missing outcomes, the analysis must justify bounds on the possible effects or leave the comparison unresolved.

A shared outage can affect many requests at once. Repeated requests may also be related. The study design must account for these dependencies when determining the sample size and quantifying uncertainty.

The site counts eligible requests, missing reference judgments, errors, missing answers at each site, simultaneous absences, calls, late calls and failures on requests without a call. It also records the cost of each procedure. The analysis must account for uncertainty in all inputs jointly. Counts alone cannot establish a bound on future risk.

## Cost and value of further evidence

The study reports the minimum expected saving against each comparison procedure over the same period. The team converts the saving per 1,000 requests to the expected volume of eligible requests and deducts any additional fixed costs once. The report identifies which fees the calculation already includes. A positive saving before integration costs can fall short of the organization’s minimum benefit after those costs.

If plausible outcomes lead to different purchasing decisions, the report identifies which measurement could change the decision. For example, observations of availability at both sites on the same requests can narrow the estimate of simultaneous absences. The team compares the cost of obtaining this information with the benefit of making a better decision. If even the most favorable credible outcome falls short of the target, further measurement cannot justify the proposal on those terms.

<a id="interpretation-and-next-decision"></a>

<a id="what-can-the-operator-conclude"></a>

## Criteria for further evaluation

- **A separate operational review is justified** only if the model fits the service, the team has assessed everything recipients can observe and conservative performance and cost comparisons meet the agreed limits. The operator retains decision authority.
- **More evidence is needed** when plausible values lead to different decisions. The report identifies which missing measurement or uncertain price has the greatest influence on the decision.
- **The comparison must stop** if an unauthorized disclosure occurs, the study could affect real decisions, a material assumption fails or the benefit cannot reach the target. The site records the reason and follows its escalation procedure.

The [application guide](https://mohitkumarrostock.github.io/CertHead/application.html) explains the difference between modeled savings and realized commercial value. The [joint assessment](https://mohitkumarrostock.github.io/CertHead/joint.html) specifies the narrower mathematical conditions tested by the software.
