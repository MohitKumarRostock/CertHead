# The nine certificates

A **prediction head** is a task-specific model fitted to the features produced by a fixed encoder. To qualify, one head must satisfy all nine requirements in a single evaluation. Seven certificates bound its performance on the same set of labeled records. Two establish differential privacy for the mechanisms used to develop, evaluate and apply the head. The service also checks authorization before issuing a prediction.

## Which guarantees are being combined?

Certificates **1–2** bound the model’s prediction risk and its excess risk relative to the best rule in a specified family. Certificates **3–4** protect individual records during model development and evaluation and individual inputs at inference. Certificates **5–9** cover detection rates, risk reduction relative to a public reference model, cost savings and the expected demand for human review.

Suppose a model satisfies the first eight requirements. The interval for the expected fraction of cases flagged for review extends from 12% to 15%. The entire interval satisfies a 20% workload limit and exceeds a 10% limit. A 14% limit lies inside the interval, so the evidence is inconclusive. These three limits illustrate how the decision rule works. The study plan must specify the actual limit before anyone examines the protected data.

<a id="read-the-decision"></a>

## Decision rules for the nine certificates

The table gives the decision rules for scheduled evaluations with `Task`. CertHead compares exact fractions with each threshold. Two distinct fractions can round to the same decimal value, so the report includes the decision as well as the numerical bounds.

| Certificate and report field | Requirement | Quantity or unit |
|---|---|---|
| 1. Prediction risk · `risk` | Upper bound ≤ 0.10 | Mean squared error on the normalized target, averaged over randomized predictions. For binary labels, this is the expected Brier score for the positive class. |
| 2. Excess risk · `excess` | Upper bound ≤ 0.01 | Difference between the model’s risk and the lowest risk in the specified comparison family on the evaluation set. |
| 3. Central differential privacy · `central` | ε ≤ 1, δ = 0 | Replacement of one record at a fixed position. The screening, training and evaluation sets must be disjoint. |
| 4. Local differential privacy · `local` | ε ≤ 2, δ = 0 | One authorized randomized message for an input under a fixed model. |
| 5. Recall · `recall` | Lower bound ≥ 70% | Expected fraction of positive cases flagged for review. |
| 6. False positive rate · `false_alarm` | Upper bound ≤ 20% | Expected fraction of negative cases flagged for review. |
| 7. Relative risk reduction · `improvement` | At least 5% by paired comparison | Reduction in expected squared error relative to the fixed public reference model. |
| 8. Expected cost savings · `cost_saving` | Lower bound > 0 | Expected cost of the reference model minus that of the candidate on the same records. |
| 9. Expected review workload · `capacity` | Upper bound ≤ specified limit | Expected fraction of all cases flagged for review. |

For a requirement with a single threshold, the report states `CERTIFIED` if every value in the interval meets the requirement. It states `REJECTED` if every value violates the requirement. For example, a savings interval with an upper endpoint of zero rules out strictly positive savings.

The result is `INCONCLUSIVE` if the interval contains both acceptable and unacceptable values or if CertHead cannot bound the quantity. For example, recall is inconclusive if the released statistics cannot establish that the evaluation set contains any positive cases. A rejection or an inconclusive result prevents qualification.

<a id="compare-the-right-quantities"></a>

## How CertHead calculates the performance measures

**Targets and review decisions.** For classification, the target is 0 or 1. For bounded regression, CertHead clips the target to the specified range and rescales it to [0, 1]. A regression case counts as positive if its target reaches or exceeds the midpoint of the specified range before numerical rounding. For both tasks, the model flags a case for review if the decoded score is at least 0.5 on the normalized scale.

**Prediction risk.** Randomized response can produce different scores for the same input. CertHead calculates the mean squared error by averaging over the possible scores for each record and then over all evaluation records. For regression, multiplying the normalized risk by the squared width of the target range gives the mean squared error in squared physical units. This calculation covers the clipped target. It excludes error due to values beyond the clipping limits.

**Excess risk.** The prediction head uses a single feature divided into *L* intervals. Each rule in the comparison family uses one, two or three distinct scores selected from 21 equally spaced values from 0 to 1. There are 21 possible sets of one score, 210 sets of two and 1,330 sets of three. With *k* scores, each of the *L* intervals can be assigned any of the *k* indices. The number of model descriptions is therefore

**21 + 210 × 2<sup>L</sup> + 1,330 × 3<sup>L</sup>.**

With three intervals, this family contains 37,611 descriptions. Training fits a decoder for each assignment that uses every available index. With three intervals, six assignments use both indices of a two-score decoder and six use all three indices of a three-score decoder. Training therefore produces 12 candidates. Excess risk compares the candidate with the best rule in the full comparison family. A different encoder or different interval boundaries could yield a lower risk.

**Relative risk reduction.** Let *B* denote the risk of the public reference model and *R* the candidate’s risk. A reduction of at least 5% requires *B* > 0 and **0.95 × *B* − *R* ≥ 0**. Both models are evaluated on the same records. CertHead checks that the lower bound on *B* is positive and that the lower bound on the paired difference 0.95 × *B* − *R* is nonnegative.

When the lower bound on the reference risk is positive, the report also gives an interval for the percentage reduction. That interval can be wider because its calculation uses separate bounds on the reduction in risk and the reference risk.

**Cost and workload.** The evaluation plan specifies the cost of missing a positive case (`miss`), the additional cost of a false alarm (`false_alarm`) and the cost of each review (`review`). The costs must use a common unit. Let *p* denote the probability of flagging a particular record for review.

| True label | Expected cost |
|---|---|
| Positive | `miss` × (1 − *p*) + `review` × *p* |
| Negative | (`false_alarm` + `review`) × *p* |

Averaging the expected costs over the records gives the expected cost per record. Averaging the review probabilities gives the expected fraction flagged. Multiplying either average by 1,000 gives the corresponding value per 1,000 records. For example, a workload limit of 0.45 permits at most 450 expected reviews per 1,000 records. The actual count can exceed 450.

## Why the guarantees hold together

### Privacy mechanisms

Both mechanisms provide pure differential privacy (δ = 0). For each mechanism, ε limits how much changing the protected record or input can affect the distribution of the released information. The probability of any set of outputs under one choice can be at most exp(ε) times its probability under the other choice.

**Central differential privacy.** The encoder and preprocessing must be fixed independently of the protected data and process one record at a time. The study plan assigns each protected record to at most one release of summary statistics. Stable identifiers help detect repeated records. The operator must also check whether the same record has several identifiers and restrict access to membership information, logs and the local computing environment.

CertHead scales the contributions of each record to integer sums. The modules `upgrade_math` and `operations_math` use the scale **S = 419 × 16,000²**. The privacy calculation bounds the sum of the absolute changes in the statistics when one record at a fixed position is replaced.

- **Training.** Each record contributes nonnegative amounts totaling *S* to the training table. Removing one record and adding another changes the table by at most 2*S* in total.
- **Screening.** The table is accompanied by a sum of squared deviations of the normalized targets from 0.5 and a term for the reference model’s loss. On the integer scale, these statistics can change by at most *S*/4 and *S*/2, respectively.
- **Evaluation.** Two further sums describe review decisions by the reference model, one for each true class. Their combined change is at most *S*/4. The total change across the table and all four additional sums is at most 3*S*.

These bounds require reference scores on the grid from 5/20 through 15/20 in steps of 1/20. CertHead adds independent Laplace noise of scale 2*S* to each training statistic and 3*S* to each screening and evaluation statistic. Rounding the noisy values down to integers preserves the privacy guarantee.

Each record occurs in at most one of the disjoint datasets. By parallel composition, the largest privacy budget for any one release bounds the overall central privacy loss, giving ε ≤ 1. Protecting a person’s or machine’s entire measurement history requires separate accounting.

**Local differential privacy.** The device assigns an index to the input and applies randomized response. With *k* possible messages, it sends the assigned index with probability 369/(319 + 50*k*) and each alternative with probability 50/(319 + 50*k*). For a given message, the ratio of its probabilities under any two inputs is at most 369/50. This ratio is below exp(2), so ε ≤ 2.

The receiver derives both the score and the review flag from the same message. Sending additional messages, disclosing the original index or deciding whether to transmit based on the input requires a separate privacy analysis.

### Simultaneous performance bounds

The screening and evaluation releases contain noisy statistics. CertHead constructs an interval around each released statistic. Whenever all these intervals contain their corresponding values before noise was added, the resulting bounds hold for all candidates fixed before evaluation.

1. **Number of statistics.** With *L* feature intervals, screening releases 4*L* + 2 statistics. Each scheduled evaluation releases 4*L* + 4. At most four intervals and five evaluations give at most 18 + 5 × 20 = 118 statistics.
2. **Error in one statistic.** Each integer error is the result of rounding zero-mean Laplace noise of scale 3*S* down to an integer. The probability that its absolute value exceeds 24*S* is at most exp(−8).
3. **Joint coverage.** The probability that at least one error exceeds 24*S* is at most the sum of the individual probabilities. The probability that all errors stay within the limit is therefore at least **1 − 118 × exp(−8) > 96%**. The evaluation concerns the candidates actually fitted, so the calculation requires no accuracy bound on the training statistics.
4. **Target rounding.** Rounding the normalized target to the nearest multiple of 1/16,000 changes it by at most *d* = 1/32,000. CertHead allows for an error of *d*(2 − *d*) in the risk of one model and 2*d* in a difference of risks. It assigns each target to a class before rounding.

The coverage guarantee concerns repeated draws of privacy noise with the evaluation sets held fixed. It gives no probability that an individual prediction or a particular reported decision is correct. A longer schedule requires a separate joint coverage calculation. The [scientific foundations](foundations.md) describe the sampling assumptions needed to draw conclusions about a population.

<a id="read-a-bound-in-operational-units"></a>

### Bound the root mean squared error in the target units

For bounded regression, multiply the square root of the upper bound on normalized risk by the width of the target range. This gives an upper bound on root mean squared error in the original units of the clipped target.

In the third evaluation of the [wind study](wind.md), prediction head 0 had an upper bound of 0.051105 on normalized risk. The target range had a width of 1,600 kW. The upper bound on root mean squared error was therefore 1,600 × √0.051105, or **362 kW** rounded up. The mean is taken over the evaluation records and the randomized predictions for the clipped target. Individual prediction errors can exceed 362 kW.

The upper bound on expected review demand was 228.43 reviews per 1,000 requests, below the limit of 450. A team that must enforce an hourly limit needs a separate rule for accepting or deferring requests. The team must also evaluate the consequences of deferring a review.

<a id="what-the-averages-can-hide"></a>

## Limits of overall recall and expected workload

Overall recall can be high even when the model misses most positives in one group. Mean workload can be low even when demand frequently exceeds capacity. The [worked examples](assurance.md) quantify both effects using synthetic data.

<a id="what-a-pass-permits"></a>

## Model selection and authorization to issue predictions

At the first evaluation, CertHead selects the qualifying candidate with the lowest upper bound on expected cost. If costs tie, it compares the upper bounds on risk and chooses the smallest. If those bounds also tie, it chooses the smallest candidate index. To renew authorization, the selected head must meet all nine requirements again.

To replace the current head, the same candidate must qualify and demonstrate sufficient cost savings in two consecutive periods with the same cost weights. For each period, CertHead compares the candidate and the current head on the same records. The lower bound on the savings must exceed the minimum specified in the study plan. This comparison uses the current head as the reference. Certificate 8 always uses the public reference model.

A current authorization permits predictions for human-supervised evaluation only. The application checks authorization before each message. A reviewer can reproduce recorded decisions from released statistics. Sensor authenticity, record uniqueness and current permission to issue predictions require separate checks.
