<a id="independent-review-of-certhead-210"></a>

<a id="how-to-check-the-mathematics-and-privacy-of-certhead-210"></a>

# Independent review of prediction risk and privacy in CertHead 2.1.0

This worksheet supports two assessments. **V3** examines the minimum prediction error and the information a recipient can infer from one message. **V5** examines how the software limits privacy loss across operations. Reviewers may undertake either assessment or both.

The worksheet supplies all inputs for V3. The protocol, dashboard and source code contain reference answers. An independent V3 assessment requires a record of both results before the reviewer follows links, reads the source code or begins V5.

The review record includes the date and an identifier for the worksheet used.

- For a copy from the repository, record the Git commit.
- For a copy from the evaluation kit, record the identifier in `KIT_ID.txt`.
- For a separate download, record the SHA-256 checksum of the worksheet file.

Before starting, the reviewer records the planned checks and number of attempts, prior project involvement, expected assistance and any results already known. A dated local copy preserves the initial findings. A separate note documents any corrections. The exercise uses public inputs and synthetic tests.

<a id="v3--independent-calculation"></a>
<a id="v3-independent-calculation"></a>

<a id="v3--can-another-reviewer-derive-the-results"></a>

<a id="v3-can-another-reviewer-derive-the-results"></a>

## V3 · Independent derivation of the risk and privacy limits

The reviewer may use exact fractions in a hand calculation or an independently written program. Independent review excludes importing CertHead or consulting its solution. Part A requires proof that no permitted model can attain a smaller error. Part B compares the probabilities of messages under different inputs.

<a id="a-minimum-prediction-risk"></a>

<a id="a-how-small-can-the-average-squared-error-be"></a>

### A. Minimum expected squared error

Each position in the table has a target to predict. Its weight determines how much that position contributes to the average error. A decision tree groups positions that must share a prediction rule.

The full tree starts with all eight positions at its root. Each split divides a consecutive block into equal left and right halves until each final block, called a leaf, contains one position. A **pruning** can stop earlier at any split. The whole block then becomes a leaf. If the pruning keeps a split, it applies the same choice to each child. Positions with zero weight remain in the tree.

| Position | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Weight | 1 | 1 | 2 | 0 | 2 | 0 | 1 | 1 |
| Target | 0 | 0 | 1 | 1 | 0 | 0 | 1 | 1 |

1. A pruning can have at most four leaves. All leaves use **one shared decoder**, a list of *k* scores with *k* between 1 and 4. Scores come from the grid `0, 1/5, 2/5, 3/5, 4/5, 1` in nondecreasing order. Repeated scores are allowed. The single-entry decoder `(1/2)` is also allowed.
2. Each leaf receives an index from 1 to *k*. Every position in that leaf shares the index. Any number of leaves can use the same index.
3. The device sends the assigned index with probability `4/(k+3)` and each other index with probability `1/(k+3)`. The recipient predicts the score at the transmitted index in the decoder.
4. The error at a position is the squared difference between the prediction and its target. Its expected value averages over all possible messages with their probabilities. **Prediction risk** is the sum of these expected errors multiplied by the respective weights, divided by the total weight. The minimum ranges over all permitted prunings, decoders and assignments.

**Evidence for the minimum.** The report needs the exact minimum, one pruning, decoder and assignment attaining it, and a reason no allowed choice can do better. A single feasible choice gives only an upper bound on the minimum. An optional check repeats the calculation with at most 1, 2 or 3 leaves.

<a id="b-industrial-channel"></a>

<a id="b-randomized-response-and-the-privacy-of-an-input"></a>

<a id="b-what-can-one-randomized-message-reveal"></a>

### B. Privacy of one randomized message

The historical simulation uses **randomized response**, a rule that allows a device to send an index different from the one assigned by the model. The calculation determines how much a change in the assigned index can affect the probability of each possible message.

There are two cases, *k* = 2 and *k* = 3. In each probability matrix, rows represent assigned indices and columns represent transmitted indices, also called symbols. The corresponding symbol has weight 369 in its row. Each other symbol has weight 50. Dividing each weight by the row total gives its probability.

**Evidence for the comparison.** The report includes both matrices and their row sums. In each column, each ordered pair of rows defines the ratio of the first probability to the second. The reviewer determines the largest ratio in each column and the largest across all columns in each matrix.

<a id="compare-only-after-saving-your-work"></a>

<a id="how-to-compare-a-completed-derivation"></a>

### Comparison with the reference calculation

Once both calculations are saved, the [V3 acceptance criteria](https://mohitkumarrostock.github.io/CertHead/validation.html#v3-check-the-mathematics-independently) and [reference calculation](check_math.py) allow comparison of the minimum with at most four leaves, the row sums and the maximum ratios. Different prunings, decoders and assignments may give the same minimum risk.

In the V1 environment, `python -m examples.finite_law` runs from the root of the v2.1.0 source tree. The relevant calls lead from [`replay`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/examples/finite_law.py#L36) to [`optimize`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/optimizer.py#L122).

<a id="v5--privacy-accounting-worksheet"></a>
<a id="v5-privacy-accounting-worksheet"></a>

<a id="v5--how-does-the-system-limit-privacy-loss"></a>

<a id="v5-how-does-the-system-limit-privacy-loss"></a>

## V5 · Privacy loss across operations

Two of the nine requirements concern differential privacy. One protects a record used to produce statistics. The other protects the input to a single prediction. In both cases, a permitted change may increase the probability of any observable event by at most a factor exp(ε). The additive allowance δ is zero.

The review uses the [V1 environment](https://mohitkumarrostock.github.io/CertHead/validation.html#v1-install-from-a-clean-environment) and [v2.1.0 source](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0) at commit `84dd7233e08665cf83180b860c857557f5608d69`.

- **Central differential privacy.** The budget is ε ≤ 1 for replacing one record at a fixed position. The protected datasets must have no records in common.
- **Local differential privacy.** The budget is ε ≤ 2 for one authorized randomized message. The comparison allows any two admissible inputs under the same prediction model.

Each bound needs its own derivation. For statistics, **sensitivity** measures how much the entire released list can change when one record is replaced. A valid upper bound must cover the sum of absolute changes across **all entries**. The report needs the rate of the added Laplace noise and its reciprocal, the scale, in the implementation’s integer units. It should explain the effect of rounding. For the message, the required quantities are the largest probability ratio and its natural logarithm.

Each release needs a row. The evaluation row repeats for each scheduled period.

| Stage | What changes and what is released? | Sensitivity or ratio | Rate and scale | ε and assumptions |
|---|---|---|---|---|
| Screening | [Specify the replacement and released statistics.] | [Bound the joint change.] | [Give both values.] | [Derive ε and state assumptions.] |
| Training if screening permits it | [Specify the replacement and released statistics.] | [Bound the joint change.] | [Give both values.] | [Derive ε and state assumptions.] |
| Evaluation in one planned period | [Identify the period, replacement and released statistics.] | [Bound the joint change.] | [Give both values.] | [Derive ε and state assumptions.] |
| One input message | [Define the input pair and observable message.] | [Give the largest probability ratio.] | Not applicable | [Derive ε and state assumptions.] |

Each answer should identify the relevant code and distinguish software checks from conditions that the site must establish.

| Question | Starting points in v2.1.0 |
|---|---|
| What must be fixed before accessing protected values? Could different identifiers represent the same protected record across periods or across the training and inference accounts? | [`Task.start`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/sdk20.py#L80), [initial reservation](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/renewal19.py#L217), [`Renewal.observe`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/renewal191.py#L88) |
| Can a single replacement change both the assigned leaf and the true class? Does the bound include all affected statistics, including the review sums in the evaluation? Which comparisons use the same released statistics? | [`accumulate` and `release`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/upgrade_math.py#L41), [`emit`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/operations_math.py#L29), [`laplace_noise`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/privacy.py#L119) |
| What information leaves the device? How does decoding the same message twice differ from drawing another message? What happens if processing fails after the device reserves the privacy budget or if two processes request the same remaining budget? | [`_Sender.message`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/operations18.py#L119), [`randomize`](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/privacy.py#L34), [ledger reservations](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/ledger.py#L195) |

The first command tests the **privacy ledger**, the database that tracks privacy charges, with synthetic data. The second tests repeated use of an input and expiry of permission with noise fixed at zero. Both run from the root of the v2.1.0 source tree.

```sh
python -m unittest discover -v -s tests -p "test_ledger.py"
python -m unittest discover -v -s tests -p "test_v20_sdk.py" -k test_regression_query_and_expiry
```

A complete report counts tests run, passed, failed and skipped. It explains when the largest individual privacy budget bounds total privacy loss, what changes if records are reused and why the software refuses a second draw. It also describes how a charge survives a failure after the software records it.

[V5](https://mohitkumarrostock.github.io/CertHead/validation.html#v5-review-privacy-accounting) requires both a mathematical justification and passing ledger tests. Test results alone cannot establish differential privacy.

<a id="report-your-findings"></a>

<a id="what-evidence-belongs-in-the-report"></a>

## Evidence for the evaluation report

The [evaluation template](REPORT_TEMPLATE.md) records Pass, Fail, Inconclusive or Blocked for each attempted check and explains discrepancies. Running the supplied calculation establishes reproduction. Independent calculation requires the evaluator’s own derivation or program.

Keep logs, personal identifiers and sensitive findings private. The [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy) covers suspected privacy violations, incorrect certificates and unauthorized predictions. Sharing a public summary and listing it on the dashboard are separate choices.
