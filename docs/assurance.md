---
title: Group performance and review capacity
description: Two examples show how an inspection model can miss most defects in one group and why staffing for the average number of reviews can leave cases waiting.
---

<a id="when-should-a-qualified-model-stay-on-hold"></a>

<a id="what-can-average-performance-conceal"></a>

<a id="subgroup-recall-and-human-review-capacity"></a>

<a id="what-can-average-performance-hide"></a>

# What averages can hide about errors and review demand

An inspection model flags 84% of defective parts on average. In one group it misses almost nine out of ten. A team expects about 27 reviews per 100 parts. With 28 places, it can still run out of capacity in roughly one batch in three.

These synthetic examples show why a team may need two additional measures before a trial. The first is the chance of finding a defect in each group. The second is the chance of receiving more work than the team can handle.

**Recall** is the fraction of positive cases flagged for review. In an inspection, a defective part is a positive case. **Review workload** is the fraction of *all* cases flagged. For a fixed set of records, CertHead [bounds the expected values of both quantities](certificates.md) over the possible randomized predictions. **Capacity** is the number of cases the team can process in a given period.

<div class="ch-scope" markdown="1">

**What the examples establish**

The calculations use synthetic records with known review probabilities. A separate laboratory prototype tested five safeguards on synthetic tasks and on summaries from a wind study. These tests fall outside the nine requirements in v2.1.0 and v2.2.0. The experiments grant no permission to operate a service.

</div>

<a id="why-an-average-can-hide-missed-events"></a>

<a id="how-can-overall-recall-exceed-80-when-subgroup-recall-is-below-12"></a>

<a id="does-high-overall-recall-imply-high-recall-in-each-subgroup"></a>

<a id="illustration-of-subgroup-recall"></a>

<a id="how-can-a-model-miss-most-defects-in-one-group"></a>

## Missed defects in a small group

In the simulated inspection a sensor reading places each part in a lower or upper interval. To protect the reading, the device sometimes sends the other interval’s number. This method is called *randomized response*. It sends the assigned number with probability 369/419 and the other with probability 50/419. The recipient requests review only when the message indicates the upper interval.

Of 4,200 defective parts, 4,000 fall in the upper interval. Their probability of review is 369/419 each. The remaining 200 fall in the lower interval. Their probability of review is only 50/419 each.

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

The expected number found in each group is its size times its review probability. Adding these counts and dividing by the total number of defective parts gives

**Expected recall = (4,000 × 369 + 200 × 50) / (4,200 × 419) ≈ 84.44%.**

The upper interval dominates the average because it contains 4,000 of the 4,200 defective parts. Increasing the sample size could make an estimate more precise. It cannot change this fixed model’s probability of finding a defect in the lower interval, which remains 50/419.

Here the sensor reading defines the groups. To measure recall for a particular type of defect, the study would also need labels that identify that type.

<a id="why-a-mean-cannot-size-a-queue"></a>

<a id="how-often-will-review-demand-exceed-capacity"></a>

<a id="probability-of-exceeding-review-capacity"></a>

<a id="how-often-could-the-review-team-run-out-of-places"></a>

## The chance of exceeding review capacity

In a separate batch of 100 parts, 20 fall in the upper interval and 80 in the lower interval. The device randomizes each response independently. The expected number of reviews is (20 × 369 + 80 × 50) / 419, or **27.16** to two decimal places.

A team with 28 places runs out of capacity when 29 or more cases require review. The probability is **33.17%**, about one batch in three under these assumptions. The expected number of reviews tells the team little about how often it will need extra staff.

The count in the upper interval follows a binomial distribution with 20 independent trials and a review probability of 369/419 per trial. The lower interval gives another independent count with 80 trials and probability 50/419. Adding the probabilities of all pairs of counts that sum to at least 29 gives the result.

For this mix of parts, moving from 32 places to 33 reduces the chance of excess demand from 5.30% to 2.86%. Because adding places cannot increase this probability, 33 is the smallest capacity that meets a 5% limit. A different mix can require more places.

| Parts in each interval | Available review places | Probability of exceeding capacity |
|---|---:|---:|
| 20 upper, 80 lower | 28 | 33.17% |
| 20 upper, 80 lower | 32 | 5.30% |
| 20 upper, 80 lower | 33 | 2.86% |
| 100 upper, 0 lower | 92 | 7.90% |
| 100 upper, 0 lower | 93 | 3.83% |

Changing one part from the lower to the upper interval increases its review probability. Demand is therefore most likely to exceed any fixed capacity when all 100 parts fall in the upper interval. With 93 places this probability stays below 5% for every mix of 100 parts. Estimating waiting times also requires arrival times, review durations and unfinished work from earlier batches.

The **Review demand** panel in the [interactive demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) starts with 22 inputs in the upper interval and 33 review slots. The option **20 upper inputs and 28 slots** reproduces the first row of the table. Two controls change the mix of inputs and the number of places.

<a id="reproduce-the-illustration-with-python"></a>

<a id="calculate-recall-and-the-probability-of-exceeding-capacity-in-python"></a>

<a id="reproducible-calculation-in-python"></a>

<a id="how-does-python-calculate-the-probabilities"></a>

### Calculating the probabilities in Python

The function `window(high, slots)` returns the probability of needing more than `slots` reviews when `high` of 100 parts fall in the upper interval. After *n* parts, the probability of exactly *j* reviews is `weights[j]` divided by 419<sup><i>n</i></sup>. Each new part either leaves the review count unchanged or increases it by one. The program updates both possibilities and adds the probabilities above capacity. It uses the Python standard library and issues no certificate.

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

The 5% limit concerns how many requests a batch generates for review. The 96% coverage guarantee concerns the noise used to protect evaluation records. A team can have high confidence in its estimate of average workload and still face frequent shortages.

<a id="five-questions-before-a-shadow-trial"></a>

<a id="what-else-should-a-site-evaluate"></a>

<a id="which-safeguards-require-separate-evaluation-at-the-site"></a>

<a id="what-should-a-service-check-before-a-trial"></a>

## Evidence needed for a supervised trial

In a supervised trial, a model runs alongside the existing process. Staff record its predictions and retain responsibility for decisions. The prototype examined five questions that also need evidence at the site.

| Question | Laboratory test | Evidence needed at the site |
|---|---|---|
| Which groups have high error or low recall? | The prototype bounded risk and recall in groups made up of whole intervals of a feature. | Groups defined in advance and enough labeled examples, including positive cases |
| How often could demand exceed capacity? | The prototype calculated the chance of needing more reviews than available places, assuming independent responses. | Deadlines, review durations, outstanding work and a plan for excess demand |
| Has the encoder changed? | An encoder turns inputs into features. For a fixed linear encoder, the test compared weights, preprocessing, feature order, the selected feature and outputs on public examples. | Evidence that the model, loading procedure and hardware match an independently stored configuration |
| Does a suspension survive a restart? | After monitoring failed, the service blocked predictions even after restart. A separate test checked whether the table for converting messages into scores matched the evaluated model. | Evidence that every process respects the suspension, including the handling of unfinished requests |
| Has the same record been used twice? | A local registry linked known identifiers to records and blocked reuse across study sets and prediction requests. | A definition of what counts as one record, a way to resolve duplicate identities and a current registry after recovery |

Under these additional safeguards, a failed or inconclusive check calls for withholding the prediction. Failure calls for an investigation of the model or process. An inconclusive finding shows where further evidence is needed.

<a id="which-guarantees-stay-the-same"></a>

<a id="which-privacy-guarantees-apply-to-the-analysis"></a>

<a id="did-the-extra-checks-use-more-private-information"></a>

## Privacy when reusing released summaries

The team could study the wind speed groups because the released summaries already distinguished them. Reusing those summaries required no further access to protected records and no new randomized messages. Collecting a new attribute to study another group would require its own privacy analysis.

For scheduled prediction, central differential privacy limits the effect of replacing one record at a fixed position in one of the disjoint datasets. Local differential privacy covers one authorized randomized message for a new input under a fixed model. The privacy budget ε is at most 1 for the first comparison and at most 2 for the second. The additive allowance δ is zero for both.

[Evaluation results](evidence.md) · [Privacy assumptions](privacy.md) · [Independent evaluation options](participate.md)
