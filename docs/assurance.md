---
title: Subgroup performance and review capacity
description: Two examples show how overall recall can hide low recall in a subgroup and why the expected number of reviews differs from the probability of exceeding capacity.
---

<a id="when-should-a-qualified-model-stay-on-hold"></a>

<a id="what-can-average-performance-conceal"></a>

# Subgroup recall and human review capacity

**Recall** is the fraction of positive cases flagged for review. The **review workload** is the fraction of all cases flagged. For a fixed evaluation set, CertHead [bounds the expected values of both quantities](certificates.md) over randomized predictions. A review capacity specifies how many cases reviewers can process in a given period.

A model may satisfy the overall recall requirement while missing most positive cases in one subgroup. Review requests may exceed capacity in an individual batch even when the expected workload is below the limit.

<div class="ch-scope" markdown="1">

**Scope of the examples**

The following calculations use synthetic data and known review probabilities. A separate prototype tested five safeguards using synthetic tasks and statistics released in the wind study. These safeguards lie outside the nine prediction requirements in v2.1.0 and v2.2.0. The experiments confer no permission to operate a service.

</div>

<a id="why-an-average-can-hide-missed-events"></a>

<a id="how-can-overall-recall-exceed-80-when-subgroup-recall-is-below-12"></a>

<a id="does-high-overall-recall-imply-high-recall-in-each-subgroup"></a>

## Illustration of subgroup recall

In a simulated inspection, a positive case is a defective part. A prediction head divides the range of a sensor feature into two intervals and assigns one index to each. The device applies randomized response to the assigned index. It sends that index with probability 369/419 and the alternative with probability 50/419. The recipient requests review only upon receiving the index for the upper interval.

Of the 4,200 defective parts, 4,000 fall in the upper interval and 200 in the lower interval. The probability of review is 369/419 for each part in the upper interval and 50/419 for each part in the lower interval.

<div class="ch-compare" markdown="1">
<div markdown="1">

**84.44%**

Expected recall across all 4,200 defective parts

</div>
<div markdown="1">

**11.93%**

Expected recall among the 200 defective parts in the lower interval

</div>
</div>

Expected overall recall is a weighted average of the two review probabilities. The weights are the fractions of defective parts in each interval.

**Expected recall = (4,000 × 369 + 200 × 50) / (4,200 × 419) ≈ 84.44%.**

The upper interval contains most defective parts, so its review probability dominates overall recall. Increasing the evaluation sample cannot change the fixed model’s probability of flagging a defective part in the lower interval, which remains 50/419.

The intervals define groups by sensor value. Measuring recall for a particular defect type would require labels identifying that type. The sensor intervals alone cannot supply the missing labels.

<a id="why-a-mean-cannot-size-a-queue"></a>

<a id="how-often-will-review-demand-exceed-capacity"></a>

## Probability of exceeding review capacity

In a separate batch of 100 parts, 20 fall in the upper interval and 80 in the lower interval. The device randomizes each response independently. The expected number of reviews is (20 × 369 + 80 × 50) / 419, or **27.16** to two decimal places.

The number of reviews in the upper interval has a binomial distribution with 20 trials and probability 369/419 per trial. The corresponding count in the lower interval has a binomial distribution with 80 trials and probability 50/419 per trial. Demand exceeds 28 available slots when the sum of these independent counts is at least 29. The probability of that event is **33.17%**.

For this mix of parts, 33 is the smallest number of slots that keeps the probability of excess demand at or below 5%. The table also shows the result when all parts fall in the upper interval.

| Inputs in the upper and lower intervals | Available slots | Probability of exceeding capacity |
|---|---:|---:|
| 20 upper, 80 lower | 28 | 33.17% |
| 20 upper, 80 lower | 32 | 5.30% |
| 20 upper, 80 lower | 33 | 2.86% |
| 100 upper, 0 lower | 92 | 7.90% |
| 100 upper, 0 lower | 93 | 3.83% |

Moving a part from the lower interval to the upper interval increases its probability of review. For a fixed number of slots, the probability of excess demand is therefore greatest when all 100 parts fall in the upper interval. With 93 slots, this probability stays below 5% for every mix of 100 parts. To estimate waiting times, a team also needs the arrival times, service times and number of unfinished reviews from earlier batches.

The **Review demand** panel in the [interactive demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) starts with 22 inputs in the upper interval and 33 review slots. The **20 upper inputs and 28 slots** option reproduces the first row of the table. The two controls vary the input mix and the number of available slots.

<a id="reproduce-the-illustration-with-python"></a>

<a id="calculate-recall-and-the-probability-of-exceeding-capacity-in-python"></a>

### Reproducible calculation in Python

The function `window(high, slots)` returns the probability that demand exceeds `slots` when `high` of 100 parts fall in the upper interval. After the first *n* parts, the probability of exactly *j* reviews is `weights[j]` divided by 419<sup><i>n</i></sup>. At each step the program adds the contributions from a review and from no review to the corresponding counts. This calculation uses the Python standard library and issues no certificate.

```python
from fractions import Fraction

def window(high, slots):
    weights = [1]
    for i in range(100):
        p = 369 if i < high else 50
        nxt = [0] * (len(weights) + 1)
        for j, mass in enumerate(weights):
            nxt[j] += (419 - p) * mass
            nxt[j + 1] += p * mass
        weights = nxt
    return Fraction(sum(weights[slots + 1:]), 419**100)

recall = Fraction(4000 * 369 + 200 * 50, 4200 * 419)
print(f"Overall {float(recall):.2%}, lower interval {50/419:.2%}")
for high, slots in [(20, 28), (20, 32), (20, 33), (100, 92), (100, 93)]:
    print(high, slots, f"{float(window(high, slots)):.2%}")
```

The 5% limit concerns the random number of review requests in one batch. The 96% coverage guarantee concerns the noise added to summary statistics for the fixed evaluation sets. The two percentages refer to different random events.

<a id="five-questions-before-a-shadow-trial"></a>

<a id="what-else-should-a-site-evaluate"></a>

## Which safeguards require separate evaluation at the site?

In a supervised trial the model runs alongside the existing process. Staff record its predictions and retain responsibility for decisions. Five prototype tests illustrate what can be checked in a laboratory and what requires evidence from the site.

| Question | What the prototype tested | What the site would need to establish |
|---|---|---|
| Which groups have high prediction error or low recall? | Bounds on risk and recall for groups consisting of one or more whole feature intervals. | A prespecified definition of each group and enough labeled examples, including positive cases. |
| How often will demand exceed capacity? | The probability of exceeding a specified number of review slots in a batch, assuming independent responses. | Deadlines, service times, outstanding work and a procedure for handling excess demand. |
| Is the encoder unchanged? | A comparison of weights, preprocessing, feature order, selected feature and outputs on public examples for a deterministic linear encoder. | Evidence that the actual model, loading procedure and hardware match an independently stored configuration. |
| Does suspension persist after a restart? | The service blocked predictions after a monitoring failure and remained suspended after restart. A separate check compared the decoder with the evaluated model. | Evidence that all processes respect the suspension, including the procedure for unfinished requests. |
| Has a record already been used? | A local registry linked known identifiers to each record and blocked reuse across data splits and inference requests. | A definition of the protected unit, a method for resolving duplicate identities and a current registry after recovery. |

A failed or inconclusive safeguard calls for withholding the prediction. A failure requires investigation of the model or procedure. An inconclusive result identifies a need for further evidence.

<a id="which-guarantees-stay-the-same"></a>

## Which privacy guarantees apply to the analysis?

For the scheduled prediction procedure, central differential privacy limits the effect of replacing one record at a fixed position in one of the disjoint datasets (ε ≤ 1, δ = 0). Local differential privacy covers one authorized randomized message for an input under a fixed model (ε ≤ 2, δ = 0).

The retrospective analysis used the statistics released in the wind study. It required no further access to protected records or additional randomized messages. Collecting an additional attribute from protected records would require a separate privacy analysis.

[See the evaluation results](evidence.md) · [Review privacy assumptions](privacy.md) · [Plan an independent evaluation](participate.md)
