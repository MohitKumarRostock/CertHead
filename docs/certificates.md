# The nine certificates

**A qualifying decision requires all nine checks on the same head and the same assessment cohort.** The two privacy claims follow from the mechanisms and their assumptions. The seven performance claims share a statistical coverage guarantee. A historical pass alone cannot authorize a new request.

## Which guarantees are being combined?

The scheduled workflow asks three questions. Checks **1–2** bound average loss and the risk gap to the best rule in a fixed family. Checks **3–4** specify what an observer can learn when a protected record changes or a new input is substituted. Checks **5–9** assess detection, benchmark improvement, costs and review workload.

A review team can accept a risk bound and still lack capacity for the expected number of flags. For example, suppose every other requirement passes and the workload interval is 12–15%. A limit of 20% passes, 10% fails and 14% leaves the check inconclusive. Only the first policy would permit qualification. These are illustrative values. In an evaluation, register the policy before protected access.

## Read the decision

The SDK returns exact rational endpoints in each report. Use the recorded status when an endpoint rounds to the threshold. The following rules apply to the scheduled `Task` workflow.

| Check and field | Passing rule | Interpretation |
|---|---|---|
| 1. Prediction risk · `risk` | Upper bound ≤ 0.10 | Expected squared error on the normalized target. For binary targets this is the single-score Brier loss. |
| 2. Excess risk · `excess` | Upper bound ≤ 0.01 | Risk above the best risk in the registered comparison family on this cohort. |
| 3. Central privacy · `central` | ε ≤ 1, δ = 0 | Replacement of one protected record at a fixed position in disjoint roles. |
| 4. Input privacy · `local` | ε ≤ 2, δ = 0 | One authorized randomized symbol for a fresh input. |
| 5. Recall · `recall` | Lower bound ≥ 70% | Expected fraction of true high events flagged. |
| 6. False positive rate · `false_alarm` | Upper bound ≤ 20% | Expected fraction of other records flagged. |
| 7. Relative improvement · `improvement` | At least 5% by paired margin | Reduction in expected squared error against the fixed public benchmark. |
| 8. Savings · `cost_saving` | Lower bound strictly positive | Benchmark cost minus head cost, evaluated on the same records. |
| 9. Workload · `capacity` | Upper bound ≤ registered limit | Expected fraction of all records flagged for review. |

For an inclusive cap, an interval entirely above it is `REJECTED`. An interval crossing it is `INCONCLUSIVE`. The direction reverses for a minimum. Strict savings use a different boundary. A savings interval ending at zero rules out a strictly positive gain. Both rejection and uncertainty block qualification. If the data cannot establish positive support for a class, its conditional rate remains inconclusive.

## Compare the right quantities

**Scale and events.** The bounded regression workflow clips each target to its registered range and rescales it to [0, 1]. A true event begins at the physical midpoint, before numerical rounding. A decoded score of at least 0.5 triggers review. Multiply a normalized squared error by the squared range width to recover squared physical units for the clipped target. No bound on error beyond the clipping limits follows.

**Excess risk.** For *L* intervals, the family includes one, two or three distinct levels on a grid of 21 scores. All assignments to the intervals are allowed. The number of descriptions is

**21 + 210 × 2<sup>L</sup> + 1,330 × 3<sup>L</sup>.**

Three intervals give 37,611 descriptions, whereas the fitting procedure returns 12 candidate heads. A small excess bounds the gap to the larger comparison family on those intervals. A different encoder or partition could do better.

**Improvement.** Let *B* be the benchmark risk and *R* the candidate risk. CertHead requires positive lower support for *B* and a nonnegative lower bound for **0.95 × B − R**. The paired calculation preserves information shared by the two risks. A separately displayed interval for the percentage reduction can be wider. Use the margin to explain the verdict.

**Cost and workload.** For each record, let *p* be its probability of review. A true event costs *miss × (1 − p) + review × p* in expectation. Other records cost *(false alarm + review) × p*. Averaging over the cohort gives expected cost. Averaging *p* gives workload. Multiply per-record values by 1,000 for reports in those units. A workload limit of 0.45 means at most 450 expected reviews per 1,000 records. An actual queue can exceed that level.

## Why the guarantees hold together

### Privacy mechanisms

The encoder and preprocessing must be fixed independently of protected records and operate record by record. The public schedule must assign each protected unit to at most one central release. Stable identifiers help detect repeats. The operator remains responsible for aliases, membership, private logs and the trusted execution boundary.

In `upgrade_math` and `operations_math`, the integer scale is **S = 419 × 16,000²**. Replacing one record changes the vector of cell masses by at most 2S in total absolute difference. The centered square, benchmark loss term and two review sums together add at most S/4 + S/2 + S/4. The benchmark must use ticks 5 through 15 on the 20-step scale for this argument.

Independent Laplace noise has scale 2S for fitting and 3S for screening and assessment. Flooring each noisy integer statistic preserves the privacy bound. Parallel composition over the disjoint roles gives central ε ≤ 1. Repeated measurements of the same machine or person do not receive a whole-history guarantee.

For a channel with *k* symbols, the assigned symbol has probability 369/(319 + 50*k*) and each alternative has probability 50/(319 + 50*k*). The largest likelihood ratio is 369/50, below exp(2). One symbol supplies both the score and flag. Additional draws, raw routing information or input-dependent transmission require a separate analysis.

### Simultaneous performance bounds

1. The screen releases 4*L* + 2 entries. Each assessment releases 4*L* + 4. With at most four intervals and five assessments, there are at most 118 entries in the joint accuracy calculation.
2. Each entry has an integer error obtained by flooring centered Laplace noise of scale 3S. An absolute error greater than 24S has probability at most exp(−8).
3. Adding the failure probabilities gives joint coverage of at least **1 − 118 × exp(−8) > 96%**. The same region covers the comparisons for every locked candidate. The fitting table needs no accuracy event because the procedure assesses the candidates actually produced.
4. The arithmetic accounts for target rounding. If *d* = 1/32,000, the correction is *d*(2 − *d*) for a single squared risk and 2*d* for a difference of risks. Event membership is established before rounding.

The 96% figure concerns the noise added for differential privacy for these fixed cohorts. It does not describe future accuracy, the probability that an observed pass is correct, or the realized errors of individual service messages. A longer schedule requires a new joint calculation. See [Scientific foundations](foundations.md) for the separate assumptions needed for population inference.

### Read a bound in operational units

In the [wind study](wind.md), the third assessment of head 0 gave an upper bound of 0.051105 on normalized risk. With a 1,600 kW range, this gives a root mean squared error bound of at most 362 kW after rounding up. It concerns the clipped target, averaged over that cohort and the randomized channel. It does not cap the error of any one message.

The upper workload bound in that assessment was 228.43 expected reviews per 1,000 requests against a ceiling of 450. This passes the stated requirement. An operator who needs an absolute staff limit per hour would need a separate admission rule and analysis.

## What the averages can hide

The recall check pools true events across the cohort. It cannot establish the same recall in every score interval. The workload check bounds the expected fraction of flags. It cannot tell a supervisor how often the queue will exceed a particular size. The [assurance example](assurance.md) shows how to calculate both differences without accessing protected records.

## What a pass permits

At first selection, eligible heads are ranked by upper expected cost, then upper risk and index. The selected head must pass again for renewal. Replacing it requires a qualifying challenger with a paired cost advantage strictly above the configured minimum in two successive periods under the same cost weights. This second comparison is against the current head. Certificate 8 always uses the public benchmark.

A fresh, unexpired authorization permits shadow predictions only. Check the live authority before sending a message. Arithmetic replay can verify intervals and recorded decisions without establishing sensor authenticity, identity uniqueness or permission to serve.
