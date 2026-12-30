---
title: Nine requirements for scheduled prediction
description: The assessment combines two privacy guarantees with seven performance bounds covering errors, improvements over a reference model, expected cost and demand for review.
---

<a id="the-nine-certificates"></a>

<a id="what-must-a-prediction-model-demonstrate"></a>

<a id="nine-requirements-for-a-prediction-model"></a>

# Nine requirements for scheduled prediction

Selecting a prediction model requires a definition of acceptable performance and a specification of the information that the model must protect. The assessment must also reflect the decisions that depend on the prediction. For example, an inspection system that refers parts for manual review must detect defects while limiting false alarms and the resulting workload.

An **encoder** converts an input into numerical features. Its parameters remain fixed while a **prediction head** learns to predict an outcome from those features. In the scheduled procedure, CertHead v2.1.0 and v2.2.0 assess the head against seven performance requirements on fixed records with known outcomes. Two further requirements concern the privacy of study records and individual inputs. **A single model must meet all nine requirements in the same evaluation.** The [population and fixed-record studies](guide.md#population-and-fixed-records) and the [assessment of a decision to consult a second source](joint.md) have separate criteria and assumptions.

<a id="which-guarantees-are-being-combined"></a>

<a id="how-can-uncertainty-change-a-decision"></a>

<a id="when-the-evidence-leaves-a-decision-open"></a>

## Qualification under uncertainty

The study plan sets the acceptance thresholds before the study examines protected records. To illustrate how uncertainty affects qualification, suppose a model meets the first eight requirements. The ninth limits the expected fraction of cases referred for review. The evidence places this fraction between 12% and 15%. The table compares three possible study plans, each with a different review limit.

| Review limit | Comparison with the interval | Result |
|---|---|---|
| 20% | The upper bound of 15% satisfies the requirement. | `CERTIFIED` |
| 10% | The lower bound of 12% exceeds the limit. | `REJECTED` |
| 14% | Some values meet the limit and others exceed it. | `INCONCLUSIVE` |

A rejected or inconclusive requirement prevents qualification. Rejection indicates that the model fails the requirement. An inconclusive result means that the evidence is insufficient to determine whether the model meets it.

Some quantities may be undefined. For example, the fraction of positive cases detected is undefined if the evaluation set contains no positive cases. If the released summaries cannot establish that at least one positive case exists, the result is inconclusive.

<a id="read-the-decision"></a>

<a id="decision-rules-for-the-nine-certificates"></a>

<a id="which-nine-requirements-must-the-model-meet"></a>

<a id="the-nine-thresholds-and-what-they-measure"></a>

## Performance and privacy thresholds

In a scheduled evaluation with `Task`, each certificate reports a bound and a decision. A maximum acceptable error requires an upper bound on error, whereas a minimum saving requires a lower bound on savings. CertHead compares exact fractions with the thresholds because two distinct values may have the same rounded decimal representation.

Each privacy requirement specifies a budget ε. For two permitted inputs or datasets differing in one protected item, the probability of any observable event under either choice is at most exp(ε) times its probability under the other. The additive allowance δ is zero for both mechanisms.

| Certificate and report field | Requirement | Quantity or disclosure assessed |
|---|---|---|
| 1. Prediction risk · `risk` | Upper bound ≤ 0.10 | Average squared error of randomized predictions on a scale from 0 to 1. For binary labels this is the expected Brier score for the positive class. |
| 2. Excess risk · `excess` | Upper bound ≤ 0.01 | How much the model’s risk exceeds the lowest risk among the specified comparison rules on these records. |
| 3. Central differential privacy · `central` | ε ≤ 1, δ = 0 | The effect of replacing one record at a fixed position. Screening, training and evaluation sets must share no records. |
| 4. Local differential privacy · `local` | ε ≤ 2, δ = 0 | The effect of changing one new input when the model is fixed and sends one authorized randomized message. |
| 5. Recall · `recall` | Lower bound ≥ 70% | Expected fraction of positive cases flagged for review. |
| 6. False positive rate · `false_alarm` | Upper bound ≤ 20% | Expected fraction of negative cases flagged for review. |
| 7. Relative risk reduction · `improvement` | At least 5% by paired comparison | Reduction in expected squared error compared with a fixed public model on the same records. |
| 8. Expected cost savings · `cost_saving` | Lower bound > 0 | Expected cost of the public model minus that of the candidate on the same records. |
| 9. Expected review workload · `capacity` | Upper bound ≤ specified limit | Expected fraction of all cases flagged for review. |

The distinction between strict and inclusive thresholds affects qualification. An upper bound of zero on savings rules out a strictly positive saving. An upper bound on workload equal to the specified limit satisfies the workload requirement.

**Excess risk** and **relative risk reduction** use different comparisons. Excess risk measures the difference from the lowest risk among the permitted rules. Relative risk reduction measures the improvement over a specific public model chosen in advance. Even the best permitted rule may offer too little improvement to justify replacing the reference model.

<a id="compare-the-right-quantities"></a>

<a id="how-certhead-calculates-the-performance-measures"></a>

<a id="how-are-error-improvement-and-cost-measured"></a>

<a id="measuring-error-improvement-and-cost"></a>

## Classification, prediction error and cost

**Definition of a positive case.** For binary classification, the true outcome, or *target*, is 0 or 1. A target of 1 is positive. For numerical prediction within a specified range, called *bounded regression*, CertHead clips values outside the range to the nearest endpoint and rescales the resulting values to [0, 1]. The positive class includes targets at or above the midpoint before numerical rounding.

The true outcome determines the class, whereas the prediction determines the review decision. In an inspection, a defective part is a positive case even if the model fails to detect it. For both tasks, a score of at least 0.5 on the normalized scale triggers review.

**Prediction error.** To limit disclosure about the input, the device sends a randomized message. The recipient can therefore obtain different scores for the same input. CertHead weights each possible squared error by the probability of the corresponding score and averages the resulting expected errors over the evaluation records. This average is the prediction risk.

For regression, multiplying normalized risk by the squared width of the target range gives mean squared error in squared physical units. This describes the clipped target. If the true value exceeds the upper limit, the excess above that limit contributes no further error.

**Family of comparison rules.** The prediction head divides one feature into *L* intervals and assigns an integer, called an *index*, to each interval. A table called a *decoder* converts the transmitted index to a score. The family of rules used to assess excess risk permits more combinations of indices and scores than the training procedure fits.

Each comparison rule uses one, two or three distinct scores from 21 equally spaced values between 0 and 1. There are 21 single scores, 210 pairs and 1,330 triples. With *k* scores, each of the *L* intervals can receive any of *k* indices. The number of possible descriptions is therefore

**21 + 210 × 2<sup><i>L</i></sup> + 1,330 × 3<sup><i>L</i></sup>.**

For three intervals, the family contains 37,611 descriptions. Training fits one decoder per assignment and requires each index in a decoder with two or three scores to occur at least once. Of the eight assignments with two indices, six use both. Six assignments use all three indices, once each. The training procedure therefore fits 12 candidates.

CertHead compares each candidate with the best rule in the full family. The result leaves open whether another encoder or different interval boundaries could improve performance.

**Relative risk reduction.** The public reference model has risk *B* and the candidate has risk *R*. A reduction of at least 5% requires *B* > 0 and **0.95 × *B* − *R* ≥ 0**. CertHead assesses both models on the same cases. It requires a positive lower bound on *B* and a nonnegative lower bound on the paired difference 0.95 × *B* − *R*.

When the reference risk has a positive lower bound, the report also gives an interval for the percentage reduction. That interval combines separate bounds on the risk reduction and reference risk. It can include pairs of values that cannot occur together. The decision uses the paired comparison on the same records.

**Expected cost.** The study plan expresses three costs in a common unit. They are the cost of missing a positive case (`miss`), the additional cost of a false alarm (`false_alarm`) and the cost of each review (`review`). For a given record, let *p* denote the probability that the model requests review.

| True label | Expected cost |
|---|---|
| Positive | `miss` × (1 − *p*) + `review` × *p* |
| Negative | (`false_alarm` + `review`) × *p* |

Averaging the expected costs and review probabilities over records gives the expected cost per record and the expected fraction of cases referred for review, respectively. Multiplying either average by 1,000 gives the corresponding expected total per 1,000 records. A workload limit of 0.45 permits an average of up to 450 reviews per 1,000 records. The number in any particular batch can exceed 450.

<a id="why-the-guarantees-hold-together"></a>

<a id="why-can-the-results-be-considered-together"></a>

<a id="how-privacy-and-performance-guarantees-fit-together"></a>

## Mathematical and statistical guarantees

The privacy guarantees follow from the mechanisms that produce the messages and summaries. The performance bounds depend on the noise in those summaries. CertHead constructs a simultaneous statistical guarantee for all seven bounds and all candidates fixed before evaluation. This permits model selection after the results are available.

<a id="privacy-mechanisms"></a>

<a id="how-much-can-one-record-or-input-change-the-result"></a>

### Limits on disclosure from a record or a message

**Protection of study records.** A trusted process limits disclosure about individual records by adding noise to summaries before release. The encoder and preprocessing must be specified independently of the protected data and applied to one record at a time. Screening determines whether the potential improvement over a public model justifies training. The study uses disjoint sets of records for screening, training and each evaluation.

The *sensitivity* of the released statistics is the largest possible sum of absolute changes in their values when one record is replaced. CertHead uses an upper bound on sensitivity to set the noise level. The following calculation uses integer sums with scale **S = 419 × 16,000²**.

- **Training.** Each record contributes nonnegative amounts totaling *S* to a table. Removing one record and adding another changes the entries by at most 2*S* in total.
- **Screening.** Two extra sums measure squared deviations of normalized targets from 0.5 and the reference model’s loss relative to a constant score of 0.5. Their changes are at most *S*/4 and *S*/2, respectively.
- **Evaluation.** Two further sums describe the reference model’s review decisions, one for each true class. Their combined change is at most *S*/4. Together the table and all four extra sums can change by at most 3*S*.

These limits follow from the possible contributions of one record. For the review sums the contribution is +*S*/8 or −*S*/8 in the true class and zero in the other class. Replacing a record therefore changes the sums by at most *S*/4 in total.

For the loss calculation, let *z* be the rounded normalized target minus 0.5 and *v* a reference score minus 0.5. Reference scores range from 5/20 to 15/20 in steps of 1/20, so |*z*| ≤ 1/2 and |*v*| ≤ 1/4. The difference in squared loss from the constant score is *v*² − 2*v* *z*. Its minimum is −3/16 and its maximum is 5/16. Averaging over randomized scores preserves this range of width 1/2.

CertHead adds independent Laplace noise with scale 2*S* to each training statistic and 3*S* to each screening and evaluation statistic. For an observed value, changing a statistic shifts its absolute deviation by at most the magnitude of the change. Summing these inequalities over all statistics bounds the ratio of the joint densities by the exponential of sensitivity divided by the noise scale. Rounding the noisy values down to integers preserves the guarantee.

Each record affects at most one release. The largest individual budget therefore bounds the overall central privacy loss, giving ε ≤ 1. This is *parallel composition*. The operator must detect duplicate records even if their identifiers differ and restrict access to membership information, logs and the computing environment. Protection of a person’s or machine’s full history requires separate accounting.

**Protection of a new input.** For local differential privacy, the device assigns an index to the input. With *k* possible messages, it sends the assigned index with probability 369/(319 + 50*k*) and each alternative with probability 50/(319 + 50*k*). For any given message, the ratio of its probabilities under two inputs is at most 369/50. This is below exp(2), giving ε ≤ 2.

The recipient derives the score and review decision from the same message. Additional messages, disclosure of the original index or a decision to transmit that depends on the input require a separate analysis.

<a id="simultaneous-performance-bounds"></a>

<a id="why-is-the-coverage-at-least-96"></a>

### Statistical coverage across the candidate models

CertHead places an interval around each noisy screening and evaluation statistic. If all intervals contain the values before noise was added, the resulting bounds hold for every candidate fixed before evaluation. The calculation accounts for the number of statistics, the size of the noise and numerical rounding.

1. **Number of statistics.** Each feature interval has two weighted sums for each of two true classes. With *L* intervals the table has 4*L* entries. Screening releases 4*L* + 2 statistics and each evaluation releases 4*L* + 4. At most four intervals and five evaluations give at most 18 + 5 × 20 = 118 statistics.
2. **Error in one statistic.** CertHead rounds zero-mean Laplace noise of scale 3*S* down to an integer. Since 24*S* is an integer, an absolute error greater than 24*S* requires the original noise to have magnitude greater than 24*S*. This event has probability at most exp(−8).
3. **Coverage across all statistics.** The probability of at least one error above the limit is at most the sum of the individual probabilities. The probability that all errors remain within the limit is therefore at least **1 − 118 × exp(−8) > 96%**. The evaluation concerns the candidates actually fitted. It requires no accuracy bound on the training summaries.
4. **Rounding the target.** Rounding a normalized target to the nearest multiple of 1/16,000 changes it by at most *d* = 1/32,000. CertHead allows an error of *d*(2 − *d*) in one model’s risk and 2*d* in a difference of risks. The class is assigned before rounding.

With the screening and evaluation records fixed, the seven performance bounds hold simultaneously with probability at least 96% over the noise added for privacy. This statement covers every candidate, including the one selected. It does not give the probability that an individual prediction or a particular reported decision is correct. A longer schedule requires a new coverage calculation. The [scientific foundations](foundations.md) explain the assumptions needed to extend conclusions to a population.

<a id="read-a-bound-in-operational-units"></a>

<a id="bound-the-root-mean-squared-error-in-the-target-units"></a>

<a id="root-mean-squared-error-in-the-target-units"></a>

<a id="how-large-is-the-error-in-the-original-units"></a>

### Prediction error in the original units

For a numerical target, an error in physical units is often easier to interpret. The square root of the normalized risk bound, multiplied by the width of the target range, gives an upper bound on root mean squared error for the clipped target.

In the third evaluation of the [wind study](wind.md), prediction head 0 had a normalized risk bound of 0.051105. The target range was 1,600 kW wide. The upper bound on root mean squared error was therefore 1,600 × √0.051105, or **362 kW** rounded up. This average covers the records and possible random predictions. An individual error can exceed 362 kW.

Expected demand was at most 228.43 reviews per 1,000 requests, below the limit of 450. An hourly limit would need a separate policy for accepting or deferring requests and an assessment of delays.

<a id="what-the-averages-can-hide"></a>

<a id="limits-of-overall-recall-and-expected-workload"></a>

<a id="can-an-average-hide-missed-cases-or-excess-demand"></a>

<a id="missed-cases-and-demand-above-capacity"></a>

## Group performance and review capacity

A high overall detection rate can coexist with a low rate in a particular group. Likewise, average workload can remain below capacity even when demand frequently exceeds it. The [worked examples](assurance.md) calculate the detection rate within a group and the probability that the number of reviews in a batch exceeds capacity.

<a id="what-a-pass-permits"></a>

<a id="model-selection-and-authorization-to-issue-predictions"></a>

<a id="when-may-the-service-use-a-qualifying-model"></a>

<a id="choosing-renewing-and-replacing-a-model"></a>

## Selection, renewal and replacement

At the first evaluation, CertHead selects the qualifying head with the lowest upper bound on expected cost. Ties are resolved first by the lowest upper bound on risk and then by the smallest candidate index. Renewal requires the selected head to meet all nine requirements again.

A replacement must qualify and demonstrate sufficient savings in two consecutive periods with the same cost weights. In each period, the candidate and the current head are assessed on the same records. The lower bound on savings must exceed the minimum specified in the study plan. This comparison uses the current head as the reference. Certificate 8 uses the public reference model.

A current authorization permits predictions only for human-supervised evaluation. The application checks permission before each message. A reviewer can reproduce earlier decisions from the released statistics. The origin of sensor readings, uniqueness of records and current permission to issue predictions still require separate checks.
