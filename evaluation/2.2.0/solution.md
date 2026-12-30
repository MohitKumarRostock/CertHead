<a id="reference-solution-for-the-private-intervention-exercise"></a>

# How to derive the privacy, failure and cost limits

This solution concerns five independent requests. A single call can seek help for one of them. Every call arrives on time and every available answer is correct. These assumptions allow a direct calculation for a special case of CertHead v2.2.0. An independent reviewer should record the derivation before reading the results.

<a id="probability-ratios-for-one-decision"></a>

## What can the recipient infer from one instruction?

A change at one position alters whether the primary answer is available there. The recipient first sees only which position receives a call or whether the service skips the call. It suffices to bound the probability ratio for each individual outcome. Summing those inequalities gives the same bound for every event.

Let *aⱼ* be the selection probability in the worksheet table for a positive report when *j* of the other four reports are positive. A negative report receives one quarter of that probability.

**A call to the changed position.** Given the other four reports, selection has probability (4/5 + 1/20)*aⱼ* when the primary answer is absent and (1/5 + 1/5)*aⱼ* when present. The two terms in each sum correspond to a positive and a negative report. The ratio is **17/8**. Averaging preserves this ratio because the other four reports have the same distribution in both comparisons.

**A call elsewhere or no call.** For another position, a change in one of its companions’ reports moves the selection probability by at most the largest ratio of adjacent entries, 781/499. Both conditional averages lie between those same two entries after applying the same multiplier for the position’s own report.

The probability left for skipping is 1267/2048 with five negative reports and 1/2 otherwise. The ratio for a skip is therefore at most 1267/1024. Neither bound exceeds **17/8**, so the call to the changed position attains the maximum for the instruction alone.

**If the recipient also sees the source used**, the event “the changed position receives a call and uses the alternative” is observable. Its conditional probability is (4/5)*aⱼ* or (1/5)*aⱼ*. The ratio is **4**. Each full list of randomized reports has a probability ratio of at most four because only one input changed. Subsequent choices use only these reports and independent randomness, so no event can have a larger ratio. The argument assumes timely calls.

<a id="failure-and-prediction-risk"></a>

## How often does a request fail?

Let *m* = 1/8 be the probability that the primary answer is absent and *q* the probability of a positive report. Let *a* and *b* be the average probabilities of a call given a positive and a negative report respectively. Let *c* denote the call probability for a uniformly chosen position. The other four positions report independently, so the number of their positive reports has a binomial distribution with four trials and success probability *q*.

- *q* = (1 + 3*m*)/5 = 11/40.
- *a* is the mean of the five table entries weighted by those binomial probabilities. It equals 1368128641/6553600000, and *b* = *a*/4.
- *c* = *qa* + (1 − *q*)*b* = 99873390793/1048576000000.

Let *F* denote the failure probability after intervention. For a group 2 share *s*, the probability of both answers being absent is *g* = (1 − *s*)*g₁* + *s g₂*. Each source alone is missing while the other is available with probability *m* − *g*. When only the primary answer is absent, substitution prevents a failure with probability 4*a*/5. When only the alternative is absent, substitution introduces a failure with probability *a*/5. Subtracting the second contribution from the first gives the reduction in failures.

**Δ = m − F = 3a(m − g)/5.**

The total failure probability is at most 1/8. A failure without a call requires primary absence. The probability of failure conditional on no call is therefore at most *m*/(1 − *c*) ≤ 5/36.

The score for a positive report is 1/2, so either true outcome gives squared error 1/4. These reports contribute *q*/4 to the mean. Negative reports contribute (1 − *q*)/16 plus half the probability of a false negative. A false negative occurs when an absent primary answer produces a negative report. Its probability is *m*/5, so the extra term is *m*/10. Total loss is 81/640. All three performance requirements hold.

<a id="cost-and-the-boundary-of-support"></a>

## When does a call still save cost?

The primary source costs no more than the alternative used alone. It therefore gives the stricter comparison. The saving over the primary source is smallest at price multiplier *λ* = 1, where calls cost the most. Saving also falls as the overlap *g* increases.

Let *G* be the permitted upper limit on simultaneous absence in each group. Setting *g₁* = *g₂* = *G* attains the largest overlap at every group share. In primary and alternative order, the absence pairs 00, 01, 10 and 11 then have probabilities 1 − 2*m* + *G*, *m* − *G*, *m* − *G* and *G* in each group. All are nonnegative for the limits considered here. Zero overlap in both groups is also feasible at every share.

For an extra fee *d* per call, subtracting all additional costs from the reduction in failures gives the minimum saving per request.

**M(G, d) = 3a(m − G)/5 − 9/2000 − (1/40 + d)c.**

With only the instruction visible and no extra fee, a saving for every permitted distribution requires M(*G*, 0) > 0. Solving this inequality gives *G* strictly below 368084676887/5253613981440, approximately 0.0700631. At equality the largest overlap gives zero saving, while zero overlap still qualifies.

| Upper limit *G* | Minimum saving in failure units per 1,000 requests, rounded | Decision |
|---|---:|---|
| 1/16 | +0.947328 | Supported |
| 3/40 | −0.618371 | Unresolved |

At *G* = 1/16, the smallest extra fee that removes a saving across all allowed conditions is M(1/16, 0)/*c* = **39733803047/3994935631720** failure units per call, approximately 0.00994604. Both this fee and 1/100 give **unresolved**. At either fee the pair of maximum overlaps fails the strict cost condition, while zero overlap in both groups satisfies it.

When the recipient can see which source was used, the decision is **excluded** even with no extra fee. The privacy factor of 4 exceeds the permitted 17/8.

<a id="reproducibility-and-scope"></a>

## How to check the result and interpret its scope

After recording the derivation, a reviewer can run `python -I check_math.py` in this directory with Python 3.10 or later. The program enumerates the possible observations and request outcomes at the relevant overlap values. With `certhead-ai==2.2.0` installed, `python -I check_math.py --compare` also checks the six cases against the released software.

The exercise tests an exact special case. It cannot validate the full verifier, establish the reliability of a service or measure financial returns. Incorrect underlying answers require evidence about how errors and absences coincide. Delayed calls require a timing model and a new analysis of both performance and observable events.
