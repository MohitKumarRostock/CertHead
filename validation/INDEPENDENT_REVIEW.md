# Independent review of CertHead 2.1.0

Choose **V3** for an exact calculation, **V5** for a privacy review, or both. V3 needs only the inputs below. If you choose both, finish V3 before following any links or reading source code. The published protocol, dashboard and code contain answers.

Record the date, this worksheet's commit, your relationship to the project, any assistance or prior exposure to results, chosen checks and planned repetitions. Keep a dated local copy of your original findings and any later corrections. Use no private records.

## V3 · Independent calculation

Work by hand or write your own program without importing CertHead or using a supplied solution. Use exact fractions. Record how you will establish the global minimum and how you will compare the channel probabilities.

### A. Minimum prediction risk

An ordered, balanced binary tree has eight finest leaves. Each split divides a block in half. A pruning either keeps a node as a leaf or splits it and prunes both children. Keep zero-weight positions in the tree.

| Position | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Weight | 1 | 1 | 2 | 0 | 2 | 0 | 1 | 1 |
| Target | 0 | 0 | 1 | 1 | 0 | 0 | 1 | 1 |

1. Allow at most four leaves in the pruning. Choose **one shared decoder** of length *k* from 1 to 4. Its entries form a nondecreasing sequence from the grid `0, 1/5, 2/5, 3/5, 4/5, 1`, with repeats allowed. Also allow the singleton `(1/2)`.
2. Assign one index from 1 to *k* to each pruned leaf. All positions in that leaf share the index. Assignments are unrestricted. Emit the assigned index with probability `4/(k+3)` and each other index with probability `1/(k+3)`. Predict the decoder entry at the emitted index.
3. For each position, average squared prediction error over the emitted index. Take the weighted mean over positions, dividing by total weight. Minimize over prunings, decoders and assignments.

**Record** the exact minimum, a minimizing pruning, decoder and assignments, and why no other permitted choice does better. A witness by itself gives only an upper bound. Optional cross-checks include the minima with leaf caps 1, 2 and 3.

### B. Industrial channel

This is a separate mechanism. For each of *k* = 2 and *k* = 3, form a matrix with one row per assigned index and one column per emitted symbol. Give the assigned symbol weight 369 and each other symbol weight 50. Normalize within each row.

**Record** each matrix, its row sums, and for each output column the largest ratio of probabilities across ordered pairs of rows. Give the maximum over columns for each matrix.

### Compare only after saving your work

Compare the four-leaf-cap minimum, row sums and maximum ratios with the [V3 acceptance criteria](https://mohitkumarrostock.github.io/CertHead/validation.html#v3-check-the-mathematics-independently) and [reference calculation](check_math.py). For the tagged comparison, follow V1 and run `python -m examples.finite_law` from the source root. Trace [`replay`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/examples/finite_law.py#L36) to [`optimize`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/optimizer.py#L122). Different minimizing witnesses can have the same risk.

## V5 · Privacy accounting worksheet

Use the [V1 environment](https://mohitkumarrostock.github.io/CertHead/validation.html#v1-install-from-a-clean-environment) and [tagged source](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0) at `84dd7233e08665cf83180b860c857557f5608d69`. Review the nine-check workflow. The claims are **ε ≤ 1** for a single fixed-position replacement in disjoint protected rosters and **ε ≤ 2** for one authorized message comparing any two fresh inputs under the same head. Both use **δ = 0**.

Fill one row per role. Derive an upper bound on the **joint** change in the whole released vector. Give the Laplace rate and its reciprocal scale in the implementation's integer units. Explain the effect of rounding. For a message, use the worst probability ratio and its natural logarithm.

| Role | What changes and what is released? | Sensitivity or ratio | Rate and scale | ε and assumptions |
|---|---|---|---|---|
| Screen | | | | |
| Conditional training | | | | |
| Assessment, each planned period | | | | |
| One input message | | | N/A | |

For each question, cite a code location and distinguish software checks from assumptions about the site.

| Question | Starting points in v2.1.0 |
|---|---|
| What must be fixed before accessing protected values? Could two aliases represent one unit, even across periods or across central and local accounts? | [`Task.start`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/sdk20.py#L80), [initial reservation](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/renewal19.py#L217), [`Renewal.observe`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/renewal191.py#L88) |
| If one replacement changes both the routed leaf and the event label, does the bound cover every affected statistic, including the assessment workload terms? Which downstream comparisons reuse one release? | [`accumulate` and `release`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/upgrade_math.py#L41), [`emit`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/operations_math.py#L29), [`laplace_noise`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/privacy.py#L119) |
| What crosses the device boundary? How does decoding an existing symbol compare with drawing again? What if an input fails after reservation, or two workers claim the same remaining allowance? | [`_Sender.message`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/operations18.py#L119), [`randomize`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/privacy.py#L34), [ledger reservations](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/ledger.py#L195) |

From the tagged source root, run the synthetic ledger suite. The second command isolates a supplementary test of repeat use and expiry with noise fixed at zero.

```sh
python -m unittest discover -v -s tests -p "test_ledger.py"
python -m unittest discover -v -s tests -p "test_v20_sdk.py" -k test_regression_query_and_expiry
```

Record test counts and outcomes. Explain when the maximum role budget applies, what changes if a record is reused, why a repeat draw is refused and what keeps a spent charge in force. [V5](https://mohitkumarrostock.github.io/CertHead/validation.html#v5-review-privacy-accounting) requires both a reasoned accounting review and passing ledger tests. Test results alone cannot establish differential privacy.

## Report your findings

Use the [evaluation template](REPORT_TEMPLATE.md) for each attempted check. Record Pass, Fail, Inconclusive or Blocked and explain discrepancies. Running the supplied calculation alone counts as reproduction. Keep logs, identifiers and sensitive findings private. Use [private reporting](https://github.com/MohitKumarRostock/CertHead/security/policy) for suspected privacy, certification or authorization faults. Public summaries and dashboard listing are optional.
