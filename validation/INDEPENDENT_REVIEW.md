# Independent review of CertHead 2.1.0

**V3** concerns an independent mathematical calculation. **V5** concerns privacy accounting. Reviewers may complete either or both. V3 requires only the inputs on this page. The protocol, dashboard and code contain reference results. Record both V3 calculations before following links, reading the source or starting V5.

Record the date and identify the worksheet you used.

- For a copy from the repository, record the Git commit.
- For a copy from the evaluation kit, record the identifier in `KIT_ID.txt`.
- For a separate download, record the SHA-256 checksum of the worksheet file.

The review should identify prior involvement with the project, any assistance received and any results already known. Specify the planned checks and number of repetitions before starting. Keep a dated local copy of the findings and record corrections separately. The exercise uses only public inputs and synthetic tests.

## V3 · Independent calculation

The review may use a hand calculation or an independently written program. The calculation must use exact fractions and proceed without importing CertHead or consulting a supplied solution. The report should explain how the method establishes the global minimum in part A and compares the conditional probabilities in part B.

### A. Minimum prediction risk

The eight positions in the table are the leaves of an ordered, balanced binary tree. The root contains all eight positions. Each split divides a consecutive block into two equal halves. At each internal node, a pruning either stops and treats that node as a leaf or keeps the split and applies the same rule to both children. Positions of zero weight remain in the tree.

| Position | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Weight | 1 | 1 | 2 | 0 | 2 | 0 | 1 | 1 |
| Target | 0 | 0 | 1 | 1 | 0 | 0 | 1 | 1 |

1. Consider all prunings with at most four leaves. Each pruning uses **one shared decoder**, a list of *k* scores with *k* between 1 and 4. The scores form a nondecreasing sequence from the grid `0, 1/5, 2/5, 3/5, 4/5, 1`. Repeated scores are permitted. The single-entry decoder `(1/2)` is also permitted.
2. Assign one index from 1 to *k* to each leaf of the pruning. Every position in that leaf shares the index. There are no restrictions on how often an index is assigned.
3. For each position, emit its assigned index with probability `4/(k+3)` and each alternative index with probability `1/(k+3)`. The prediction is the decoder score at the emitted index.
4. Average the squared prediction error over the possible emitted indices at each position. Multiply each expected error by the corresponding weight, sum over positions and divide by the total weight. Minimize this risk over all permitted prunings, decoders and assignments.

**Record your result.** Give the exact minimum and one pruning, decoder and assignment that attain it. Explain why every permitted choice has risk at least as large. Giving a single feasible model establishes only an upper bound on the minimum. As an optional cross-check, calculate the minima when the maximum number of leaves is 1, 2 or 3.

<a id="b-industrial-channel"></a>

### B. Randomized response and the privacy of an input

The second calculation examines how the probability of each transmitted symbol depends on the input. It uses the randomized response mechanism in the historical simulation. For each of *k* = 2 and *k* = 3, form a matrix with one row per input index assigned by the model and one column per possible transmitted index, or *symbol*. Within a row, assign weight 369 to the corresponding symbol and weight 50 to every other symbol. Divide each entry by its row total.

**Record your result.** Give both probability matrices and their row sums. For each column, consider all ordered pairs of rows and calculate the largest ratio of their probabilities in that column. Report the maximum of these ratios over columns for each matrix.

### Compare only after saving your work

Save the independent calculation before consulting the [V3 acceptance criteria](https://mohitkumarrostock.github.io/CertHead/validation.html#v3-check-the-mathematics-independently) and [reference calculation](check_math.py). Compare the minimum for at most four leaves, the row sums and the maximum ratios. Different choices of pruning, decoder and assignment can attain the same minimum risk.

For the software comparison, prepare the environment specified in V1 and run `python -m examples.finite_law` from the root of the v2.1.0 source tree. Follow the calls from [`replay`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/examples/finite_law.py#L36) to [`optimize`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/optimizer.py#L122).

## V5 · Privacy accounting worksheet

The privacy review uses the [V1 environment](https://mohitkumarrostock.github.io/CertHead/validation.html#v1-install-from-a-clean-environment) and [v2.1.0 source](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0) at commit `84dd7233e08665cf83180b860c857557f5608d69`. It examines the two privacy guarantees among the nine requirements. The privacy parameters are ε and δ. For each permitted change, the probability of any observable event can increase by at most a factor exp(ε). The additive allowance δ is zero.

- **Central differential privacy.** The privacy budget is ε ≤ 1 for replacement of one record at a fixed position in one of the disjoint protected datasets.
- **Local differential privacy.** The privacy budget is ε ≤ 2 for one authorized randomized message when comparing any two admissible inputs under the same prediction head.

The two bounds require separate derivations. For each release of statistics, bound the sum of the absolute changes across the **entire vector** when one record is replaced. Give the Laplace rate and its reciprocal, the scale, in the implementation’s integer units. Explain how rounding affects the calculation. For the input message, calculate the largest probability ratio and its natural logarithm.

Complete one row per release. Repeat the evaluation row for each planned period.

| Stage | What changes and what is released? | Sensitivity or ratio | Rate and scale | ε and assumptions |
|---|---|---|---|---|
| Screening | [Specify the replacement and released statistics.] | [Bound the joint change.] | [Give both values.] | [Derive ε and state assumptions.] |
| Training if screening permits it | [Specify the replacement and released statistics.] | [Bound the joint change.] | [Give both values.] | [Derive ε and state assumptions.] |
| Evaluation in one planned period | [Identify the period, replacement and released statistics.] | [Bound the joint change.] | [Give both values.] | [Derive ε and state assumptions.] |
| One input message | [Define the input pair and observable message.] | [Give the largest probability ratio.] | Not applicable | [Derive ε and state assumptions.] |

For each question, cite the relevant code and distinguish checks the software performs from conditions the site must establish.

| Question | Starting points in v2.1.0 |
|---|---|
| What must be fixed before accessing protected values? Could different identifiers represent the same protected record across periods or across the training and inference accounts? | [`Task.start`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/sdk20.py#L80), [initial reservation](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/renewal19.py#L217), [`Renewal.observe`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/renewal191.py#L88) |
| Can a single replacement change both the assigned leaf and the true class? Does the bound include all affected statistics, including the review sums in the evaluation? Which comparisons use the same released statistics? | [`accumulate` and `release`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/upgrade_math.py#L41), [`emit`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/operations_math.py#L29), [`laplace_noise`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/privacy.py#L119) |
| What information leaves the device? How does decoding the same message twice differ from drawing another message? What happens if processing fails after the device reserves the privacy budget or if two processes request the same remaining budget? | [`_Sender.message`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/operations18.py#L119), [`randomize`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/privacy.py#L34), [ledger reservations](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/ledger.py#L195) |

Run both commands from the root of the v2.1.0 source tree. The first command runs tests of the privacy ledger with synthetic data. The second tests repeated use of an input and expiry of authorization with noise fixed at zero.

```sh
python -m unittest discover -v -s tests -p "test_ledger.py"
python -m unittest discover -v -s tests -p "test_v20_sdk.py" -k test_regression_query_and_expiry
```

Record how many tests ran and how many passed, failed or were skipped. Explain when the largest budget for a single release bounds the total privacy loss and what changes if records are reused. Explain why the software refuses a repeated draw and how it preserves a committed charge after failure.

[V5](https://mohitkumarrostock.github.io/CertHead/validation.html#v5-review-privacy-accounting) requires both a mathematical justification of the privacy accounting and passing ledger tests. Test results alone cannot establish differential privacy.

## Report your findings

Use the [evaluation template](REPORT_TEMPLATE.md) for each attempted check. Record Pass, Fail, Inconclusive or Blocked and explain any discrepancy. Running only the supplied calculation counts as reproduction. An independent calculation requires your own derivation or program.

Keep logs, personal identifiers and sensitive findings private. The [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy) covers suspected privacy violations, incorrect certificates and unauthorized predictions. Sharing a public summary and listing it on the dashboard are separate choices.
