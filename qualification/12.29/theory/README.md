# Direct enumeration under a fixed observation

This internal exercise compares an exact calculation against the preserved development software. The mathematical source is the Phase 12.28 manuscript, Sections 1 to 4. The calculation uses the observation, risk and cost definitions there. The preparer had access to earlier project context. The new inputs and forecasts were recorded before invoking the candidate on those inputs. The checksums identify those files and do not establish authorship or chronology. Neither the original eight reviewer exercises nor their answers form part of this comparison. These new worked examples are unsuitable for an unexposed prediction trial.

## Reproduction

From this directory the following commands use only the Python standard library and a trusted copy of the unchanged development archive. The first command reads only the adjacent inputs. The second verifies the forecast files, repeats the calculation, then executes the candidate in temporary storage. The path argument denotes the original ZIP file.

```sh
python -ISB forecast.py
python -ISB compare.py PATH_TO_12.28_ZIP
```

The unworked requests are in `cases.json`. The first command prints the contents of `forecasts.json`. The other command prints the contents of `results.json`. The latter checks the two classifications, retained ranges and the seven quantities at each of the two count corners for every case. It does not claim exactness of all interval endpoints produced by the base procedure under incomplete information.

## Method

The focal position is position one by exchangeability. For each of its possible access bits, the calculation sums over all 16 configurations of the other four absence bits and all 32 joint report vectors. It then sums over absence at the second site and complete-evidence error. Each combination contributes to primary failure, squared prediction loss, call rate, uncalled failure mass, potential corrections and potential harms. No binomial average over the number of eligible companions enters this calculation.

For these inputs the absolute mass of corrections exceeds the permissible delayed mass even at the upper common-absence limit in both endpoint mixtures, for every integer completion. The script checks this condition and stops outside its domain. Reducing simultaneous absence by a given amount increases correction and harm in the ratio four to one whenever correct cases have positive mass. These two changes leave call rate, prediction and uncalled failure invariant. Consequently it suffices to evaluate both upper common-absence limits simultaneously. The other endpoint mixtures follow by affinity in group share. Evaluating both price endpoints gives the two least savings directly by subtracting the total intervention cost from the two standalone costs.

Every feasible integer error total is tested by summing the hypergeometric tail with integer arithmetic. Every retained pair is evaluated. A base decision is predicted from the separate signs of the worst requirements across these completions. The joint result counts those completions for which the five requirements hold together. Agreement with the base procedure on these eight inputs does not prove equivalence to its interval relaxation for arbitrary inputs.

## Findings

| Case | Original decision | Qualifying completions | Interpretation |
|---|---|---:|---|
| C01 | Supported | 2 of 2 | The two tail tests fall at and just above the strict cutoff. |
| C02 | Violated | 0 of 1 | Overall failure equals the threshold. |
| C03 | Unresolved | 1 of 4 | The same input permits qualification and violation. |
| C04 | Unresolved | 0 of 806 | No single completion meets all requirements. |
| C05 | Supported | 1 of 1 | Delay is just below the strict limit. |
| C06 | Violated | 0 of 4 | Incomplete evidence suffices to exclude support. |
| C07 | Supported | 4 of 4 | Both count ranges are nontrivial. |
| C08 | Violated | 0 of 1 | Delay is just above the strict limit. |

In C01 the first group has size 40 and 39 reviewed correct cases. With one error in the group the probability of observing none is exactly 1/40. That total is excluded. The corresponding probability for 38 reviewed cases in a group of 39 is 1/39, so that total is retained.

In C05, C02 and C08 both groups have a complete-evidence error rate of 0.08. At zero delay the overall risk margin is 750851710345417/125000000000000000 and the call rate is 955344862753543/10000000000000000. Their ratio gives the delay threshold 1501703420690834/23883621568838575. The three delays differ from that value by minus one trillionth, zero and plus one trillionth respectively. The margins on the two sides have absolute value approximately 9.55345 times ten to the power minus fourteen. At equality the minimum primary saving is approximately 0.00288931 failure units per request. A decision made after rounding the risk margin would lose the distinction.

In C04 the lower and upper prediction scores are one half and three quarters. All 806 completions fail the joint test even though every requirement is individually attainable. This example is a numerical check of the earlier impossibility result.

## Privacy comparisons

The instruction-only calculation enumerates every report vector, every one-bit change and every instruction. All 960 inequalities under the ordinary schedule and 112,640 under fixed blocks hold. Under fixed blocks 10,240 inequalities have zero probability on both sides. Positive-mass outcomes attain ratio four under each schedule.

The message comparison checks 5,120 ordered probability inequalities on a batch of five. In a block of two batches, the other batch contributes an unchanged factor. For a fixed report vector the instruction law is common under either input. Multiplication by that law preserves the bound for the joint observation. This comparison does not protect counts, answers or repeated releases.

All numerical findings concern fixed artificial inputs. The 823 completions are neither independent replicates nor estimates of the probability that a service qualifies. No operating site, external reviewer or service measurement contributed evidence.
