---
title: Mathematical foundations of joint privacy and risk certification
description: The distribution of a randomized prediction determines both its expected error and its privacy guarantee. A decision to consult a second source requires its own analysis of disclosure and risk.
---

<a id="scientific-foundations"></a>

<a id="how-privacy-affects-prediction-and-action"></a>

<a id="privacy-and-risk-in-a-single-decision"></a>

# Mathematical foundations of joint privacy and risk certification

A prediction model uses information about an input to estimate an outcome. The resulting prediction may also reveal information about that input. A joint assessment therefore considers the quality of the prediction and the disclosure associated with the same model.

The analysis specifies the protected information, what each recipient can observe and the population or set of records under study. A **loss** assigns a numerical penalty to an outcome. **Risk** is the expected loss under the stated conditions. For example, if an incorrect or missing answer incurs a loss of one and a correct answer incurs zero loss, risk equals the probability of failure.

CertHead considers two decisions. The first concerns how a device communicates a prediction. The second concerns whether a service should consult another source when evidence may be missing. Each decision has its own observable outcomes and therefore requires a separate privacy analysis.

## Relation to differential privacy and statistical risk control

The [OpenDP library](https://docs.opendp.org/en/stable/index.html) provides components for building differentially private computations, such as the release of statistics from a dataset. [Learn then Test](https://arxiv.org/abs/2110.01052), developed by Angelopoulos and colleagues, uses multiple hypothesis testing to calibrate a predictive model and obtain finite-sample guarantees on one or more risks.

CertHead examines how a single randomized rule affects both the information available to a recipient and the risk of error. The [private prediction study](#prediction-from-a-randomized-message) relates attainable prediction risk to the permitted disclosure. The [intervention assessment in v2.2.0](#dependence-between-failures-at-two-sources) determines whether a specified rule meets privacy, risk and cost requirements together when evidence about failures at two sites is incomplete.

<a id="private-prediction-with-a-fixed-encoder"></a>

<a id="how-can-a-service-predict-from-a-private-input"></a>

## Prediction from a randomized message

An **encoder** converts an input into numerical features. A **prediction head** is a model that uses those features to predict a particular target. For example, the encoder might summarize sensor readings and the head might estimate the probability of a defect. A fixed encoder keeps the same parameters while the head learns from data.

The device assigns an integer, called an *index*, to each possible set of features. It transmits this index or an alternative according to specified probabilities. This mechanism is called **randomized response**. The recipient converts the transmitted index to a prediction score using a public table called the **decoder**.

[Kumar and Kargaran](https://arxiv.org/abs/2612.36569v1) characterize the prediction risk attainable under a constraint on disclosure. The same message probabilities determine both quantities. Their ratios across inputs determine the privacy bound. For a given input and target, weighting each possible loss by the probability of its message gives the expected loss. Averaging these losses over the cases under study gives the risk.

The prediction mechanism protects a new input. Protecting records used to develop and evaluate the model requires an additional mechanism. CertHead adds noise to summaries of those records. The [nine prediction requirements](certificates.md) in v2.1.0 and v2.2.0 cover both forms of protection.

<a id="joint-assessment-of-an-intervention"></a>

<a id="when-does-asking-for-help-improve-the-outcome"></a>

<a id="when-two-sources-can-fail-together"></a>

## Dependence between failures at two sources

Suppose two sources can provide the same answer, but either may lack a supporting record. A timely request to the second source can recover an answer only when the first source lacks the record and the second has it. Switching in the opposite situation can turn an available answer into a failure. If both sources lack exactly the same records, neither can compensate for the other.

A rule that changes how a service handles a request is an **intervention**. The [joint assessment](joint.md) evaluates a fixed rule for consulting a second source. Knowing how often each source lacks a record may leave the frequency of simultaneous failures undetermined. CertHead therefore considers all joint distributions of errors and missing records consistent with the evidence.

The distinction between separate and simultaneous requirements matters even when each requirement appears achievable. For example, one distribution may satisfy the risk limit while another yields the required saving. These two findings leave open whether **one distribution satisfies both requirements**. CertHead determines whether all, some or none of the compatible distributions meet every risk and cost requirement over the specified range of operating conditions.

The software solves linear optimization problems using exact fractions. The [decision record](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md#decisions-and-witnesses) includes distributions that attain the reported minima and mathematical bounds showing that no compatible distribution gives a smaller value. A verifier can check both parts without solving the optimization problems again.

The privacy calculation compares two situations that differ only in whether the first source has the answer to one request. It bounds the change in the probability of each event visible to the recipient. The rule qualifies only if it meets the privacy and performance requirements throughout the permitted range. Revealing the identity of the source that supplied an answer can violate privacy even when the accuracy and cost of the answer are unchanged.

The cause of an unfavorable result determines which action could address it. Observing both sources on the same requests can reduce uncertainty about simultaneous failures. If the information visible to the recipient violates the privacy requirement, the service must reconsider the rule or the disclosure itself.

<a id="from-a-theorem-to-a-service-decision"></a>

<a id="how-risk-bounds-inform-authorization-decisions"></a>

<a id="what-does-a-result-allow-a-service-to-do"></a>

<a id="from-a-risk-bound-to-permission-to-predict"></a>

## Scope of a risk bound and conditions for authorization

An empirical risk bound describes the average loss on the records under study. Extending the conclusion to future cases requires assumptions about sampling. Operational use also requires current authorization. A favorable result on an earlier evaluation can remain valid after permission to issue predictions has expired.

| Scientific question | Source of evidence | Scope and limitations |
|---|---|---|
| How does privacy affect attainable risk? | The mathematical analysis of model selection and randomized prediction | The sampling method, the candidate rules and the privacy mechanisms |
| Which prediction model qualifies? | One evaluation of [all nine requirements](certificates.md) on specified labeled records | The service must still check authorization for each request. |
| Does the proposed intervention meet the privacy, risk and cost requirements? | The [joint intervention assessment](joint.md) | The information available to the recipient, the operating conditions and the possible dependence between errors and missing answers |
| Can a model miss cases in a particular group or exceed review capacity? | [Separate prototype tests](assurance.md) of group performance, review demand, changes to the encoder, suspension after restart and reuse of records | These tests fall outside the nine prediction requirements. |

<a id="choose-the-claim-first"></a>

<a id="which-sampling-assumptions-does-each-guarantee-require"></a>

<a id="which-cases-does-a-risk-bound-describe"></a>

<a id="the-population-a-risk-bound-describes"></a>

## Study design and the population covered by a guarantee

CertHead supports three study designs. They differ in how records are allocated to training and evaluation and in whether the resulting bound concerns a population or a fixed set of records.

| Question | Python interface | Required study design |
|---|---|---|
| What is the expected loss on a new observation from the population? | `fit_and_certify` | All training and evaluation observations are independent draws from the same distribution. The head is fixed before evaluation. |
| Could training reduce the risk of a public reference model by a specified amount on a fixed dataset with binary labels? | `fit_pool` | The study specifies the reference model and required gain in advance. CertHead draws a uniform sample without replacement for evaluation. The result determines whether it may read the remaining records for training. |
| Does one head meet all nine requirements on a fixed set of labeled records? | `Task` and `Renewal` | The study assigns each record to one set and fixes the evaluation schedule in advance. Each evaluation releases a single set of summaries protected by differential privacy. |

The [wind study](wind.md) assigned measurements to successive periods and simulated delays in receiving the true values. Its bounds describe the measurements within each period. Chronological order does not establish independence or a common distribution. An estimate of performance in the following month would require additional evidence.

<a id="the-prediction-being-assessed"></a>

<a id="expected-squared-error-under-randomized-response"></a>

<a id="why-does-a-random-prediction-add-error"></a>

<a id="the-error-introduced-by-randomization"></a>

## Contribution of randomization to prediction error

Suppose the true value is 1. A model predicts 1 with probability 0.8 and 0 with probability 0.2. The mean prediction is 0.8, so the squared error of the mean is 0.04. The individual predictions have squared errors of 0 and 1, respectively. Their expected squared error is 0.20. The difference of 0.16 is the variance of the prediction.

To calculate this contribution for a prediction head, consider a decision tree. Each terminal node, or **leaf**, corresponds to a region of the feature space. The device identifies the leaf containing the input and retrieves its assigned index. Randomized response produces a transmitted index called a *symbol*. The decoder converts the symbol to a score. In scheduled evaluations this score also determines whether the case requires review.

For one record, let *y* denote the normalized target and *s* the random score. Let *μ* = E[*s*] and *ν* = E[*s*²]. The expectation averages over the random message with the input held fixed. Expanding the square and averaging gives

**E[(*y* − *s*)²] = *y*² − 2*μ* *y* + *ν*.**

Using only the mean score would omit the variance *ν* − *μ*². When two candidates are compared on the same record, the term *y*² cancels. For a given candidate, *μ* and *ν* are constant within each leaf. The remaining terms can therefore be summed using only the number of records and the sum of their target values in each leaf.

This identity explains why the model comparison can use summaries instead of individual records. Once the device releases noisy summaries for a public tree, CertHead can compare multiple heads without reading the original records again or transmitting predictions for individual cases. The accuracy of the comparison still depends on the amount of noise.

<a id="trace-a-result-to-its-implementation"></a>


<a id="where-are-the-mathematical-results-implemented"></a>

<a id="from-mathematical-results-to-software"></a>

## Mathematical results and their implementation

The table relates the private prediction results of [Kumar and Kargaran, version 1](https://arxiv.org/abs/2612.36569v1) to the corresponding software calculations. Module paths are relative to `src/certhead/`. The intervention assessment requires the separate assumptions about available evidence and observable decisions described above.

| Result | Implementation | What the software computes |
|---|---|---|
| §2, randomized decoding and squared risk | `optimizer.moments`, `privacy.randomize` | The first function computes the mean score and mean squared score. The second draws a message according to the specified probabilities. |
| §3, Propositions 3.1 and 3.2 | `statistics.release`, `statistics.solve` | The optimizer uses noisy sums to decide which branches of a public tree to retain. It minimizes the training objective over permitted trees and a finite set of decoders. |
| §4, Theorem 4.1 and Proposition 4.2 | `population.replay`, `bounds.grid_allowance` | The bounds separate model selection error from the error of restricting scores to a grid. Wider comparisons require assumptions about the allowed scores and the information retained by the features. |
| §5, Theorems 5.1 and 5.2 and Proposition 5.3 | `population`, `comparison` | An independent sample bounds the risk reduction relative to a model with one leaf. The privacy calculation assumes fixed data splits. |
| §6, Theorem 6.1 | `pool.fit_pool`, `paired.paired_rules` | The evaluation sample determines whether to train on the remaining records. Both rules require uniform sampling without replacement from a fixed dataset with binary labels. |
| §7 and Appendix F, numerical error | `statistics`, `privacy`, `bounds` | The software releases integer statistics and widens bounds for numerical error. Scheduled evaluations use a separate integer scale and account jointly for errors in the released statistics. |

<a id="what-the-industrial-workflow-adds"></a>

<a id="screening-and-model-selection-across-scheduled-evaluations"></a>

<a id="how-can-one-evaluation-compare-several-candidates"></a>

<a id="comparing-several-candidates-on-the-same-evidence"></a>

## Simultaneous bounds for model selection

Before training, CertHead uses separate records to assess whether the best permitted rule could reduce risk by at least 5% relative to the public reference model. A positive result at this **screening** stage permits training. A fitted head must still meet all nine requirements on separate evaluation records.

A scheduled study divides one feature into two to four fixed intervals. A candidate assigns one of two or three indices to each interval and uses every index at least once. For each assignment, `operations_math.fit_candidates` fits a decoder from public reference statistics and private training summaries. The boundaries stay fixed. The general tree algorithm also allows branches to be removed.

Only the highest score of each fitted decoder reaches the review threshold of 0.5 on the normalized scale. CertHead fixes the candidate list before evaluation. It constructs a confidence interval for each evaluation statistic and uses the same intervals for every candidate.

If every interval contains the corresponding value before noise was added, the resulting performance bounds hold simultaneously for all candidates. This matters because the model with the most favorable estimate may also have benefited most from noise. Simultaneous coverage permits the study to select a model after comparing the results. A guarantee for one model fixed in advance would leave this selection step unaccounted for.

The [nine certificates](certificates.md), comparisons of costs on the same records, workload limit, expiry rules and simulated delays belong to the software study. Its conclusions depend on the software version, the sampling design and the records used at each stage.

## Scientific citation

Mohit Kumar and Somayeh Kargaran (2026). [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). arXiv:2612.36569v1. [Preprint DOI](https://doi.org/10.48550/arXiv.2612.36569).

The [authors’ reference implementation](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc) preserves the paper’s code and numerical results. The DOI identifies the scientific work. The CertHead version identifies the software used in a particular application.
