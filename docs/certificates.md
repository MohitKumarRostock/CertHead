<a id="the-nine-certificates"></a>

# What must a prediction model demonstrate?

An inspection model could find most defective parts and still send more cases to reviewers than they can handle. It could also reveal too much about the records used to train it. CertHead asks whether **one model meets all nine requirements in the same evaluation**. Seven concern performance on a fixed set of records with known outcomes. Two concern privacy.

An **encoder** converts an input into numerical features. Its parameters stay fixed. A **prediction head** uses the features to predict the outcome of interest. CertHead v2.2.0 retains the scheduled evaluation of prediction heads from v2.1.0. The [assessment of a decision to seek help](joint.md) uses different inputs, criteria and privacy assumptions.

<a id="which-guarantees-are-being-combined"></a>

## How can uncertainty change a decision?

Suppose a head meets the first eight requirements. The ninth concerns the expected fraction of cases sent for review. The evidence puts that fraction between 12% and 15%. The study sets a limit before examining protected data.

| Review limit | What the interval tells us | Result |
|---|---|---|
| 20% | Even 15% is within the limit. | `CERTIFIED` |
| 10% | Even 12% is above the limit. | `REJECTED` |
| 14% | Some values meet the limit and others exceed it. | `INCONCLUSIVE` |

Both rejection and uncertainty prevent qualification. If the evidence cannot bound a quantity, the result is also inconclusive. For instance, the software cannot establish what fraction of positive cases it finds if the released summaries cannot establish that any are present.

<a id="read-the-decision"></a>

<a id="decision-rules-for-the-nine-certificates"></a>

## Which nine requirements must the model meet?

In a scheduled evaluation with `Task`, each certificate reports a bound and a decision. An upper bound limits how high the quantity can be. A lower bound limits how low it can be. The software compares exact fractions with the thresholds because different fractions can round to the same decimal value.

For the privacy requirements, the budget ε limits the effect of changing one record or input. The probability of any visible event under either permitted choice is at most exp(ε) times its probability under the other. The additive allowance δ is zero.

| Certificate and report field | Requirement | What is being assessed? |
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

The direction of the inequality matters. For example, a savings interval with an upper endpoint of zero rules out strictly positive savings. A workload interval with an upper endpoint equal to the limit satisfies that requirement.

<a id="compare-the-right-quantities"></a>

<a id="how-certhead-calculates-the-performance-measures"></a>

## How are error, improvement and cost measured?

**Which cases count as positive?** For a two-class task, the true outcome, or *target*, is 0 or 1. A target of 1 is positive. For a numerical prediction within a specified range, called *bounded regression*, CertHead clips values outside the range to the nearest endpoint and rescales to [0, 1]. The positive class includes targets at or above the midpoint before numerical rounding.

A case can be positive without being flagged. For either task, the model requests review when the score that the recipient obtains from the message is at least 0.5 on the normalized scale.

**How large is the error?** To protect the input, the device sometimes sends a different message for the same case. CertHead averages squared error over all possible scores for each record, then over the evaluation records. This average is the prediction risk.

For regression, multiplying normalized risk by the squared width of the target range gives mean squared error in squared physical units. This describes the clipped target. It omits any error from values beyond the clipping limits.

**Which alternative could have done better?** The excess risk comparison considers a larger set of rules than the fitted candidates. The head divides one feature into *L* intervals. Each interval receives an index. A table called a *decoder* converts each transmitted index to a score.

Each comparison rule uses one, two or three distinct scores from 21 equally spaced values between 0 and 1. There are 21 single scores, 210 pairs and 1,330 triples. With *k* scores, each of the *L* intervals can receive any of *k* indices. The number of possible descriptions is therefore

**21 + 210 × 2<sup><i>L</i></sup> + 1,330 × 3<sup><i>L</i></sup>.**

Three intervals give 37,611 descriptions. Training fits only one decoder per assignment and requires every index in a two-score or three-score decoder to occur. Of the eight assignments with two indices, six use both. Six assignments use all three indices, once each. This gives 12 fitted candidates.

CertHead compares each candidate with the best rule in the full family. The result leaves open whether another encoder or different interval boundaries could improve performance.

**Has risk fallen by at least 5%?** Let *B* denote the public reference model’s risk and *R* the candidate’s risk. The required improvement holds if *B* > 0 and **0.95 × *B* − *R* ≥ 0**. CertHead assesses the two models on the same cases. It requires a positive lower bound on *B* and a nonnegative lower bound on the paired difference 0.95 × *B* − *R*.

When the lower bound on the reference risk is positive, the report also gives an interval for the percentage reduction. That interval can be wider because it uses separate bounds on the risk reduction and reference risk.

**What does a review cost?** The plan assigns a common unit to the cost of missing a positive case (`miss`), the extra cost of a false alarm (`false_alarm`) and the cost of each review (`review`). Let *p* be the probability that the model flags one particular record.

| True label | Expected cost |
|---|---|
| Positive | `miss` × (1 − *p*) + `review` × *p* |
| Negative | (`false_alarm` + `review`) × *p* |

Averaging these costs over records gives expected cost per record. Averaging the review probabilities gives the expected fraction flagged. Multiplying either average by 1,000 gives the result per 1,000 records. A workload limit of 0.45 allows up to 450 reviews per 1,000 records on average. The actual count can exceed 450.

<a id="why-the-guarantees-hold-together"></a>

## Why can the results be considered together?

The two privacy limits follow from how the system produces its messages and summaries. The seven performance bounds share one statistical guarantee because they use the same uncertain summaries. The following calculations explain each claim.

<a id="privacy-mechanisms"></a>

### How much can one record or input change the result?

**Protection of study records.** Central differential privacy applies when a trusted process adds noise to summaries before sharing them. The encoder and preprocessing must be fixed independently of protected data and handle one record at a time. Screening asks whether the potential improvement over a public model justifies training. The study assigns a different set of records to screening, training and each evaluation.

The calculation uses integer sums with scale **S = 419 × 16,000²**. The *sensitivity* of a release is the largest possible sum of absolute changes across these statistics after replacing one record at a fixed position. This determines how much noise is needed.

- **Training.** Each record contributes nonnegative amounts totaling *S* to a table. Removing one record and adding another changes the entries by at most 2*S* in total.
- **Screening.** Two extra sums measure squared deviations of normalized targets from 0.5 and the reference model’s loss relative to a constant score of 0.5. Their changes are at most *S*/4 and *S*/2, respectively.
- **Evaluation.** Two further sums describe the reference model’s review decisions, one for each true class. Their combined change is at most *S*/4. Together the table and all four extra sums can change by at most 3*S*.

These limits follow from the possible contributions of one record. For the review sums the contribution is +*S*/8 or −*S*/8 in the true class and zero in the other class. Replacing a record therefore changes the sums by at most *S*/4 in total.

For the loss calculation, let *z* be the rounded normalized target minus 0.5 and *v* a reference score minus 0.5. Reference scores range from 5/20 to 15/20 in steps of 1/20, so |*z*| ≤ 1/2 and |*v*| ≤ 1/4. The difference in squared loss from the constant score is *v*² − 2*v* *z*. Its minimum is −3/16 and its maximum is 5/16. Averaging over randomized scores preserves this range of width 1/2.

CertHead adds independent Laplace noise with scale 2*S* to each training statistic and 3*S* to each screening and evaluation statistic. In the Laplace density, changing a statistic changes the absolute deviation by at most the size of that change. Summing over statistics bounds the ratio of the joint densities by the exponential of sensitivity divided by scale. Rounding the noisy values down to integers preserves the guarantee.

Each record affects at most one release. The largest individual budget therefore bounds the overall central privacy loss, giving ε ≤ 1. This is *parallel composition*. The operator must detect duplicate records even if their identifiers differ and restrict access to membership information, logs and the computing environment. Protection of a person’s or machine’s full history requires separate accounting.

**Protection of a new input.** For local differential privacy, the device assigns an index to the input. With *k* possible messages, it sends the assigned index with probability 369/(319 + 50*k*) and each alternative with probability 50/(319 + 50*k*). For any given message, the ratio of its probabilities under two inputs is at most 369/50. This is below exp(2), giving ε ≤ 2.

The recipient derives the score and review decision from the same message. Extra messages, disclosure of the original index or a decision to transmit based on the input require a separate analysis.

<a id="simultaneous-performance-bounds"></a>

### Why is the coverage at least 96%?

CertHead places an interval around each noisy screening and evaluation statistic. If all intervals contain the values before noise was added, the resulting bounds hold for every candidate fixed before evaluation. The calculation accounts for the number of statistics, the size of the noise and numerical rounding.

1. **Number of statistics.** Each feature interval has two weighted sums for each of two true classes. With *L* intervals the table has 4*L* entries. Screening releases 4*L* + 2 statistics and each evaluation releases 4*L* + 4. At most four intervals and five evaluations give at most 18 + 5 × 20 = 118 statistics.
2. **Error in one statistic.** CertHead rounds zero-mean Laplace noise of scale 3*S* down to an integer. Since 24*S* is an integer, an absolute error greater than 24*S* requires the original noise to have magnitude greater than 24*S*. This event has probability at most exp(−8).
3. **Coverage across all statistics.** The probability of at least one error above the limit is at most the sum of the individual probabilities. The probability that all errors remain within the limit is therefore at least **1 − 118 × exp(−8) > 96%**. The evaluation concerns the candidates actually fitted. It requires no accuracy bound on the training summaries.
4. **Rounding the target.** Rounding a normalized target to the nearest multiple of 1/16,000 changes it by at most *d* = 1/32,000. CertHead allows an error of *d*(2 − *d*) in one model’s risk and 2*d* in a difference of risks. The class is assigned before rounding.

The 96% statement concerns repeated draws of privacy noise on fixed screening and evaluation sets. It gives no probability that a particular prediction or reported decision is correct. A longer schedule requires a new coverage calculation. The [scientific foundations](foundations.md) explain what sampling assumptions a claim about a population would require.

<a id="read-a-bound-in-operational-units"></a>

<a id="bound-the-root-mean-squared-error-in-the-target-units"></a>

<a id="root-mean-squared-error-in-the-target-units"></a>

### How large is the error in the original units?

For bounded regression, the square root of the normalized risk bound times the width of the target range bounds the root mean squared error of the clipped target.

In the third evaluation of the [wind study](wind.md), prediction head 0 had a normalized risk bound of 0.051105. The target range was 1,600 kW wide. The upper bound on root mean squared error was therefore 1,600 × √0.051105, or **362 kW** rounded up. This average covers the records and possible random predictions. An individual error can exceed 362 kW.

Expected demand was at most 228.43 reviews per 1,000 requests, below the limit of 450. An hourly limit would need a separate policy for accepting or deferring requests and an assessment of delays.

<a id="what-the-averages-can-hide"></a>

<a id="limits-of-overall-recall-and-expected-workload"></a>

## Can an average hide missed cases or excess demand?

A model can find most positive cases overall and still miss most in one group. Average workload can be low while demand often exceeds capacity. The [worked examples](assurance.md) quantify both effects with synthetic data.

<a id="what-a-pass-permits"></a>

<a id="model-selection-and-authorization-to-issue-predictions"></a>

## When may the service use a qualifying model?

At the first evaluation CertHead selects the qualifying head with the lowest upper bound on expected cost. If several tie, it chooses the lowest upper bound on risk, then the smallest candidate index. Renewal requires the selected head to meet all nine requirements again.

A replacement must qualify and demonstrate enough savings in two consecutive periods with the same cost weights. In each period the candidate and the current head face the same records. The lower bound on savings must exceed the minimum in the study plan. This comparison uses the current head. Certificate 8 always uses the public reference model.

A current authorization permits predictions only for human-supervised evaluation. The application checks permission before each message. A reviewer can reproduce earlier decisions from the released statistics. The origin of sensor readings, uniqueness of records and current permission to issue predictions still require separate checks.
