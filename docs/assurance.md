---
title: Trustworthy AI assurance
description: See why a head can pass all nine CertHead checks while a review team still needs evidence about missed groups, workload and permission to predict.
---

# When should a qualified model stay on hold?

A quality team can have strong evidence for average recall and still miss most defects in one part of its process. It can also meet an average workload target and run out of review slots on a busy shift. These are different questions from the ones the [nine certificates](certificates.md) answer.

<div class="ch-scope" markdown="1">

**Experimental study · Phase 6.2**

The project tested five safeguards in a separate prototype using synthetic tasks and previously released statistics. **CertHead v2.1.0 ships nine certificates.** The additional safeguards are research results outside the released package. The prototype cannot approve a site or authorize service.

</div>

## Five questions before a shadow trial

| Question for the operator | What the prototype checked | What remains for the site |
|---|---|---|
| **Who might we miss?** | Bounds on squared risk and expected recall for prespecified groups formed from complete score intervals. | Define each critical group before assessment. A missing label or too little support leaves the requirement unresolved. |
| **Can the team handle a burst?** | Probability of exceeding the available slots in one fixed window, assuming independent randomized outputs. | Specify the review window, service time, backlog and safe overflow procedure. |
| **Is the same encoder running?** | The enrolled weights, preprocessing, feature order, score selection and outputs on known public examples. | Verify the actual pretrained encoder, loader, hardware and independently retained configuration. The experiment used a deterministic linear example. |
| **Will a stop persist?** | A local hold after a monitoring failure, including a restart and a check that the decoder belongs to the issuing assessment. | Demonstrate that every worker honors the stop and reconcile any work already in progress. |
| **Has this unit already been used?** | A local registry linked known aliases and refused reuse across protected roles and fresh input requests. | Establish the privacy unit, identity mapping and freshness of the registry after restoration. Unknown links cannot be inferred from the evidence. |

A failed requirement and an unresolved requirement both justify withholding a prediction. They call for different follow-up. A demonstrated failure calls for a review of the model or process. An unresolved result may mean that the evidence cannot answer the question.

## Why an average can hide missed events

In a synthetic inspection task, 4,000 of the 4,200 positives took the high route and 200 took the low route. Only the highest randomized output triggered review. The two-symbol head flagged a positive with probability 369/419 on the high route and 50/419 on the low route.

<div class="ch-compare" markdown="1">
<div markdown="1">

**84.44%**

Expected recall across all 4,200 positives

</div>
<div markdown="1">

**11.93%**

Expected recall among the 200 low-route positives

</div>
</div>

The overall value is (4,000 × 369 + 200 × 50) / (4,200 × 419). Both figures are exact expectations rounded for display, calculated from a known synthetic design. Their difference does not identify the cause of a missed event. A defect subtype absent from the released statistics cannot be reconstructed from an interval label.

Even with more observations, the same head would still flag each low-route positive with probability 50/419. A 70% recall requirement in every low interval is therefore an intentionally demanding diagnostic. A site should specify meaningful groups and obligations before seeing outcomes.

## Why a mean cannot size a queue

Suppose a fixed window contains 20 high-route inputs and 80 low-route inputs. One independent randomized symbol per input gives **27.16 expected reviews**. With 28 slots, the chance of needing a 29th slot is **33.17%**. The illustrative target of at most 5% overflow requires 33 slots for this mix.

| Fixed mix of 100 inputs | Slots | Chance of more reviews than slots |
|---|---:|---:|
| 20 high and 80 low | 28 | 33.17% |
| 20 high and 80 low | 32 | 5.30% |
| 20 high and 80 low | 33 | 2.86% |
| Worst mix for this two-symbol head | 92 | 7.90% |
| Worst mix for this two-symbol head | 93 | 3.83% |

Moving any input to the high route increases its probability of review. All 100 high therefore give the largest overflow probability. The 93-slot figure protects against every fixed mix in this example. Actual staffing needs depend on arrival patterns, time per review and the consequences of delay.

### Reproduce the illustration with Python

This calculation counts the possible flags using integer weights. It needs no data, external libraries or CertHead installation. It reproduces the two illustrations above. It does not run the experimental controls or create a certificate.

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
print(f"Overall {float(recall):.2%}, low route {50/419:.2%}")
for high, slots in [(20, 28), (20, 32), (20, 33), (100, 92), (100, 93)]:
    print(high, slots, f"{float(window(high, slots)):.2%}")
```

The 5% tolerance concerns the draws in a single window. The 96% statistical coverage concerns release noise on fixed assessment cohorts. Neither quantity sets the privacy budget.

## Which guarantees stay the same?

The central guarantee is ε ≤ 1, δ = 0 for one fixed-position replacement across disjoint roles. The local guarantee is ε ≤ 2, δ = 0 for one authorized randomized symbol for a fresh input under a fixed model. The additional industrial calculations reused released statistics and drew no new symbols. Measuring an unrecorded attribute on protected records would need a separately reviewed design.

[See the evaluation results](evidence.md) · [Review privacy assumptions](privacy.md) · [Plan an independent evaluation](participate.md)
