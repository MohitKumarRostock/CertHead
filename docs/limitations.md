# Scope and limitations

CertHead evaluates the performance of a task-specific prediction model and the privacy guarantees of the mechanisms used to train, evaluate and apply it. The certificates apply to the specified model, datasets and decision rules. They do not establish fairness across groups, robustness to changes in the data distribution, safety in autonomous operation or regulatory compliance.

The privacy guarantees cover task-specific training, evaluation and inference. They exclude the training of the pretrained encoder. A privacy review must specify the protected record, the information released and the processes that can read the original data.

In a supervised pilot study, human operators retain control of the equipment. The study plan should specify who reviews cases when CertHead withholds a prediction, which alternative measurements are available and how operators verify those measurements.

## What does an unresolved result mean?

A requirement is inconclusive when the available evidence cannot establish whether the model meets it. For example, if the risk interval extends from 0.08 to 0.12, it includes values on both sides of the 0.10 limit. The model cannot qualify on that evaluation. The operator should record the unresolved requirement and use the planned alternative procedure.

A different limitation arises when the released statistics omit a group of interest. For example, if the records contain no labels for defect type, grouping parts by predicted score cannot establish recall for a particular type of defect. The [experimental safeguards](assurance.md) and [retrospective results](evidence.md#five-completed-industrial-cohorts) illustrate which group comparisons the available statistics support.

## Questions to settle before a pilot

| Question | Implication for the study |
|---|---|
| What is the unit of privacy? | A record can represent one item or measurement. Protecting all records linked to a person or machine requires further privacy accounting. |
| Is the encoder genuinely fixed? | Training the encoder on protected data or adjusting feature thresholds after inspecting those data can invalidate the analysis. Record the exact preprocessing steps, feature thresholds and model weights under an identifier that the site can verify independently. |
| Can the site justify the reference model? | A reduction in risk may reflect a difference in the inputs available to the two models. Identify those inputs and include a comparison with the model currently in use. |
| Are labels available for every planned record? | Omitting unlabeled records can change which cases the evaluation represents and invalidate the privacy assumptions. The scheduled procedure requires complete evaluation sets. Reject an incomplete set and preserve the privacy ledger. |
| How are rare events handled? | Few positive cases can leave recall inconclusive. Few negative cases can have the same effect on the false positive rate. Plan the sample size for each class and specify who will review cases if a rate remains inconclusive. |
| What happens when authorization expires? | The service must stop issuing predictions until another evaluation authorizes a model. A report from an earlier evaluation or a restored database cannot establish current permission. |

## Interpretation of risk

The seven performance bounds describe fixed evaluation sets. They average over the randomization used to produce a prediction. An individual prediction can have a larger error than the bound on mean squared error. The results also leave performance in future periods, at other sites and within individual subgroups undetermined.

The expected workload is the mean fraction of cases flagged for review. To estimate peak queue size or the probability of missing a deadline, a site also needs information about arrivals, review times and unfinished work. Similarly, a decline in relative risk reduction can result from a decrease in the reference model’s risk even if the candidate’s risk stays constant.

The mathematical framework also covers independent samples from a population and fixed datasets with binary labels evaluated by uniform sampling without replacement. Placing industrial measurements in chronological order does not establish either sampling design.

## Integration boundaries

The local HTTP interface supports trusted processes on one computer. The site is responsible for any network deployment, reliable timekeeping, protection against database rollback, verification of sensor data, access controls and operator training. The supplied code has no independent security review or regulatory approval. The industrial simulation issued no commands to equipment.

The scheduled evaluations in v2.1.0 use one encoder feature divided into two to four intervals and at most five evaluation periods. A normalized prediction score of at least 0.5 triggers review. For regression, the midpoint of the specified target range defines the positive class. A sixth evaluation falls outside the simultaneous coverage calculation. Changing the feature intervals, decision threshold or schedule requires checking the family of prediction rules and deriving the bounds for the proposed design.
