# Assessment of a proposed application

An application assessment begins with a decision the organization can change. Examples include selecting a prediction model, requesting a second opinion or withholding an answer. The comparison requires an existing procedure, a defined population and an agreed consequence for each possible outcome.

## Evidence required for a decision

| Question | Evidence to establish before assessment |
| --- | --- |
| Which action can change? | The current procedure, proposed rule, permitted alternatives and fallback when a result is unavailable |
| Who observes the outcome? | Each recipient, the protected input, the change to that input and all visible messages, actions, timing information and logs |
| Which errors matter? | Definitions of error, absence and delay, the reference standard, the population and the subgroups that require separate protection |
| What would count as an improvement? | Risk limits, review capacity, acceptable delay and costs measured in comparable units for every alternative |
| How reliable are the inputs? | Sampling and reference procedures, evidence for dependence assumptions, missing outcomes and uncertainty in estimated quantities |
| Who authorizes use? | The accountable operator, escalation procedure, expiry conditions and criteria for suspension and reassessment |

[Private prediction](certificates.md) applies when a fixed encoder provides features for a classification or regression model. The [joint assessment](joint.md) applies to a narrower question. Two procedures can provide the same underlying answer, and the proposed rule uses randomized reports to decide whether to call the alternative. A second model that produces different answers can introduce additional error patterns. The current intervention calculation does not cover them.

## Interpretation of cost and uncertainty

A positive saving means that the proposed intervention has lower expected cost than each reference procedure over the specified range of conditions. A saving measured in failure units has a financial interpretation only if the organization justifies the conversion and includes relevant costs. These may include staff time, delays, missed responses and the cost of obtaining evidence.

Suppose the smaller of the two minimum savings is *M* per request and the fixed probability of a call per request is *c*. If an omitted charge adds *u* per request and *v* per call, the remaining minimum saving is *M* − *u* − *cv*. The cost requirement is strict. Equality with zero rules out a claim of uniform savings.

A certificate derived from assumed input bounds remains conditional on those bounds. An estimated overlap between two failures, for example, can be smaller than its true value. A claim about future service performance requires a sampling design and an uncertainty analysis that justify the range used for certification.

The [cost illustration](intervention/cost.html) varies these charges in two examples. The [research and industry evaluation](evaluate.md) provides a local study plan and a route for nonconfidential enquiries.

## Prospective comparison

An initial service study can run alongside the existing procedure while the responsible operator retains control. Before observation, the study plan specifies the comparison period, eligible requests, reference judgments, missing-data rules, outcome measures and criteria for stopping. The assessment records unsuccessful attempts and cases for which evidence is incomplete.

| Result | Implication for the proposed rule |
| --- | --- |
| Supported | The rule satisfies the modeled requirements. The operator still needs evidence that the service matches the model and that all observed channels are covered. |
| Unresolved | Both outcomes remain possible. Information about simultaneous absence, error or delay may distinguish them. |
| Excluded | The proposed rule fails a required condition. A different observation policy or intervention requires a new assessment. |

The [prediction study protocol](validation.md) and [application plan](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md) cover the fixed-encoder experiments. The [research studies](releases.md) describe additional intervention models. Their illustrative results do not establish deployment readiness, compliance or realized financial savings.

## Technical enquiries

[Public discussions](https://github.com/MohitKumarRostock/CertHead/discussions) are suitable for questions about the method and examples based on synthetic data. Confidential records, credentials, private service addresses and personal details must remain outside public channels. The [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/SECURITY.md) covers suspected security, privacy and certification faults.
