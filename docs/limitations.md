---
title: The scope of a CertHead certificate
description: A certificate identifies the decision, observations and records covered by the evidence. Conclusions about future requests or operational use require additional evidence.
---

<a id="scope-and-limitations"></a>

<a id="what-does-a-certificate-leave-open"></a>

# The scope of a CertHead certificate

A certificate identifies the decision under study, the cases covered by the evidence and the information visible to each recipient. These conditions determine which conclusions can be transferred to a proposed application. For instance, a prediction model may meet an overall performance requirement while missing most positive cases in one group. Similarly, a decision to consult a second source may reduce expected cost at one price and increase it at another.

| Assessment | Conclusion under the stated assumptions | Questions requiring additional evidence |
|---|---|---|
| [Scheduled prediction](certificates.md) | One prediction model meets all nine requirements on a specified set of records under the stated privacy mechanisms. | Future performance, outcomes in each group, peak review demand and protection of data used to train the encoder |
| [Decision to consult a second source](joint.md) | A fixed rule meets the risk and cost requirements across all distributions consistent with the evidence. It also limits what the specified recipient can learn. | Accuracy of the inputs, actual delays, privacy of text and repeated disclosures, and financial return |

Fairness across groups, resilience to conditions outside the study, safety in autonomous operation and regulatory compliance require separate evaluations. In a supervised pilot, people remain responsible for decisions. The study plan identifies who handles a case when the service withholds a prediction, what other evidence is available and how reviewers check it.

<a id="what-does-an-unresolved-result-mean"></a>

<a id="inconclusive-and-unresolved-results"></a>

<a id="why-might-the-evidence-leave-a-question-open"></a>

<a id="when-the-evidence-cannot-settle-a-decision"></a>

## Statistical uncertainty and incomplete evidence

**Uncertainty in a measured quantity.** Suppose a prediction model must have risk at most 0.10. An interval from 0.08 to 0.12 includes values on both sides of the threshold. The result is **inconclusive**. The model cannot qualify in that evaluation, and the operator follows the alternative procedure specified in the study plan.

**Uncertainty about dependence.** A service may consult a second source when it lacks a supporting record. This intervention may meet the privacy requirement while its benefit depends on how often both sources lack the same record. If the risk and cost requirements hold under some distributions consistent with the evidence and fail under others, the decision is **unresolved**. A verified calculation can establish this uncertainty exactly.

Additional observations of each source in isolation may leave the frequency of simultaneous failures undetermined. Observations of both sources on the same requests, or more precise evidence about delays, may narrow the range of possible outcomes. If the inputs contradict one another, the software cannot issue a decision.

**An unmeasured characteristic.** If the records omit the type of defect, grouping parts by prediction score cannot establish the fraction of defects detected for any particular type. The [experimental safeguards](assurance.md) and [retrospective results](evidence.md#five-completed-industrial-cohorts) illustrate which groups can be assessed from the available summaries.

<a id="questions-to-settle-before-a-pilot"></a>

<a id="what-should-a-team-settle-before-a-pilot"></a>

## Evidence required before a pilot

The proposed service must satisfy the assumptions of the assessment. For example, the intervention studied in CertHead 2.2.0 assumes that two sources can supply the same underlying answer. Two language models that generate different answers may violate that assumption even if their measured error rates are equal.

| Design consideration | Evidence and implications |
|---|---|
| Unit of protection | One record may describe an individual item or measurement. Protecting all records associated with a person or machine requires further privacy accounting. |
| Fixed encoder | The encoder converts inputs to features. Training it on protected data or adjusting thresholds after examining those data can invalidate the analysis. The study needs an independent record of preprocessing, thresholds and weights. |
| Reference procedure | Differences in available inputs can account for a difference in risk. The study should identify the inputs available to each model and include the procedure currently in use. |
| Completeness of outcomes | Excluding records without known outcomes can change the population represented and invalidate privacy assumptions. A scheduled evaluation requires the full set. The team must preserve the privacy ledger even if the evaluation stops. |
| Rare outcomes | Few positive cases can leave the fraction of positives detected uncertain. Few negative cases can leave the false positive rate uncertain. The plan specifies sample sizes for both classes and a response to inconclusive findings. |
| Expiry of permission | The service must withhold predictions until a new evaluation authorizes a model. A past report or a restored database cannot establish current permission. |
| Information visible to recipients | The instruction to consult a second source, the source’s identity and the answer can reveal different facts. A privacy guarantee for the instruction alone leaves the rest of the exchange unassessed. |
| Costs | Fees for delays, review or integration can eliminate an expected saving. Comparing alternatives requires a common unit and evidence for each cost. |

<a id="interpretation-of-risk"></a>

<a id="does-low-average-risk-mean-every-prediction-is-accurate"></a>

## Average risk, individual errors and future performance

The seven performance bounds for scheduled prediction describe fixed evaluation sets. Prediction risk averages squared errors over records and possible randomized messages. The squared error of an individual prediction can exceed a bound on this average. Performance in other periods, at other sites or within individual groups requires separate evidence.

The magnitude of an improvement also depends on the reference model. A candidate with risk 0.08 reduces risk by 20% relative to a model with risk 0.10. If the reference model has risk 0.08, the relative improvement is zero even though the candidate is unchanged.

Expected workload measures the average fraction of cases flagged for review. Estimating the maximum queue length or the probability of missing a deadline also requires information about arrival times, review durations and unfinished work.

The mathematical framework separately considers independent samples from a population and uniform samples drawn without replacement from a fixed dataset with binary labels. Ordering measurements by date establishes neither sampling design.

<a id="integration-boundaries"></a>

<a id="which-conditions-must-the-operator-maintain"></a>

## Conditions for operating a service

Scheduled evaluations in v2.1.0 and v2.2.0 divide one encoder feature into two to four intervals. A normalized score of at least 0.5 triggers review. For numerical prediction within a specified range, a true value at or above the midpoint defines a positive case. The simultaneous performance guarantee covers at most five evaluation periods. Extending the study to a sixth period, changing the intervals or selecting a different threshold requires reassessment of the rules and their bounds.

The local HTTP interface connects trusted processes on one computer. The site is responsible for any network deployment, reliable timekeeping, protection against database rollback, verification of sensor data, access controls and operator training. The evaluation includes no independent security review or regulatory approval. The [historical simulation](wind.md) sent no commands to equipment.
