<a id="assessment-of-a-proposed-application"></a>

<a id="would-certhead-fit-your-application"></a>

# Assessment of a proposed application

An organization considering an AI service needs to identify the decision it proposes to change, the current procedure and the improvement required to justify the change. CertHead provides separate assessments for selecting a prediction model and for changing how a service obtains evidence. Both require a description of the information that each participant can observe.

<a id="which-comparison-fits-the-decision"></a>

## Choice of comparison

**Model selection.** The [prediction assessment](certificates.md) applies when an existing model converts inputs into numerical features. A smaller model then predicts one of two categories or a number within a specified range. The assessment compares its performance with a reference model and tests two privacy requirements.

**Access to evidence.** The [intervention assessment](joint.md) applies when two sources can provide the same underlying answer but may lack different records. For example, a service may need a supporting record before it can return an answer. The rule uses randomized reports about the availability of that record to decide whether to contact the second source. Each such contact is a **call**. An observer who sees the call may learn that the first source lacks the record. Two language models that generate different answers can also make different errors. That situation needs a different analysis unless the team can justify the shared-answer assumption.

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

For the intervention to qualify, its expected cost must be lower than that of **each source used alone**, even under the least favorable conditions covered by the evidence. One failure unit represents the cost assigned to a failed request. Converting a saving into money requires local estimates of the costs of failures, staff time, delays and access to evidence.

For example, suppose that the smallest saving across both comparisons is 12 units per 1,000 requests. A new fee of 5 units per 1,000 requests leaves 7 units. If the team expects 100 calls per 1,000 requests, an additional fee of 0.07 units per call uses up the remaining 7 units. At that price the rule can break even, so it no longer meets the requirement of a strict saving.

The same calculation applies at other scales. Let *M* denote the smaller of the two minimum savings per request and *c* the probability of a call per request. Let *u* denote an extra fee per request and *v* an extra fee per call. If the rule and call probability stay fixed, the extra expected cost per request is *u* + *cv*. The remaining minimum saving is therefore **M − u − cv**.

The [interactive comparison](intervention/cost.html) shows how the same charges affect two examples. The [study kit](evaluate.md) includes a plan for testing local assumptions.

<a id="prospective-comparison"></a>

## Illustration of a purchasing decision

Suppose a supplier charges for every call to a second site. In the [language-model illustration](language-models.md), the rule makes about 95.15 calls per 1,000 requests on average. The smallest saving at the assumed prices is about 0.008461 times the cost of a failure per 1,000 requests.

At an extra fee of 0.088 failure units per 1,000 calls, the minimum saving remains positive. At 0.089, it becomes negative. The higher fee leaves a saving under some of the assumed conditions and a loss under others. A team comparing suppliers needs to know the fee per call, how often a call will be necessary and how often the supplier can provide a timely answer that the team lacks.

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
