# Scientific foundations

A prediction can disclose information about its input. An intervention based on the prediction can reveal further information and change the outcome. CertHead assesses each decision by specifying the protected input, what a recipient observes, the loss and the population to which that loss applies.

## Private prediction with a fixed encoder

[Kumar and Kargaran](https://arxiv.org/abs/2612.36569v1) study the prediction risk attainable from fixed features when the message sent to the recipient must satisfy a privacy constraint.

An **encoder** maps an input to a vector of features. Its parameters remain fixed while the system learns a task-specific prediction rule, called a **prediction head**. The head assigns an index to the feature vector. At inference, the device uses *randomized response* to transmit either that index or an alternative with specified probabilities. A decoder converts the transmitted index into a prediction.

The distribution of the transmitted index determines both the local privacy guarantee and the expected prediction error. A separate mechanism protects the records used to develop and evaluate the prediction head by adding noise to summary statistics. The [nine prediction requirements](certificates.md) in CertHead v2.2.0 retain both mechanisms from v2.1.0.

## Joint assessment of an intervention

A service may seek an alternative when the primary procedure cannot supply an answer. A timely substitution can recover a missing answer. It can also replace a correct answer with an unavailable one. The marginal absence rates alone therefore need not determine whether substitution helps.

The [joint assessment](joint.md) in v2.2.0 evaluates a fixed rule across distributions consistent with the evidence. The risk and cost calculation determines whether all, some or none of these distributions meet every performance requirement. A separate calculation bounds what one recipient can infer from the specified observation when one primary absence indicator changes. Support requires both uniform performance and the privacy bound. Disclosing the supplier can violate privacy even when the rule meets every performance requirement.

<a id="from-a-theorem-to-a-service-decision"></a>

## How risk bounds inform authorization decisions

A bound on prediction risk for a fixed set of measurements describes the expected loss on those measurements. Extending the bound to a population requires assumptions about how the measurements were sampled. Permission to issue a prediction also depends on the application’s authorization policy.

| Source | Question | Scope |
|---|---|---|
| Scientific framework | How do privacy-preserving model selection and randomized prediction affect risk? | The risk bounds depend on the sampling method, the family of prediction rules and the privacy mechanisms. |
| Scheduled prediction assessment | Does a single prediction head meet [all nine requirements](certificates.md) in one evaluation? | The bounds concern specified sets of labeled records. The service checks authorization for each request. |
| [Joint intervention assessment](joint.md) | Does one fixed rule meet the privacy, risk and cost requirements? | The conclusion depends on the declared observation, operating conditions and bounds on the unknown dependence between errors and absences. |
| [Experimental evaluation](assurance.md) | Can performance vary across groups or review demand exceed capacity? | Separate prototype tests examined these risks, changes to the encoder, suspension after a restart and record reuse. These tests fall outside the nine prediction requirements. |

<a id="choose-the-claim-first"></a>

## Which sampling assumptions does each guarantee require?

The following designs address different questions about private prediction. Each specifies how to allocate records to training and evaluation.

| Question | Python interface | Required study design |
|---|---|---|
| What is the expected loss on another observation drawn from the same population? | `fit_and_certify` | All training and evaluation observations are independent draws from the same distribution. The prediction head is fixed before evaluation. |
| On a fixed dataset with binary labels, could training reduce the risk of a public reference model by a specified amount? | `fit_pool` | The study specifies the reference model and required gain in advance. CertHead draws a uniform sample without replacement for evaluation. The result determines whether CertHead may read the remaining records for training. |
| Does one head satisfy all nine requirements on a fixed, labeled dataset? | `Task` and `Renewal` | The study specifies the data splits and evaluation schedule in advance. Each record belongs to one split. Each scheduled evaluation releases one set of differentially private summary statistics. |

The [wind study](wind.md) assigned measurements to periods in chronological order and simulated delays in receiving labels. The resulting bounds describe the records in each period. Chronological separation alone establishes neither independence nor a common distribution. The results leave accuracy in the following month undetermined.

<a id="the-prediction-being-assessed"></a>

## Expected squared error under randomized response

Each leaf of a decision tree represents a region of the feature space. The device locates the leaf containing the input’s feature vector and looks up the index assigned to that leaf. Randomized response produces one output index, also called a **symbol**. The public decoder converts this symbol to a score. In scheduled evaluations, the score also determines whether to flag the case for review.

For one record, let *y* denote the normalized target and *s* the random decoded score. Let *μ* = E[*s*] and *ν* = E[*s*²], where the expectation averages over randomized response with the input fixed. Expanding the square and taking expectations gives the loss for this record.

**E[(*y* − *s*)²] = *y*² − 2*μ* *y* + *ν*.**

The squared error of the mean score omits the variance *ν* − *μ*². For example, suppose the target is 1 and the model predicts 1 with probability 0.8 and 0 with probability 0.2. The expected squared error is 0.20. The mean score is 0.8, whose squared error is 0.04. The variance of 0.16 accounts for the difference.

The term *y*² is the same for every candidate evaluated on that record. For a given candidate, *μ* and *ν* are constant within a leaf. Summing the remaining terms over a leaf therefore requires only the number of records and the sum of their targets. CertHead can compare many heads using one release of noisy summary statistics. The calculation uses the probabilities of the possible messages and requires no inference requests.

<a id="trace-a-result-to-its-implementation"></a>

## Mathematical results and their implementation

The section and theorem numbers in the table refer to [Kumar and Kargaran, version 1](https://arxiv.org/abs/2612.36569v1). Module paths are relative to `src/certhead/`.

| Scientific result | Implementation | Calculation |
|---|---|---|
| §2, randomized decoding and squared risk | `optimizer.moments`, `privacy.randomize` | The first function computes the moments of the decoded score. The second draws a message from the specified response distribution. |
| §3, Propositions 3.1 and 3.2 | `statistics.release`, `statistics.solve` | The optimizer uses noisy sums to select which branches to retain in a fixed public decision tree. It minimizes the specified training objective over the permitted trees and the finite set of decoders. |
| §4, Theorem 4.1 and Proposition 4.2 | `population.replay`, `bounds.grid_allowance` | The bounds distinguish error from model selection and error from approximating decoder values on a grid. Extending the comparison to other predictors requires assumptions about the available decoder values and the information retained by the features. |
| §5, Theorems 5.1 and 5.2 and Proposition 5.3 | `population`, `comparison` | An independent evaluation sample supports bounds on the reduction in risk relative to a model with one leaf. The privacy calculation assumes fixed data splits. |
| §6, Theorem 6.1 | `pool.fit_pool`, `paired.paired_rules` | The evaluation sample determines whether to use the remaining records for training. Both decision rules assume uniform sampling without replacement from a fixed dataset with binary labels. |
| §7 and Appendix F, numerical error | `statistics`, `privacy`, `bounds` | The software releases integer statistics and widens the bounds to account for numerical error. The scheduled evaluations use a separate integer scale and a joint bound on the errors in the released statistics. |

<a id="what-the-industrial-workflow-adds"></a>

## Screening and model selection across scheduled evaluations

Screening uses a separate set of records to assess whether the best rule in the comparison family can reduce prediction risk by at least 5% relative to the public reference model. A positive result permits training. Qualification requires a fitted head to meet all nine requirements on a separate evaluation set.

In the scheduled evaluations, the prediction head divides one encoder feature into two to four fixed intervals. Each interval receives an index. A candidate uses two or three indices, each assigned to at least one interval. For each such assignment, `operations_math.fit_candidates` fits a decoder using public reference statistics and differentially private training statistics. The feature interval boundaries remain fixed during fitting. The general tree algorithm also allows branches to be pruned.

The service flags a case for review when the normalized score is at least 0.5. For each candidate fitted by this procedure, only the highest score meets that threshold.

The candidate list is fixed before evaluation. CertHead uses the same confidence intervals for the evaluation statistics to bound performance for every candidate. Whenever the intervals contain all the corresponding values before noise was added, the performance bounds hold simultaneously. The coverage statement therefore remains valid after selection from this list. A guarantee for one model chosen before evaluation would leave selection on the evaluation results unaccounted for.

The [nine certificates](certificates.md), paired cost comparisons, workload limit, expiry of authorization and simulated label delays belong to the software assessment. Interpreting a result requires the software version, sampling design and records used at each stage.

## Scientific citation

Mohit Kumar and Somayeh Kargaran (2026). [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). arXiv:2612.36569v1. [Preprint DOI](https://doi.org/10.48550/arXiv.2612.36569).

The [authors’ reference implementation](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc) preserves the code and numerical results cited in the paper. The preprint DOI identifies the scientific work. The CertHead release identifier specifies the software used in an application.
