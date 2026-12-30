---
title: The scope of a CertHead certificate
description: Evidence for a pilot, the difference between uncertain findings and failed requirements, and the limits of conclusions about new cases.
---

<a id="scope-and-limitations"></a>

<a id="what-does-a-certificate-leave-open"></a>

# The scope of a CertHead certificate

A certificate records which decision was assessed, which cases the evidence covers and what the observer could learn. These details determine how a team may use the result. A model can meet the overall requirements and miss most cases in one group. A rule for requesting help can reduce expected cost at one price and increase it at another.

| Assessment | What a positive result establishes | What still needs evidence |
|---|---|---|
| [Scheduled prediction](certificates.md) | One prediction model meets all nine requirements on a specified set of records under the stated privacy mechanisms. | Future performance, outcomes in each group, peak review demand and protection of data used to train the encoder |
| [Decision to seek help](joint.md) | A fixed rule satisfies risk and cost limits across all distributions consistent with the evidence. It also limits what the specified recipient can learn. | Accuracy of the inputs, actual delays, privacy of text and repeated disclosures, and financial return |

Neither assessment establishes fairness across groups, resilience to changes outside the model, safety in autonomous operation or regulatory compliance. In a supervised pilot, people remain responsible for decisions. The study plan identifies who handles a case when the service withholds a prediction, what other evidence is available and how reviewers check it.

<a id="what-does-an-unresolved-result-mean"></a>

<a id="inconclusive-and-unresolved-results"></a>

<a id="why-might-the-evidence-leave-a-question-open"></a>

## When the evidence cannot settle a decision

**Uncertainty in a measured quantity.** Suppose a prediction model must have risk at most 0.10. An interval from 0.08 to 0.12 includes both acceptable and unacceptable values. The result is **inconclusive** and the model cannot qualify in that evaluation. The operator records the finding and follows the planned alternative.

**Uncertainty about which events occur together.** A rule for seeking help can meet the privacy limit while its benefit depends on how often both sources lack an answer. If some patterns consistent with the evidence pass the risk and cost tests while others fail, the decision is **unresolved**. A verified calculation can establish this conclusion exactly.

In this situation, collecting more counts for each source separately may leave the key question unanswered. Observations of both sources on the same requests, or better evidence about delays, may narrow the possibilities. Inconsistent inputs yield no decision.

**A missing attribute.** If records omit defect type, grouping parts by predicted score cannot establish what fraction of defects of a particular type the model finds. The [experimental safeguards](assurance.md) and [retrospective results](evidence.md#five-completed-industrial-cohorts) show which groups a study can assess from the available summaries.

<a id="questions-to-settle-before-a-pilot"></a>

<a id="what-should-a-team-settle-before-a-pilot"></a>

## Evidence required before a pilot

The first question is whether the proposed service fits the assessment. For example, the rule for requesting help assumes that two sources can supply the same underlying answer. Two language models that independently generate different answers may violate that assumption even if their measured error rates are equal.

| Question | Why it matters |
|---|---|
| What information needs protection? | One record may describe one item or measurement. Protecting all records linked to a person or machine requires further privacy accounting. |
| Does the encoder stay fixed? | The encoder converts inputs to features. Training it on protected data or adjusting thresholds after seeing those data can invalidate the analysis. The study needs an independent record of preprocessing, thresholds and weights. |
| Does the comparison reflect current practice? | Different inputs alone can explain a difference in risk. A useful study records which inputs each model can use and includes the procedure in current use. |
| Will every planned record have a known outcome? | Dropping unlabeled records can change the population represented and invalidate privacy assumptions. A scheduled evaluation needs the complete set. The team must preserve the privacy ledger even if the evaluation stops. |
| Are there enough examples of rare outcomes? | Too few positive cases can leave recall uncertain. Too few negative cases can leave the false positive rate uncertain. The plan needs sample sizes for both classes and a response to inconclusive results. |
| What happens when permission expires? | The service must withhold predictions until a new evaluation authorizes a model. An old report or a restored database cannot establish current permission. |
| What can a recipient see? | A call instruction, the identity of the source and an answer can reveal different facts. Privacy for the instruction alone leaves the rest of the exchange unassessed. |
| Which costs could change the conclusion? | Delay, review or integration charges can remove a modeled saving. Comparing alternatives requires a common unit and evidence for each cost. |

<a id="interpretation-of-risk"></a>

<a id="does-low-average-risk-mean-every-prediction-is-accurate"></a>

## Average risk, individual errors and future performance

The seven performance bounds for scheduled prediction describe fixed evaluation sets. Prediction risk averages squared errors across records and possible random messages. The squared error for one prediction can exceed the bound on the average. Results for the whole set leave other periods, sites and individual groups undetermined.

The size of an improvement also depends on the reference. A candidate with risk 0.08 improves by 20% on a model with risk 0.10. If the reference risk falls to 0.08, the relative improvement disappears even though the candidate is unchanged.

The expected workload is the average fraction of cases flagged for review. To estimate peak queue size or the chance of missing a deadline, a site also needs arrival times, review durations and unfinished work.

The mathematical framework separately considers independent samples from a population and uniform samples drawn without replacement from a fixed dataset with binary labels. Ordering measurements by date establishes neither sampling design.

<a id="integration-boundaries"></a>

<a id="which-conditions-must-the-operator-maintain"></a>

## Conditions for operating a service

The scheduled evaluations in v2.1.0 and v2.2.0 divide one encoder feature into two to four intervals. A normalized score of at least 0.5 triggers review. For numerical prediction within a specified range, a true value at or above the midpoint defines a positive case. The guarantee that all performance bounds hold together covers at most five evaluation periods. A sixth period, different intervals or a new threshold requires a fresh assessment of the rules and their bounds.

The local HTTP interface connects trusted processes on one computer. The site is responsible for any network deployment, reliable timekeeping, protection against database rollback, verification of sensor data, access controls and operator training. The evaluation includes no independent security review or regulatory approval. The [historical simulation](wind.md) sent no commands to equipment.
