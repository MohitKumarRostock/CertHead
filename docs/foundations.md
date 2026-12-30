---
title: Privacy and risk in a single decision
description: How the probabilities of a message determine both privacy and prediction error, and why requesting help requires a separate assessment.
---

<a id="scientific-foundations"></a>

<a id="how-privacy-affects-prediction-and-action"></a>

# Privacy and risk in a single decision

An AI service may ask for help when it lacks evidence. A call can prevent an error. The call itself may also reveal that evidence is missing, even when the service keeps the request private. **CertHead evaluates the benefit and the disclosure for the same decision.**

A study first identifies the fact it seeks to protect, what each recipient can observe and which cases the conclusion should cover. A **loss** assigns a numerical penalty to an outcome. **Risk** is the expected loss under the stated conditions. If a wrong or missing answer costs one unit and a correct answer costs zero, risk equals the probability of failure.

Two choices shape the analysis. A model designer can change how a device communicates a prediction. A service operator can change when the system asks for help. In each case, a privacy guarantee must refer to what someone can actually observe.

<a id="private-prediction-with-a-fixed-encoder"></a>

<a id="how-can-a-service-predict-from-a-private-input"></a>

## Prediction from a randomized message

An **encoder** converts an input into numerical features. A **prediction head** is a model that uses those features to predict a particular target. For example, the encoder might summarize sensor readings and the head might estimate the probability of a defect. A fixed encoder keeps the same parameters while the head learns from data.

The device assigns a number, called an *index*, to the features. It sends this index or an alternative with specified probabilities. This deliberate randomization is called **randomized response**. The recipient uses a public table, the **decoder**, to convert the number it receives into a score.

[Kumar and Kargaran](https://arxiv.org/abs/2612.36569v1) study how low prediction risk can be when disclosure is limited. The same probabilities enter two calculations. Comparing message probabilities across inputs gives a privacy bound. Weighting the error of each possible score by its probability gives the prediction risk.

The records used to develop and evaluate the model need a separate protection. CertHead adds noise to summaries of these records. The [nine prediction requirements](certificates.md) in v2.2.0 retain both mechanisms from v2.1.0.

<a id="joint-assessment-of-an-intervention"></a>

<a id="when-does-asking-for-help-improve-the-outcome"></a>

## When two sources can fail together

Suppose two sources can provide the same answer, but each sometimes lacks the evidence to do so. If both tend to lack it on the same requests, calling the second source may achieve little. If they lack it on different requests, a timely call could recover a missing answer. A mistaken switch could also replace a correct answer with no answer at all.

The [joint assessment](joint.md) examines a fixed rule for requesting help, called an **intervention**. Observations may tell us how often each source lacks an answer while leaving their overlap uncertain. The calculation considers every pattern of errors and missing answers consistent with the evidence. It does not require failures at the two sources to be independent. It checks whether all, some or none of those probability distributions meet the risk and cost requirements.

The privacy calculation compares two situations that differ only in whether the primary answer is missing for one request. It bounds how much the probability of any event visible to the recipient can change. A rule earns support only if privacy and performance hold throughout the permitted range. Revealing which source supplied the answer can violate privacy even when performance stays the same.

The distinction matters when choosing what to measure next. Uncertainty about simultaneous failures calls for observations of both sources on the same requests. Excessive disclosure calls for a change to the decision rule or to the information the recipient sees.

<a id="from-a-theorem-to-a-service-decision"></a>

<a id="how-risk-bounds-inform-authorization-decisions"></a>

<a id="what-does-a-result-allow-a-service-to-do"></a>

## From a risk bound to permission to predict

A bound on a set of measurements describes average loss on those measurements. A claim about future cases requires assumptions about sampling. A decision to issue a prediction also requires current authorization. A service may therefore reproduce a favorable study result while correctly declining a new request.

| Question | Source of evidence | What limits the conclusion? |
|---|---|---|
| How does privacy affect attainable risk? | The mathematical analysis of model selection and randomized prediction | The sampling method, the candidate rules and the privacy mechanisms |
| Which prediction model qualifies? | One evaluation of [all nine requirements](certificates.md) on specified labeled records | The service must still check authorization for each request. |
| Does a rule for requesting help satisfy privacy, risk and cost requirements? | The [joint intervention assessment](joint.md) | What the recipient sees, which operating conditions are allowed and how errors and missing answers can coincide |
| Can the model miss a subgroup or overload reviewers? | [Separate prototype tests](assurance.md) of these risks, changes to the encoder, suspension after restart and reuse of records | These tests fall outside the nine prediction requirements. |

<a id="choose-the-claim-first"></a>

<a id="which-sampling-assumptions-does-each-guarantee-require"></a>

<a id="which-cases-does-a-risk-bound-describe"></a>

## The population a risk bound describes

The way a study assigns records to training and evaluation determines which conclusions it can support.

| Question | Python interface | Required study design |
|---|---|---|
| What loss can we expect on another draw from the population? | `fit_and_certify` | All training and evaluation observations are independent draws from the same distribution. The head is fixed before evaluation. |
| Could training reduce the risk of a public reference model by a specified amount on a fixed dataset with binary labels? | `fit_pool` | The study specifies the reference model and required gain in advance. CertHead draws a uniform sample without replacement for evaluation. The result determines whether it may read the remaining records for training. |
| Does one head meet all nine requirements on a fixed set of labeled records? | `Task` and `Renewal` | The study assigns each record to one set and fixes the evaluation schedule in advance. Each evaluation releases a single set of summaries protected by differential privacy. |

The [wind study](wind.md) assigned measurements to successive periods and simulated delays in receiving the true values. The bounds describe the records in each period. Chronological order alone gives no reason to assume that the measurements were independent or followed the same distribution. Accuracy in the next month remains unknown.

<a id="the-prediction-being-assessed"></a>

<a id="expected-squared-error-under-randomized-response"></a>

<a id="why-does-a-random-prediction-add-error"></a>

## The error introduced by randomization

Suppose the true value is 1. A model predicts 1 with probability 0.8 and 0 with probability 0.2. Its mean score is 0.8. Squaring the error of that mean gives 0.04. The actual predictions have squared errors of 0 or 1, so their expected squared error is 0.20. The difference of 0.16 is the variance of the score.

In a decision tree, each endpoint, or **leaf**, represents a region of the feature space. The device finds the leaf that contains the input and looks up its index. Randomized response produces an output index called a *symbol*. The decoder converts the symbol to a score. In scheduled evaluations the score also determines whether to request review.

For one record, let *y* denote the normalized target and *s* the random score. Let *μ* = E[*s*] and *ν* = E[*s*²]. The expectation averages over the random message with the input held fixed. Expanding the square and averaging gives

**E[(*y* − *s*)²] = *y*² − 2*μ* *y* + *ν*.**

Using the mean score alone would omit the variance *ν* − *μ*². The term *y*² cancels when two candidates are compared on the same record. For a given candidate, *μ* and *ν* stay constant within a leaf. Summing the remaining terms therefore needs only the record count and the sum of targets in that leaf.

This identity connects the risk calculation to privacy. Once the summaries for a public tree have been released with noise, CertHead can compare many heads without reading the original records again or sending a prediction for each case. The noise still affects the precision of the comparison.

<a id="trace-a-result-to-its-implementation"></a>

<a id="mathematical-results-and-their-implementation"></a>

<a id="where-are-the-mathematical-results-implemented"></a>

## From mathematical results to software

The table connects the analysis of private prediction in [Kumar and Kargaran, version 1](https://arxiv.org/abs/2612.36569v1) to the corresponding calculations in the software. Module paths are relative to `src/certhead/`. The assessment of a rule for seeking help requires the separate assumptions described above.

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

## Comparing several candidates on the same evidence

Before training, CertHead uses separate records to ask whether the best permitted rule could reduce risk by at least 5% relative to the public reference model. A positive result at this **screening** stage permits training. A fitted head must still meet all nine requirements on separate evaluation records.

A scheduled study divides one feature into two to four fixed intervals. A candidate assigns one of two or three indices to each interval and uses every index at least once. For each assignment, `operations_math.fit_candidates` fits a decoder from public reference statistics and private training summaries. The boundaries stay fixed. The general tree algorithm also allows branches to be removed.

Only the highest score of each fitted decoder reaches the review threshold of 0.5 on the normalized scale. CertHead fixes the candidate list before evaluation. It constructs a confidence interval for each evaluation statistic and uses the same intervals for every candidate.

If all intervals contain the values before noise was added, the resulting performance bounds hold for every candidate together. This matters because the model with the most favorable measured result may also have benefited most from noise. Covering every candidate protects the conclusion about the one selected after the comparison. A guarantee for a single model chosen in advance would leave that selection step unaccounted for.

The [nine certificates](certificates.md), comparisons of costs on the same records, workload limit, expiry rules and simulated delays belong to the software study. Its conclusions depend on the software version, the sampling design and the records used at each stage.

## Scientific citation

Mohit Kumar and Somayeh Kargaran (2026). [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). arXiv:2612.36569v1. [Preprint DOI](https://doi.org/10.48550/arXiv.2612.36569).

The [authors’ reference implementation](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc) preserves the paper’s code and numerical results. The DOI identifies the scientific work. The CertHead version identifies the software used in a particular application.
