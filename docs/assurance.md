---
title: Group performance and review capacity
description: Two inspection examples illustrate how group membership affects the probability of detecting a defect and how the composition of a batch affects the demand for review.
---

<a id="when-should-a-qualified-model-stay-on-hold"></a>

<a id="what-can-average-performance-conceal"></a>

<a id="subgroup-recall-and-human-review-capacity"></a>

<a id="what-can-average-performance-hide"></a>

<a id="what-averages-can-hide-about-errors-and-review-demand"></a>

# Group performance and review capacity

In an automated inspection system, the prediction model identifies parts for manual review. The operator needs to know which defective parts the model is likely to miss and how often the number of referrals could exceed the available capacity. Average performance alone cannot answer either question.

The following examples use synthetic inspection records. The first compares the detection rate for all defective parts with the rate for a particular group. The second calculates the probability that a batch of parts generates more referrals than the inspection team can process.

**Recall** is the fraction of positive cases referred for review. In this illustration a defective part is a positive case. **Review workload** is the fraction of *all* cases referred for review. For a fixed set of records, CertHead [bounds the expected values of both quantities](certificates.md) over the possible randomized predictions. **Capacity** is the number of cases the team can review in a specified period.

<div class="ch-scope" markdown="1">

**Scope of the evidence**

The calculations assume known review probabilities. A separate laboratory prototype tested five safeguards on synthetic tasks and on summaries from a wind study. These safeguards fall outside the nine requirements in v2.1.0 and v2.2.0. The laboratory results provide no authorization for operational use.

</div>

<a id="why-an-average-can-hide-missed-events"></a>

<a id="how-can-overall-recall-exceed-80-when-subgroup-recall-is-below-12"></a>

<a id="does-high-overall-recall-imply-high-recall-in-each-subgroup"></a>

<a id="illustration-of-subgroup-recall"></a>

<a id="how-can-a-model-miss-most-defects-in-one-group"></a>

<a id="missed-defects-in-a-small-group"></a>

## Variation in recall across groups

A sensor reading places each part in a lower or upper interval. To limit disclosure about the reading, the device sends the number of the assigned interval with probability 369/419 and the other number with probability 50/419. This mechanism is called *randomized response*. The recipient requests manual review only when the message indicates the upper interval.

Of 4,200 defective parts, 4,000 fall in the upper interval and 200 in the lower interval. Each part in the upper interval has probability 369/419 of referral. For a part in the lower interval the probability is 50/419.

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

Multiplying each group’s size by its review probability gives the expected number of defective parts referred in that group. Summing these counts and dividing by the total number of defective parts gives

**Expected recall = (4,000 × 369 + 200 × 50) / (4,200 × 419) ≈ 84.44%.**

The overall recall is high because 4,000 of the 4,200 defective parts fall in the upper interval. Among defective parts in the lower interval, the model misses nearly nine in ten. Increasing the sample size can improve the precision of an estimate, but the probability of referring each such part remains 50/419 for this model.

The sensor interval determines group membership in this example. Measuring recall by defect type would require additional labels identifying each type.

<a id="why-a-mean-cannot-size-a-queue"></a>

<a id="how-often-will-review-demand-exceed-capacity"></a>


<a id="how-often-could-the-review-team-run-out-of-places"></a>

<a id="the-chance-of-exceeding-review-capacity"></a>

## Probability of exceeding review capacity

In a separate batch of 100 parts, 20 fall in the upper interval and 80 in the lower interval. The device randomizes each response independently. The expected number of reviews is (20 × 369 + 80 × 50) / 419, or **27.16** to two decimal places.

If the team can review 28 parts per batch, demand exceeds capacity when at least 29 parts require review. Under the stated assumptions, the probability of this event is **33.17%**. Thus demand exceeds capacity in about one batch in three even though the expected demand is below capacity.

The number of referrals from the upper interval follows a binomial distribution with 20 independent trials and review probability 369/419 per trial. The number from the lower interval follows an independent binomial distribution with 80 trials and review probability 50/419. Summing the probabilities of all pairs of counts whose total is at least 29 gives the stated result.

For this composition of the batch, increasing capacity from 32 to 33 reviews reduces the probability of excess demand from 5.30% to 2.86%. Because this probability cannot increase with capacity, 33 is the smallest capacity that meets a 5% limit. A different composition may require greater capacity.

| Parts in each interval | Review capacity per batch | Probability of exceeding capacity |
|---|---:|---:|
| 20 upper, 80 lower | 28 | 33.17% |
| 20 upper, 80 lower | 32 | 5.30% |
| 20 upper, 80 lower | 33 | 2.86% |
| 100 upper, 0 lower | 92 | 7.90% |
| 100 upper, 0 lower | 93 | 3.83% |

Moving one part from the lower to the upper interval increases its probability of referral. The probability of exceeding any fixed capacity is therefore highest when all 100 parts fall in the upper interval. A capacity of 93 reviews keeps this probability below 5% for every composition of a batch of 100 parts. Estimating waiting times also requires information about arrivals, review durations and unfinished work from earlier batches.

The **Review demand** panel in the [interactive demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) initially assigns 22 inputs to the upper interval and provides 33 review slots. The option **20 upper inputs and 28 slots** reproduces the first row of the table. The controls vary the composition of the batch and the available capacity.

<a id="reproduce-the-illustration-with-python"></a>

<a id="calculate-recall-and-the-probability-of-exceeding-capacity-in-python"></a>

<a id="reproducible-calculation-in-python"></a>

<a id="how-does-python-calculate-the-probabilities"></a>

<a id="calculating-the-probabilities-in-python"></a>

### Calculation of the review probabilities

The function `window(high, slots)` returns the probability of needing more than `slots` reviews when `high` of 100 parts fall in the upper interval. After *n* parts, the probability of exactly *j* reviews is `weights[j]` divided by 419<sup><i>n</i></sup>. Each new part either leaves the count unchanged or increases it by one. The calculation accounts for both possibilities and sums the probabilities for counts above capacity. It uses the Python standard library and issues no certificate.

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

The 5% limit concerns the probability of excess demand within a batch. The 96% coverage guarantee for scheduled prediction concerns uncertainty due to the noise added to protect evaluation records. A precise estimate of average workload does not rule out frequent periods of excess demand.

<a id="five-questions-before-a-shadow-trial"></a>

<a id="what-else-should-a-site-evaluate"></a>

<a id="which-safeguards-require-separate-evaluation-at-the-site"></a>

<a id="what-should-a-service-check-before-a-trial"></a>

## Evidence needed for a supervised trial

In a supervised trial, a model runs alongside the existing process. Staff record its predictions and retain responsibility for operational decisions. The five laboratory tests below identify conditions that require separate evidence at the proposed site.

| Question | Laboratory test | Evidence needed at the site |
|---|---|---|
| Which groups have high error or low recall? | The prototype bounded risk and recall in groups made up of whole intervals of a feature. | Groups defined in advance and enough labeled examples, including positive cases |
| How often could demand exceed capacity? | The prototype calculated the chance of needing more reviews than available places, assuming independent responses. | Deadlines, review durations, outstanding work and a plan for excess demand |
| Has the encoder changed? | An encoder turns inputs into features. For a fixed linear encoder, the test compared weights, preprocessing, feature order, the selected feature and outputs on public examples. | Evidence that the model, loading procedure and hardware match an independently stored configuration |
| Does a suspension survive a restart? | After monitoring failed, the service blocked predictions even after restart. A separate test checked whether the table for converting messages into scores matched the evaluated model. | Evidence that every process respects the suspension, including the handling of unfinished requests |
| Has the same record been used twice? | A local registry linked known identifiers to records and blocked reuse across study sets and prediction requests. | A definition of what counts as one record, a way to resolve duplicate identities and a current registry after recovery |

Under these additional safeguards, a failed or inconclusive test prevents prediction. A failed test warrants investigation of the model or process. An inconclusive result identifies the need for additional evidence.

<a id="which-guarantees-stay-the-same"></a>

<a id="which-privacy-guarantees-apply-to-the-analysis"></a>

<a id="did-the-extra-checks-use-more-private-information"></a>

<a id="privacy-when-reusing-released-summaries"></a>

## Privacy implications of reusing summaries

In the wind study, the released summaries distinguished groups defined by wind speed. Analyzing these groups required no further access to protected records or transmission of additional randomized messages. Collecting a new attribute to examine a different group would require a separate privacy analysis.

For scheduled prediction, central differential privacy limits the effect of replacing one record at a fixed position in one of the disjoint datasets. Local differential privacy covers one authorized randomized message for a new input under a fixed model. The privacy budget ε is at most 1 for the first comparison and at most 2 for the second. The additive allowance δ is zero for both.

[Evaluation results](evidence.md) · [Privacy assumptions](privacy.md) · [Independent evaluation options](participate.md)
