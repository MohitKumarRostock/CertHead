<a id="prospective-assessment-of-a-proposed-intervention"></a>

<a id="could-a-second-source-help-this-service"></a>

# Prospective evaluation of a second source of evidence

A service may need evidence that its primary site cannot always provide. Requesting that evidence from a second site is an **intervention**. Each request to the second site is called a **call** in this plan.

The study assesses whether the intervention prevents enough failures to justify its cost and what the second site could infer from each call. A hypothetical request suffices for an initial assessment without changing operations. The organization retains the plan locally.

<a id="suitability-of-the-intervention-model"></a>

<a id="does-the-model-describe-the-decision"></a>

## Applicability of the model

The model assumes that both sources provide the same answer whenever both have access to the evidence. For example, two sites may consult the same decision record but lose access at different times. If the sites generate answers independently, their errors may differ. This assessment then requires evidence that the common-answer assumption holds or a different model.

For each group of requests, the study needs evidence about the frequency of three events and their overlap. The underlying answer may be wrong, the primary site may lack evidence and the alternative site may lack evidence.

Before calculating the bounds, the team documents how the service compares with the v2.2.0 assumptions about batches, randomized reports, group proportions, timing and the information available to each recipient. A material difference requires a study with its own specification.

<a id="local-plan-before-observation"></a>

<a id="what-must-the-team-agree-on-before-collecting-observations"></a>

## Study design before data collection

| Topic | Questions for the responsible team |
| --- | --- |
| Decision | Which action could change? Which requests are eligible? What are the two procedures for comparison and the proposed rule for calls? Who is accountable? |
| Outcome | What counts as an incorrect, missing or late answer? How will the team identify requests that receive no call? Who assesses correctness, which requests are assessed and how are disagreements resolved? |
| Privacy | Which change to an input should be protected? Which recipients see instructions, supplier identities, text, timing, identifiers or logs? Which observations recur? |
| Evidence | What are the observation period, inclusion criteria, groups and sampling unit? How will the team pair outcomes, handle missing values, account for dependence and quantify uncertainty in each bound? |
| Cost | Which common unit and local prices cover failures, calls, staff time, requests, delays and reviews? What range is plausible for each uncertain cost? |
| Requirements | Which privacy, loss, failure and call limits apply? How will the team establish a strictly positive saving over each procedure alone? What minimum benefit is worth pursuing? |
| Authorization | Who approves the study and decides when to stop? What safeguards, access rules, retention period and escalation procedure apply? |

<a id="prospective-comparison"></a>

<a id="how-can-the-site-compare-procedures-without-changing-operations"></a>

## Comparison alongside ordinary operations

The site specifies its reference procedure and analysis before examining outcomes. A **shadow study** records what the proposed rule would decide while the service continues to use its existing procedure. Study decisions must have no effect on users, staff choices or equipment. Additional calls, new data collection and disclosure of a source’s identity each require separate site authorization.

Both procedures must be assessed on the same eligible requests. Observing the alternative only when the service called it can bias the estimated benefit. For missing outcomes, the analysis must justify bounds on the possible effects or leave the comparison unresolved.

A shared outage can affect many requests at once. Repeated requests may also be related. The study design must account for these dependencies when determining the sample size and quantifying uncertainty.

The site counts eligible requests, missing reference judgments, errors, missing answers at each site, simultaneous absences, calls, late calls and failures on requests without a call. It also records the cost of each procedure. The analysis must account for uncertainty in all inputs jointly. Counts alone cannot establish a bound on future risk.

<a id="interpretation-and-next-decision"></a>

<a id="what-can-the-operator-conclude"></a>

## Criteria for further evaluation

- **A separate operational review is justified** only if the model fits the service, the team has assessed everything recipients can observe and conservative performance and cost comparisons meet the agreed limits. The operator retains decision authority.
- **More evidence is needed** when plausible values lead to different decisions. The report identifies which missing measurement or uncertain price has the greatest influence on the decision.
- **The comparison must stop** if an unauthorized disclosure occurs, the study could affect real decisions, a material assumption fails or the benefit cannot reach the target. The site records the reason and follows its escalation procedure.

The [application guide](https://mohitkumarrostock.github.io/CertHead/application.html) explains the difference between modeled savings and realized commercial value. The [joint assessment](https://mohitkumarrostock.github.io/CertHead/joint.html) specifies the narrower mathematical conditions tested by the software.
