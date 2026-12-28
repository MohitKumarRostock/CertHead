# Scientific foundations

How accurately can a model predict a target from a fixed set of features if its prediction must protect the input? Mohit Kumar and Somayeh Kargaran study this question in [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1).

An **encoder** maps an input to a vector of features. The encoder’s parameters remain fixed while CertHead learns a task-specific prediction rule, called a **prediction head**. At inference, the head assigns an index to the feature vector. The device uses *randomized response* to send the assigned index or one of the alternatives with specified probabilities. A decoder maps the transmitted index to a prediction.

Randomized response provides local differential privacy for the input. It also affects the expected prediction error because the same input can produce different predictions. A separate mechanism adds noise to summary statistics to provide central differential privacy for the records used in model selection and evaluation. CertHead v2.1.0 uses both mechanisms in its [nine checks](certificates.md).

<a id="from-a-theorem-to-a-service-decision"></a>

## How risk bounds inform authorization decisions

A bound on prediction risk for a fixed set of measurements describes the expected loss on those measurements. Extending the bound to a population requires assumptions about how the measurements were sampled. Permission to issue a prediction also depends on the application’s authorization policy.

| Source | Question | Scope |
|---|---|---|
| Scientific framework | How do privacy-preserving model selection and randomized prediction affect risk? | The risk bounds depend on the sampling method, the family of prediction rules and the privacy mechanisms. |
| CertHead v2.1.0 | Does one prediction head meet [all nine requirements](certificates.md) in a given evaluation? | Each evaluation uses a specified set of labeled records. The service checks authorization on each prediction request. |
| [Experimental evaluation](assurance.md) | Can performance vary across groups? Can review demand exceed capacity? | A separate prototype also tested whether the encoder remained fixed, whether a suspension survived a restart and whether a record had already been used. These tests fall outside the nine certificates. |

<a id="choose-the-claim-first"></a>

## Which sampling assumptions does each guarantee require?

The question of interest determines which records to collect and how to allocate them to training and evaluation.

| Question | Python interface | Required study design |
|---|---|---|
| What is the expected loss on another observation drawn from the same population? | `fit_and_certify` | All training and evaluation observations are independent draws from the same distribution. The prediction head is fixed before evaluation. |
| On a fixed dataset with binary labels, could training reduce the risk of a public reference model by a specified amount? | `fit_pool` | The study specifies the reference model and required gain in advance. CertHead draws a uniform sample without replacement for evaluation. The result determines whether CertHead may read the remaining records for training. |
| Does one head satisfy all nine requirements on a fixed, labeled dataset? | `Task` and `Renewal` | The study specifies the data splits and evaluation schedule in advance. Each record belongs to one split. Each scheduled evaluation releases one set of differentially private summary statistics. |

The wind study assigned measurements to periods in chronological order and simulated delays in the delivery of labels. The study supports conclusions about the records in each period. Separating records by time does not establish that measurements are independent or follow the same distribution. The results therefore cannot establish accuracy for the following month.

<a id="the-prediction-being-assessed"></a>

## Expected squared error under randomized response

Each leaf of a decision tree represents a region of the feature space. The device locates the leaf containing the input’s feature vector and looks up the index assigned to that leaf. Randomized response produces one output index, also called a **symbol**. The public decoder converts this symbol to a score. In scheduled evaluations, the score also determines whether to flag the case for review.

Let *y* denote the normalized target and *s* the decoded score. For a fixed input, let *μ* be the mean of *s* and *ν* the mean of *s*² over the possible outcomes of randomized response. Expanding the square gives the expected loss for this record.

**E[(*y* − *s*)²] = *y*² − 2*μy* + *ν*.**

Computing the loss from the mean prediction alone would omit the variance, *ν* − *μ*². Suppose the target is 1 and the model predicts 1 with probability 0.8 and 0 with probability 0.2. Only the second outcome contributes to the error, so the expected squared loss is 0.20. The mean prediction is 0.8, whose squared error is 0.04. The difference of 0.16 is the variance of the prediction.

The term *y*² is the same for every candidate evaluated on that record. For a given candidate, *μ* and *ν* are constant within a leaf. Summing the remaining terms over a leaf therefore requires only the number of records and the sum of their targets. CertHead can compare many heads using one release of noisy summary statistics. The calculation uses the probabilities of the possible messages and requires no inference requests.

## Trace a result to its implementation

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

Screening examines a separate set of records. It tests whether the best rule in the comparison family can reduce prediction risk by at least 5% relative to the public reference model. A positive result permits training. The fitted model must still meet the workload limit and all other requirements on separate evaluation records.

In the scheduled evaluations, the prediction head divides one encoder feature into two to four fixed intervals. Each interval receives an index. A candidate uses two or three indices, each assigned to at least one interval. For each such assignment, `operations_math.fit_candidates` fits a decoder using public reference statistics and differentially private training statistics. The feature interval boundaries remain fixed during fitting. The general tree algorithm also allows branches to be pruned.

The service flags a case for review when the normalized score is at least 0.5. For each candidate fitted by this procedure, only the highest score meets that threshold.

CertHead fixes the list of candidate models before evaluation. CertHead constructs confidence intervals for the evaluation statistics. It uses the same intervals to calculate the performance bounds for every candidate. If all these intervals contain the corresponding values before noise was added, the performance bounds hold for every candidate simultaneously. CertHead can therefore use the evaluation results to select a model. A guarantee derived for a single model chosen before evaluation would leave this selection step unaccounted for.

The [nine certificates](certificates.md), paired cost comparisons, workload limit, authorization expiry and simulation of delayed labels are features of the software. A report of an experiment should identify the software version, the sampling method and the records used at each stage.

## Scientific citation

Mohit Kumar and Somayeh Kargaran (2026). [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). arXiv:2612.36569v1. [Preprint DOI](https://doi.org/10.48550/arXiv.2612.36569).

The [authors’ reference implementation](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc) preserves the code and numerical results cited in the paper. The preprint DOI identifies the scientific work. The CertHead release identifier specifies the software used in an application.
