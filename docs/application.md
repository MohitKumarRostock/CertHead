<a id="assessment-of-a-proposed-application"></a>

<a id="would-certhead-fit-your-application"></a>

# Assessment of a proposed application

An organization considering a new prediction model or a second source of evidence needs to compare the proposed change with its current procedure. The [purchasing example](#illustration-of-a-purchasing-decision) shows how a rule for obtaining evidence can satisfy the certificate requirements while leaving too little margin to cover integration costs.

<a id="which-comparison-fits-the-decision"></a>

## Choice of comparison

**Model selection.** The [prediction assessment](certificates.md) applies when an existing model converts inputs into numerical features. A smaller model then predicts one of two categories or a number within a specified range. The assessment compares its performance with a reference model and tests two privacy requirements.

**Access to evidence.** The [intervention assessment](joint.md) applies when two sources can provide the same underlying answer but may lack different records. A service that requires a supporting record can use randomized reports of its availability to decide whether to contact the second source. Each such contact is a **call**. Observing a call may reveal that the first source lacks the record.

CertHead 2.2.0 models two groups of requests and specified rules for calls within a batch. It assumes that each site lacks evidence at the same rate in both groups. The sites can still lack different records. A service that routes requests between models that generate different answers needs a different analysis. The [study plan](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/field-plan.md) identifies the assumptions a team needs to check before applying the result.

<a id="evidence-required-for-a-decision"></a>

<a id="what-evidence-would-a-team-need"></a>

## Evidence required for assessment

| Aspect of the assessment | Information required |
| --- | --- |
| Current procedure | Who makes the decision, what the alternative would change and what happens when no answer is available. |
| Disclosure | The fact to protect and the information visible to each recipient, including messages, actions, response times and logs. |
| Outcomes | What counts as wrong, missing or late, how to judge the answer and which groups need separate assessment. |
| Criteria for improvement | Acceptable error rates, available review time, the cost of each action and the smallest benefit worth pursuing. |
| Quality of evidence | How cases were selected, who checked the answers, which results are missing and how precisely the team can estimate the frequency of overlapping failures. |
| Responsibility | The responsible operator, when permission expires and how to stop, escalate or reassess the service. |

<a id="interpretation-of-cost-and-uncertainty"></a>

<a id="how-much-can-a-call-cost-before-the-advantage-disappears"></a>

## Cost of obtaining additional evidence

For the intervention to qualify, its expected cost must be lower than that of **each source used alone**, even under the least favorable conditions covered by the evidence. If the current procedure already combines sources or refers cases to staff, the team also needs a direct comparison with that procedure.

One failure unit represents the cost assigned to a failed request. The [interactive comparison](intervention/cost.html) reports the smaller of the two minimum expected savings, *M*, in these units per 1,000 requests. The supplier may charge an additional fee *u* per 1,000 requests and *v* per 1,000 calls. If the probability *c* of a call per request stays fixed, the minimum saving per 1,000 requests becomes **M − u − cv**.

In the [language-model illustration](language-models.md), the service makes about 95.15 calls per 1,000 requests. With no extra fee per request, an additional 0.088 failure units per 1,000 calls leaves a small positive minimum saving. At 0.089, some conditions consistent with the evidence yield a saving and others yield a loss.

<a id="prospective-comparison"></a>

## Illustration of a purchasing decision

Suppose a service currently relies on the first site. Each year, one million requests require a supporting passage and qualify for retrieval from a second site. The buyer requires a positive minimum expected saving over each site used alone after integration costs. The following calculation uses the original prices and other assumptions of the language-model illustration. Only the call instruction is visible to the observer.

| Quantity | Calculation | Result |
| --- | --- | ---: |
| Minimum expected saving at the original prices | Per 1,000 eligible requests | 0.008461 failure units |
| Minimum expected saving for the year | 1,000 groups of 1,000 requests × 0.008461 | 8.461 failure units |
| Value at an illustrative cost of $100 per failure | 8.461 × $100 | About $846 |
| Minimum after an additional $1,000 integration cost | $846 − $1,000 | About −$154 |

**The proposed contract falls short of the buyer’s requirement.** The original certificate covers the specified operating charges. The additional integration cost exceeds the minimum saving, so the buyer cannot count on recovering it in the first year. A loss remains possible even though the original calculation supports the rule.

The 8.461 units measure cost. They do not count failures prevented. The conversion assumes that all modeled prices retain their stated ratios to the cost of a failure. The annual volume, dollar amounts and extra integration cost are hypothetical. The calculation includes each charge once and makes no claim about realized savings.

**Value of further evidence.** If the decision depends on how often both sites lack the same passage, a study of the same requests at both sites can narrow the range of possible savings. Separate totals at each site cannot determine that overlap. If even the most favorable credible saving falls below the buyer’s requirement, measuring the overlap more precisely cannot justify the current offer.

<a id="how-would-a-study-work-without-changing-normal-operations"></a>

## Prospective evaluation alongside an existing service

A team can run the proposed rule alongside the current process. This is called a **shadow evaluation**. Operators continue to make the decisions. The study records what the new rule would have done without affecting the service.

Before collecting data, the team specifies the study period, eligible requests, who will judge outcomes, how to handle missing results and when to stop. A comparison needs evidence about both options on the same eligible requests. The observed frequency of simultaneous failures may differ from the frequency in future requests. A claim about future use therefore needs a sampling plan and an analysis of uncertainty.

| Result | Implication for the rule under study |
| --- | --- |
| Supported | The rule meets the stated requirements. The operator still needs evidence that the site matches the assumptions and that every relevant disclosure is covered. |
| Unresolved | The evidence allows both favorable and unfavorable outcomes. More information about errors, delays or records missing at both sites may distinguish them. |
| Excluded | A privacy requirement fails or no allowed pattern of outcomes meets all performance requirements. Any change to the rule or to what observers see needs a new assessment. |

The [prediction study](validation.md) and [application plan](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md) cover a model using fixed features. The [research studies](releases.md) explore other approaches to referral and retrieval. Their examples cannot establish compliance, readiness for deployment or actual savings at another site.

<a id="technical-enquiries"></a>

<a id="how-can-i-discuss-a-proposed-use"></a>

## Technical enquiries

[Public discussions](https://github.com/MohitKumarRostock/CertHead/discussions) are suitable for questions about the method and examples based on synthetic data. Confidential records, credentials, private service addresses and personal details must remain outside public channels. The [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/SECURITY.md) covers suspected security, privacy and certification faults.
