---
title: Subgroup performance and review capacity
description: Two examples show how overall recall can hide low recall in a subgroup and why the expected number of reviews differs from the probability of exceeding capacity.
---

<a id="when-should-a-qualified-model-stay-on-hold"></a>

<a id="what-can-average-performance-conceal"></a>

# Subgroup recall and human review capacity

**Recall** is the fraction of positive cases that a model flags for review. The **review workload** is the fraction of all cases that it flags. CertHead [bounds the expected values of both quantities](certificates.md) over the randomized predictions on a fixed evaluation set.

A model may satisfy the overall recall requirement while missing most positive cases in one subgroup. Review requests may exceed capacity in an individual batch even when the expected workload is below the limit.

<div class="ch-scope" markdown="1">

**Scope of the examples**

The two calculations below use synthetic data and known probabilities of review. A separate prototype tested five additional safeguards using synthetic tasks and released statistics from the wind study. The nine certificates in CertHead v2.1.0 exclude these additional safeguards. The experiments provide no authorization for operational use.

</div>

<a id="why-an-average-can-hide-missed-events"></a>

<a id="how-can-overall-recall-exceed-80-when-subgroup-recall-is-below-12"></a>

## Does high overall recall imply high recall in each subgroup?

In this inspection example, a positive case is a defective part. A prediction head divides the range of a sensor feature into two intervals. The head assigns one index to the lower interval and another to the upper interval. The device applies randomized response to each assigned index. It sends the assigned index with probability 369/419 and the alternative with probability 50/419. The receiver requests review only when it receives the index for the upper interval.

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

Most defective parts fall in the upper interval. Their high probability of review accounts for the high overall recall. Even with a larger evaluation sample, the fixed model would still flag each defective part in the lower interval with probability 50/419.

The intervals define groups by sensor value. Measuring recall for a particular defect type would require labels identifying that type. The sensor intervals alone cannot supply the missing labels.

<a id="why-a-mean-cannot-size-a-queue"></a>

## How often will review demand exceed capacity?

Consider a separate batch of 100 parts. The model assigns 20 to the upper interval and 80 to the lower interval. The device randomizes each response independently. The expected number of reviews is (20 × 369 + 80 × 50) / 419, or **27.16**.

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

In the [interactive demo](https://mohitkumarrostock.github.io/CertHead/demo/), **Review demand** starts with 22 inputs in the upper interval and 33 review slots. The **20 upper inputs and 28 slots** option reproduces the first row of the table. The sliders let you vary the number of inputs in the upper interval and the number of available slots.

<a id="reproduce-the-illustration-with-python"></a>

### Calculate recall and the probability of exceeding capacity in Python

The function `window(high, slots)` returns the probability that demand exceeds `slots` when `high` of the 100 parts fall in the upper interval. After processing *n* parts, the probability of exactly *j* reviews is `weights[j]` divided by 419<sup>*n*</sup>. The script uses only the Python standard library. It calculates probabilities for this example without issuing a certificate.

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

In a supervised shadow trial, the model runs alongside the existing process. The site records the predictions while people retain responsibility for decisions. The table separates the five tests performed with the prototype from the checks that depend on the site.

| Question | What the prototype tested | What the site would need to establish |
|---|---|---|
| Which groups have high prediction error or low recall? | Bounds on risk and recall for groups that consist of one or more whole feature intervals. | Define relevant groups in advance and obtain sufficient labeled examples, including positive cases. |
| How often will demand exceed capacity? | The probability that requests exceed a specified number of review slots in a batch, assuming independent responses. | Specify deadlines, service times, outstanding work and a procedure for handling excess demand. |
| Is the encoder unchanged? | A comparison of the weights, preprocessing, feature order, selected feature and outputs on public examples for a deterministic linear encoder. | Verify the actual pretrained model, loading procedure and hardware against an independently stored configuration. |
| Does suspension persist after a restart? | The local service blocked predictions after a monitoring failure and remained suspended after restart. A separate check compared the decoder with the evaluated model. | Show that every process respects the suspension and account for unfinished requests. |
| Has a record already been used? | A local registry associated known identifiers with the same record and blocked its reuse across data splits and inference requests. | Define the unit of privacy, resolve duplicate identities and confirm the registry is up to date after recovery. |

If a required safeguard fails, the site should withhold the prediction and investigate the model or operating procedure. If the result is inconclusive, the site should withhold the prediction and identify the missing evidence.

<a id="which-guarantees-stay-the-same"></a>

## Which privacy guarantees apply to the analysis?

Central differential privacy limits the effect of replacing one record at a fixed position in one of the disjoint datasets (ε ≤ 1, δ = 0). Local differential privacy applies to one authorized randomized message for an input under a fixed model (ε ≤ 2, δ = 0).

The retrospective analysis used the statistics released in the wind study. It required no further access to protected records or additional randomized messages. Collecting an additional attribute from protected records would require a separate privacy analysis.

[See the evaluation results](evidence.md) · [Review privacy assumptions](privacy.md) · [Plan an independent evaluation](participate.md)
