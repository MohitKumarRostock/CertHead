# Reference solution for the private intervention exercise

The exercise fixes the five-position schedule, correct answers whenever available and timely calls. These assumptions make it possible to evaluate a special case of CertHead v2.2.0 without solving the general optimization problem.

## Probability ratios for one decision

For a finite observation, a bound on every individual outcome extends to any event by summation. Let *aⱼ* denote the entry in the worksheet table for *j* positive reports among a position’s companions.

Suppose the changed position is the one called. Conditional on the companion reports, its selection probability is (4/5 + 1/20)*aⱼ* when its primary answer is absent and (1/5 + 1/5)*aⱼ* when present. The ratio is **17/8**. The companions have the same distribution in both comparisons, so this ratio holds after averaging.

For a call to another position, changing one companion report changes the corresponding selection probability by a factor of at most 781/499, the largest adjacent ratio in the table. Both conditional averages lie between the same two values. For a skip, the table gives probability 1267/2048 with five negative reports and 1/2 otherwise. The skip ratio is at most 1267/1024. Thus the largest ratio for the instruction alone is **17/8**.

Disclosing which procedure was used makes the event “the changed position is called and uses the alternative” observable. Its probability conditional on the companion reports is (4/5)*aⱼ* or (1/5)*aⱼ*. The ratio is **4**. No event has a larger ratio because each complete vector of randomized reports has ratio at most four and the subsequent choices use only those reports and independent randomness. This argument uses the assumption that all calls are timely.

## Failure and prediction risk

Let *q* denote the positive report probability, *a* the average selection probability given a positive report and *b* its counterpart for a negative report. The number of positive companion reports has the binomial distribution with four trials and probability *q*. Consequently,

- *q* = (1 + 3*m*)/5 = 11/40.
- *a* is the mean of the five table entries weighted by those binomial probabilities. It equals 1368128641/6553600000, and *b* = *a*/4.
- *c* = *qa* + (1 − *q*)*b* = 99873390793/1048576000000.

For group 2 share *s*, write *g* = (1 − *s*)*g₁* + *s g₂*. The events “only the primary answer is absent” and “only the alternative answer is absent” each have probability *m* − *g*. In the first case, substitution prevents a failure with probability 4*a*/5. In the second, it introduces one with probability *a*/5. Thus the reduction in failure probability is

**Δ = m − F = 3a(m − g)/5.**

The overall failure probability is at most 1/8. Failure without a call requires primary absence. The conditional probability is therefore at most *m*/(1 − *c*) ≤ 5/36. The positive report contributes *q*/4 to squared loss. A negative report contributes (1 − *q*)/16 plus half the probability of a false negative. Since the false negative probability is *m*/5, this extra term equals *m*/10. Total loss is 81/640. All three performance requirements hold.

## Cost and the boundary of support

The primary procedure costs no more than the alternative for every multiplier. The smallest saving relative to the primary occurs at *λ* = 1. It decreases with *g*. The worst overlap *g* = *G* is attained by setting *g₁* = *g₂* = *G*. In primary and alternative order, the four probabilities of absence pairs 00, 01, 10 and 11 are then 1 − 2*m* + *G*, *m* − *G*, *m* − *G* and *G* in each group. All are nonnegative for the caps in this exercise. Choosing both overlaps zero is also feasible at every share.

The minimum saving per request is

**M(G, d) = 3a(m − G)/5 − 9/2000 − (1/40 + d)c.**

With the instruction alone and zero additional fee, uniform support requires *G* strictly below 368084676887/5253613981440, approximately 0.0700631. This follows by solving M(*G*, 0) > 0. At equality the largest overlap gives zero saving, while zero overlap still qualifies.

| Upper limit *G* | Minimum saving in failure units per 1,000 requests, rounded | Decision |
|---|---:|---|
| 1/16 | +0.947328 | Supported |
| 3/40 | −0.618371 | Unresolved |

At *G* = 1/16, the smallest additional fee that removes uniform support is M(1/16, 0)/*c* = **39733803047/3994935631720** failure units per call, approximately 0.00994604. Equality and a fee of 1/100 both give **unresolved**. At either fee the pair of maximum overlaps fails the strict cost condition, while the pair of zero overlaps satisfies it. Disclosing the supplier gives **excluded** even with no additional fee because 4 exceeds 17/8.

## Reproducibility and scope

After recording the independent derivation, a reviewer can run `python -I check_math.py` from this directory using Python 3.10 or later. The program enumerates conditional observations and the request outcomes at the relevant overlap values. With the published distribution `certhead-ai==2.2.0` installed, `python -I check_math.py --compare` also checks the predictions against the software.

The exercise tests an exact special case. It cannot validate the full verifier, establish the reliability of a service or measure financial returns. Incorrect underlying answers require evidence about how errors and absences coincide. Delayed calls require a timing model and a new analysis of both performance and observable events.
