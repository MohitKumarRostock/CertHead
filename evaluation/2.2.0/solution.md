<a id="reference-solution-for-the-private-intervention-exercise"></a>

<a id="how-to-derive-the-privacy-failure-and-cost-limits"></a>

# Derivation of privacy, failure and cost bounds

An independent reviewer records the derivation before consulting this solution. The exercise considers five independent requests. The service may consult a second source for at most one request. This consultation is called a **call**. Every call arrives on time and every available answer is correct. These assumptions define a special case of CertHead v2.2.0.

<a id="probability-ratios-for-one-decision"></a>

<a id="what-can-the-recipient-infer-from-one-instruction"></a>

## Privacy of the selection instruction

The comparison concerns two batches that differ only in whether the primary answer is available at one position. Initially, the recipient sees only the instruction identifying the position selected for a call or indicating that no call is made. A bound on the probability ratio for each individual outcome also holds for any event, since the probabilities of its constituent outcomes add.

A positive report is more likely when the primary answer is absent. Let *aⱼ* denote the selection probability in the worksheet table for a positive report when *j* of the other four reports are positive. A negative report receives one quarter of that probability.

**A call to the changed position.** Given the other four reports, selection has probability (4/5 + 1/20)*aⱼ* when the primary answer is absent and (1/5 + 1/5)*aⱼ* when present. The two terms in each sum correspond to a positive and a negative report. The ratio is **17/8**. Averaging preserves this ratio because the other four reports have the same distribution in both comparisons.

**Selection of another position.** A change in one of the other four reports can move the selection probability of a given position between two adjacent table entries. The largest ratio of adjacent entries is 781/499. Both conditional averages lie between the same two entries after applying the common multiplier for the position’s own report.

**No selection.** The probability of making no call is 1267/2048 with five negative reports and 1/2 otherwise. Its probability ratio is therefore at most 1267/1024. Neither this bound nor 781/499 exceeds **17/8**. Selection of the changed position thus attains the largest ratio when only the instruction is visible.

**If the recipient also sees the source used**, the event “the changed position receives a call and uses the alternative” is observable. Its conditional probability is (4/5)*aⱼ* or (1/5)*aⱼ*. The ratio is **4**. Each full list of randomized reports has a probability ratio of at most four because only one input changed. Subsequent choices use only these reports and independent randomness, so no event can have a larger ratio. The argument assumes timely calls.

<a id="failure-and-prediction-risk"></a>

<a id="how-often-does-a-request-fail"></a>

## Failure probability and prediction risk

Let *m* = 1/8 be the probability that the primary answer is absent and *q* the probability of a positive report. Let *a* and *b* be the average probabilities of a call given a positive and a negative report respectively. Let *c* denote the call probability for a uniformly chosen position. The other four positions report independently, so the number of their positive reports has a binomial distribution with four trials and success probability *q*.

- *q* = (1 + 3*m*)/5 = 11/40.
- *a* is the mean of the five table entries weighted by those binomial probabilities. It equals 1368128641/6553600000, and *b* = *a*/4.
- *c* = *qa* + (1 − *q*)*b* = 99873390793/1048576000000.

Let *F* denote the failure probability after intervention. Let *s* be the proportion of requests from group 2, and let *g₁* and *g₂* be the probabilities that both sources lack the answer in groups 1 and 2, respectively. The overall probability of simultaneous absence is *g* = (1 − *s*)*g₁* + *s g₂*. The probability that only the primary answer is absent is *m* − *g*. The probability that only the alternative answer is absent is the same.

When only the primary answer is absent, substitution prevents a failure with probability 4*a*/5. When only the alternative is absent, substitution introduces a failure with probability *a*/5. The difference between the weighted contributions gives the reduction in failures, denoted by Δ.

**Δ = m − F = 3a(m − g)/5.**

The total failure probability is at most 1/8. A failure without a call requires primary absence. The probability of failure conditional on no call is therefore at most *m*/(1 − *c*) ≤ 5/36.

The score for a positive report is 1/2, so either true outcome gives squared error 1/4. These reports contribute *q*/4 to the mean. Negative reports contribute (1 − *q*)/16 plus half the probability of a false negative. A false negative occurs when an absent primary answer produces a negative report. Its probability is *m*/5, so the extra term is *m*/10. Total loss is 81/640. All three performance requirements hold.

<a id="cost-and-the-boundary-of-support"></a>

<a id="when-does-a-call-still-save-cost"></a>

## Minimum saving and the cost threshold

The primary source costs no more than the alternative used alone. It therefore provides the more demanding comparison. The smallest saving relative to the primary source occurs at price multiplier *λ* = 1, when calls cost the most. The saving also decreases as the probability *g* of simultaneous absence increases.

Let *G* be the upper limit on simultaneous absence in each group. Setting *g₁* = *g₂* = *G* attains the largest possible value of *g* for every group mixture. For each source, 1 denotes absence and 0 denotes availability. With the primary source first, the pairs 00, 01, 10 and 11 then have probabilities 1 − 2*m* + *G*, *m* − *G*, *m* − *G* and *G*, respectively. All are nonnegative for the limits considered here. Zero overlap in both groups is also feasible at every group mixture.

For an extra fee *d* per call, let *M(G, d)* denote the minimum saving per request in units of the cost of one failure. Subtracting the additional costs from the reduction in failures gives

**M(G, d) = 3a(m − G)/5 − 9/2000 − (1/40 + d)c.**

With only the instruction visible and no extra fee, a saving for every permitted distribution requires M(*G*, 0) > 0. Solving this inequality gives *G* strictly below 368084676887/5253613981440, approximately 0.0700631. At equality the largest overlap gives zero saving, while zero overlap still qualifies.

| Upper limit *G* | Minimum saving in failure units per 1,000 requests, rounded | Decision |
|---|---:|---|
| 1/16 | +0.947328 | Supported |
| 3/40 | −0.618371 | Unresolved |

At *G* = 1/16, the smallest extra fee at which a positive saving is no longer guaranteed is M(1/16, 0)/*c* = **39733803047/3994935631720** failure units per call, approximately 0.00994604. The decision is **unresolved** at both this fee and 1/100. At either fee the largest permitted overlap in both groups fails the strict cost condition, while zero overlap in both groups satisfies it.

When the recipient can see which source was used, the decision is **excluded** even with no extra fee. The privacy factor of 4 exceeds the permitted 17/8.

<a id="reproducibility-and-scope"></a>

<a id="how-to-check-the-result-and-interpret-its-scope"></a>

## Reproducibility and scope of the result

After recording the derivation, a reviewer can run `python -I check_math.py` in this directory with Python 3.10 or later. The program enumerates the possible observations and request outcomes at the relevant overlap values. With `certhead-ai==2.2.0` installed, `python -I check_math.py --compare` also checks the six cases against the released software.

This exact calculation applies to a special case. Establishing the correctness of the full verifier, operational reliability or financial returns requires separate evidence. If available answers can be wrong, the analysis needs information about how errors and absences coincide. Delayed calls require a timing model and a new analysis of both performance and observable events.
