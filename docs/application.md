<a id="assessment-of-a-proposed-application"></a>

# Would CertHead fit your application?

Consider a service that checks whether a document supports an answer. A missing document can leave the request unanswered. A second site may hold a copy, but contacting it costs time and may reveal that the first site is missing something. Before measuring success, the team has to decide **which action it could change** and **what would count as an improvement**.

## Which comparison fits the decision?

**Choosing a model.** The [prediction assessment](certificates.md) applies when an existing model converts inputs into numerical features. A smaller model then predicts one of two categories or a number within a specified range. The assessment compares its performance with a reference model and tests two privacy requirements.

**Asking for help.** The [intervention assessment](joint.md) applies when two sources can provide the same underlying answer but may lack different records. A rule uses partly randomized signals to decide whether to contact the second source. Two language models that generate different answers can also make different errors. That situation needs a different analysis unless the team can justify the shared-answer assumption.

<a id="evidence-required-for-a-decision"></a>

## What evidence would a team need?

| Question | What to record |
| --- | --- |
| What happens today? | Who makes the decision, what the alternative would change and what happens when no answer is available. |
| Who can learn what? | The fact to protect and the information visible to each recipient, including messages, actions, response times and logs. |
| Which outcomes matter? | What counts as wrong, missing or late, how to judge the answer and which groups need separate assessment. |
| What counts as improvement? | Acceptable error rates, available review time, the cost of each action and the smallest benefit worth pursuing. |
| How reliable is the evidence? | How cases were selected, who checked the answers, which results are missing and how precisely the team can estimate the frequency of overlapping failures. |
| Who decides whether to proceed? | The responsible operator, when permission expires and how to stop, escalate or reassess the service. |

<a id="interpretation-of-cost-and-uncertainty"></a>

## How much can a call cost before the advantage disappears?

The rule has to cost less than **each source used alone**, even under the least favorable conditions covered by the evidence. One failure unit represents the cost assigned to a failed request. Converting a saving into money requires local estimates of the costs of failures, staff time, delays and access to evidence.

For example, suppose that the smallest saving across both comparisons is 12 units per 1,000 requests. A new fee of 5 units per 1,000 requests leaves 7 units. If the team expects 100 calls per 1,000 requests, an additional fee of 0.07 units per call uses up the remaining 7 units. At that price the rule can break even, so it no longer meets the requirement of a strict saving.

The same calculation applies at other scales. Let *M* denote the smaller of the two minimum savings per request and *c* the probability of a call per request. Let *u* denote an extra fee per request and *v* an extra fee per call. If the rule and call probability stay fixed, the extra expected cost per request is *u* + *cv*. The remaining minimum saving is therefore **M − u − cv**.

The [interactive comparison](intervention/cost.html) shows how the same charges affect two examples. The [study kit](evaluate.md) includes a plan for testing local assumptions.

<a id="prospective-comparison"></a>

## Illustration of a purchasing decision

Suppose a supplier charges for every call to a second site. In the [language-model illustration](language-models.md), the rule makes about 95.15 calls per 1,000 requests on average. The smallest saving at the assumed prices is about 0.008461 times the cost of a failure per 1,000 requests.

At an extra fee of 0.088 failure units per 1,000 calls, the minimum saving remains positive. At 0.089, it becomes negative. The same rule could still help under some conditions. A team comparing suppliers needs to know the fee per call, how often a call will be necessary and how often the supplier can provide a timely answer that the team lacks.

## How would a study work without changing normal operations?

A team can run the proposed rule alongside the current process. This is called a **shadow evaluation**. Operators continue to make the decisions. The study records what the new rule would have done without affecting the service.

Before collecting data, the team specifies the study period, eligible requests, who will judge outcomes, how to handle missing results and when to stop. A comparison needs evidence about both options on the same eligible requests. A sample may understate how often failures coincide. A claim about future use therefore needs a sampling plan and an analysis of uncertainty.

| Result | Implication for the rule under study |
| --- | --- |
| Supported | The rule meets the stated requirements. The operator still needs evidence that the site matches the assumptions and that every relevant disclosure is covered. |
| Unresolved | The evidence allows both favorable and unfavorable outcomes. More information about errors, delays or coinciding gaps may distinguish them. |
| Excluded | A privacy requirement fails or no allowed pattern of outcomes meets all performance requirements. Any change to the rule or to what observers see needs a new assessment. |

The [prediction study](validation.md) and [application plan](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md) cover a model using fixed features. The [research studies](releases.md) explore other rules for seeking assistance. Their examples cannot establish compliance, readiness for deployment or actual savings at another site.

<a id="technical-enquiries"></a>

## How can I discuss a proposed use?

[Public discussions](https://github.com/MohitKumarRostock/CertHead/discussions) are suitable for questions about the method and examples based on synthetic data. Confidential records, credentials, private service addresses and personal details must remain outside public channels. The [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/SECURITY.md) covers suspected security, privacy and certification faults.
