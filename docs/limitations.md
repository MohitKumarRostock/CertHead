# Scope and limitations

A CertHead certificate applies to a specified decision, population, privacy mechanism and observation. Its interpretation depends on the evidence available for that decision.

| Assessment | What the evidence can establish | What requires separate evidence |
|---|---|---|
| [Scheduled prediction](certificates.md) | A head meets all nine requirements on a specified set of records under the stated privacy mechanisms. | Future performance, subgroup outcomes, service capacity and protection of the data used to train the encoder. |
| [Joint intervention](joint.md) | A fixed rule meets the risk and cost requirements across all compatible distributions and respects the observation limit. | Accuracy of the case and agreement, actual service delays, privacy of text and repeated disclosures, and financial return. |

Neither assessment establishes fairness across groups, robustness to shifts outside the stated model, safety in autonomous operation or regulatory compliance.

In a supervised pilot, people retain responsibility for decisions. The study plan identifies who reviews cases when the service withholds a prediction, which alternative information is available and how reviewers verify it.

<a id="what-does-an-unresolved-result-mean"></a>

## Inconclusive and unresolved results

A prediction requirement is **inconclusive** when the evidence cannot establish whether the head meets it. A risk interval from 0.08 to 0.12 includes values on both sides of the 0.10 limit. The model cannot qualify in that evaluation. The operator records the requirement and uses the planned alternative procedure.

An intervention assessment is **unresolved** when privacy holds and the compatible distributions include both a passing and a failing distribution. A verified record can establish this conclusion exactly. Additional evidence about dependence or delay may narrow the set of distributions. Inconsistent inputs yield no decision.

A different limitation arises when the released statistics omit a group of interest. For example, if the records contain no labels for defect type, grouping parts by predicted score cannot establish recall for a particular type of defect. The [experimental safeguards](assurance.md) and [retrospective results](evidence.md#five-completed-industrial-cohorts) illustrate which group comparisons the available statistics support.

## Questions to settle before a pilot

| Question | Implication for the study |
|---|---|
| What is the unit of privacy? | A record can represent one item or measurement. Protecting all records linked to a person or machine requires further privacy accounting. |
| Is the encoder fixed? | Training the encoder on protected data or adjusting thresholds after inspecting those data can invalidate the analysis. A reproducible study identifies preprocessing, thresholds and model weights against an independently retained record. |
| Does the reference model represent current practice? | A difference in risk may reflect different inputs. A useful comparison identifies the inputs available to each model and includes the procedure currently in use. |
| Are labels available for every planned record? | Omitting unlabeled records can change the population represented and invalidate the privacy assumptions. Scheduled evaluations require complete sets. An incomplete set cannot justify a decision, and the privacy ledger must be preserved. |
| Can the study resolve rare events? | Few positive cases can leave recall inconclusive. Few negative cases can leave the false positive rate inconclusive. The plan needs a sample size for each class and a review procedure if a rate remains uncertain. |
| What happens when authorization expires? | The service must withhold predictions until another evaluation authorizes a model. A previous report or a restored database cannot establish current permission. |
| Which actions can a recipient observe? | A call instruction, a supplier identity and a response can reveal different information. A privacy bound for the instruction alone does not cover the full exchange. |
| Which costs can change the decision? | A positive modeled saving can disappear under additional delay, review or integration costs. The comparison needs a common unit and evidence for each cost assumption. |

## Interpretation of risk

The seven performance bounds for scheduled prediction describe fixed evaluation sets. Prediction risk averages squared error over randomized messages and records. An individual squared error can exceed the upper bound on this average. The results leave future periods, other sites and individual subgroups undetermined.

The expected workload is the mean fraction of cases flagged for review. To estimate peak queue size or the probability of missing a deadline, a site also needs information about arrivals, review times and unfinished work. Similarly, a decline in relative risk reduction can result from a decrease in the reference model’s risk even if the candidate’s risk stays constant.

The mathematical framework also covers independent samples from a population and fixed datasets with binary labels evaluated by uniform sampling without replacement. Placing industrial measurements in chronological order does not establish either sampling design.

## Integration boundaries

The local HTTP interface supports trusted processes on one computer. The site is responsible for any network deployment, reliable timekeeping, protection against database rollback, verification of sensor data, access controls and operator training. The evaluation presented here includes no independent security review or regulatory approval. The [historical simulation](wind.md) issued no commands to equipment.

Scheduled evaluations in v2.1.0 and v2.2.0 use one encoder feature divided into two to four intervals and at most five evaluation periods. A normalized score of at least 0.5 triggers review. For regression, the midpoint of the specified target range defines the positive class. A sixth evaluation falls outside the simultaneous coverage calculation. Changing the feature intervals, decision threshold or schedule requires an assessment of the proposed family of prediction rules and its bounds.
