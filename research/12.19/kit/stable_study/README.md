# Prediction heads with stable software v2.1.0

The unified interface calls the installed `certhead-ai` library. This study distinguishes an exact fit on public artificial counts, a frozen artificial run of the task interface with the original noise mechanism, and a historical verification from the stable distribution. No assessment here gives authority to serve an input.

## Exact finite assessment

The [response study](response.py) supplies a worked example for the public binary head interface. The model takes one of four cells of a balanced binary tree as input. Labels are either zero or one. Each row below gives the counts of zeros and ones. The two tables were constructed separately.

| Cell | Fitting counts | Assessment counts |
|---|---:|---:|
| 0 | 99, 1 | 48, 2 |
| 1 | 91, 9 | 46, 4 |
| 2 | 8, 92 | 5, 45 |
| 3 | 2, 98 | 1, 49 |

A complete input follows. The two tables must each have a total count from 1 to 1,000,000. Each entry must be a nonnegative integer. The ratio must be an integer from 1 to 64. Only original artificial tables that may be disclosed publicly belong in this exercise. A declaration of this fact cannot establish provenance. The calculation does not protect confidential training data.

```json
{
  "format": "certhead.head.table/1",
  "public_artificial": true,
  "fit": [[99,1],[91,9],[8,92],[2,98]],
  "assessment": [[48,2],[46,4],[5,45],[1,49]],
  "ratio": 4
}
```

For a specified ratio $r$, the stable optimizer minimizes total expected squared prediction error on the fitting table. A decoder is a nondecreasing sequence of $k$ scores from the grid $0,1/4,1/2,3/4,1$ with $1\le k\le3$. Repetitions are allowed. Each leaf of a pruning is assigned an index. When the index is $i$, the probability of sending $z$ is

$$
\Pr(Z=z\mid i)=\frac{1+(r-1)\mathbf 1\{z=i\}}{r+k-1}.
$$

The assessment recomputes error on the second table by averaging the squared deviation of each possible decoded score from its label, using these probabilities. This is an exact average over the table and the hidden draw. It gives no confidence interval for future records. The model is fitted before this calculation. The comparison of different imposed ratios is a sensitivity study on the same tables.

For a fixed fit the largest likelihood ratio over ordered cell pairs and one observed index is at most $r$, including cells absent from the tables. If the assigned index is constant the actual ratio is one. The requirement is an actual ratio at most four, equivalent to a local privacy parameter at most $\log 4$ for one message under this mechanism. This calculation issues no message. The bound cannot transfer automatically to a second mechanism, repeated use, a fitted model release or a language transcript.

The stable fit is checked by exhaustive enumeration. There are five possible prunings, with one, two, three, three and four leaves respectively. A decoder of length $k$ therefore admits $k+k^2+2k^3+k^4$ assignments over the five prunings. There are 5, 15 and 35 decoders for lengths 1, 2 and 3, yielding 5,740 descriptions in total. The check compares the optimal loss and the stated preference for fewer leaves, shorter sequences and lexicographically earlier grid entries. Different tied assignments may still be optimal. The actual assignment returned by the stable optimizer is evaluated directly. The proof covers optimality on the fitting table alone.

### Effect of the response ratio

| Ratio | Mean fitting loss | Mean assessment loss | Assessment loss at most 1/5 | Privacy ratio at most 4 |
|---:|---:|---:|---|---|
| 1 | 1/4 | 1/4 | No | Yes |
| 2 | 19/80 | 287/1200 | No | Yes |
| 3 | 1/5 | 81/400 | No | Yes |
| 4 | 71/400 | 361/2000 | Yes | Yes |
| 5 | 13/80 | 199/1200 | Yes | No |

The [full comparison](observed/response.json) covers all 64 settings. Only ratio four meets both limits. At ratios 2 through 10 the decoder is $(1/4,3/4)$, with the first two cells assigned index zero and the other two assigned index one. In the assessment table 188 of 200 labels agree with the assigned index. Squared loss is $1/16$ if the message agrees with the label and $9/16$ otherwise. The average is therefore

$$
\frac1{16}+\frac{47+3r}{100(r+1)}.
$$

At these settings the risk limit holds exactly when $43r\ge133$. The one-message ratio equals $r$ because both indices are assigned. Ratio one yields a constant score, and every ratio above ten failed the privacy test in this study. Equality with either threshold counts as success for this particular contract. The strict slack requirement in the separate intervention assessment is unchanged.

## Artificial task with the original nine checks

The [plan](plan.md) records the artificial data generator and expected decisions. The [program](sdk_trial.py) adapts the stable [first-task example](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/examples/first_task.py) by adding a second period and a more restrictive review limit. The [design file identities](protocol.sha256) were recorded before the run. A digest alone cannot establish the time at which a file was prepared.

The original `Task` interface read 1,000 artificial reference records, screened 12,000, fitted on 12,000 and assessed two periods of 12,000 each. All roles had separate artificial identifiers. The original randomized releases used a temporary synthetic ledger. No noise seed was set. The program issued no prediction. No real protected record, ledger, identifier roster or credential appears in the [frozen history](observed/history.json).

| Period | Limit | Interval for expected review fraction | Checks passed by selected head | Historical action |
|---|---:|---:|---:|---|
| Ordinary | 9/20 | [0.269787, 0.273116] | 9/9 | CERTIFY |
| Restricted | 1/20 | [0.269550, 0.273325] | 8/9 | SUSPEND |

The intervals in the table are rounded outward to six decimal places. [Exact endpoints](observed/summary.json) apply to the expected review fraction in each fixed cohort under the stable release mechanism. Its registered simultaneous coverage level is 24/25. These are separate assessments with new release noise. Each interval lies strictly between the two proposed limits. Even holding either interval fixed, the capacity criterion would pass at 9/20 and fail at 1/20. The second historical decision failed the capacity criterion only. Neither period measures actual staffing costs. The use of a public synthetic generator, repeated feature patterns and an idealized signal limits any operational interpretation.

## Stable historical replay

The public wind example belongs to the original stable wheel. The verifier recomputes the five historical decisions from evidence derived from ENGIE La Haute Borne via OpenOA and simulated timing and costs. The original wheel contains the third-party notice and evidence scope. All five selected reports passed nine checks. Among 1,931 simulated requests the service issued 1,525 predictions, left 370 pending and withheld 36 after expiry. The stable and artificial history replays use no additional privacy budget. An earlier recorded decision confers no live authorization.

## Reproduction

The following commands start in this directory after installation of the unified research distribution and its pinned dependencies. The first runs eight checks. The second recomputes all 64 response settings. The third verifies the recorded task directly with the original stable library. The historical tip identifies this particular run.

```sh
python -IB test_stable.py
python -IB response.py
python -IB sdk_trial.py replay observed/history.json aedb0b7c0546987d2086332ba49f40c1a87089b4a241fa54ec4c504e268368ed
```

The following optional command creates a fresh run in a new directory outside the archive. It only generates artificial inputs. The fresh output uses real randomness and can differ from the historical record. Its own tip and original summary should be retained separately. Temporary accounting is suitable only for this synthetic demonstration.

```sh
python -IB sdk_trial.py run ../../new-artificial-run
```

The deterministic checks were exercised on CPython 3.12.16 and 3.13.5 on one Linux x86-64 host. The artificial training run used CPython 3.12.16. The experiments concern reproducibility and conditional mathematics. Independent external assessment and field validation remain open.
