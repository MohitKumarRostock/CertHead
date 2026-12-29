# A common assessment interface

The offline launcher `python -ISB run.py` and the installed `certhead-unified` command run the same code. The Python module is `certhead_unified`. Commands in this guide assume the extracted kit as the working directory. The examples do not use private records.

## Choosing an assessment

| Scientific question | Input | What can be verified |
|---|---|---|
| Does an artificial fit meet the message and squared error limits? | `head`, `head_low`, `head_high` or a public head table | Stable optimizer and separate enumeration, then exact assessment |
| Which decisions did the stable verifier reproduce? | `history`, `sdk` | Recorded assessments and their historical scope |
| Can any admissible rule satisfy four strict requirements? | `tie`, `adjustment`, `inspection`, `main`, `hidden`, `delayed`, `stress` or an aggregate or paired table | Original optima, revised optimum, first failures and full instruction laws |
| What if an observer sees both the randomized bits and the instruction? | `joint`, `joint_relaxed` or another rational limit in the fixed study | An exclusion, a feasible witness or an unresolved interval |
| Do the two model answers allow the required accuracy? | `orders`, `orders_swap` | The 30-case score register and its finite decision |
| Can the three packages operate on one linked language experiment? | `pipeline` | Two 15-case assessments with the same stable fit and independently recomputed transcript probabilities |

The first five rows use `example`, `assess` and `verify`. The linked experiment has a fixed design. Its report contains the underlying requests and results and uses `pipeline --verify`.

## Replay and disagreement

```sh
python -ISB run.py list
python -ISB run.py example joint --out ../joint-input.json
python -ISB run.py assess ../joint-input.json --out ../joint-report.json
python -ISB run.py verify ../joint-input.json ../joint-report.json
python -ISB run.py pipeline --out ../combined.json
python -ISB run.py pipeline --verify ../combined.json
```

All output paths must be new. Command status zero signals successful calculation or verification. The scientific decision is a separate field. Missing files, an altered result, a different input or incompatible model mode produce a nonzero exit. A summary cannot be used for verification. The registration of a local input with the software does not establish that it was fixed before inspection.

The verifier compares canonical JSON for the complete recomputation. Objects are sorted by key, encoded with ASCII escapes and compact separators. The report digest excludes its own field. The input digest covers the submitted representation after parsing, so a bare table and a wrapped request can give the same scientific result but different input identities. Duplicate fields, nonfinite numbers and files over 2 MiB are rejected by the file reader. Digests compare content against a reference. The reference itself must be trusted separately.

## A prediction request

```json
{
  "format": "certhead.unified.request/1",
  "kind": "head",
  "data": {
    "format": "certhead.head.table/1",
    "public_artificial": true,
    "fit": [[99,1],[91,9],[8,92],[2,98]],
    "assessment": [[48,2],[46,4],[5,45],[1,49]],
    "ratio": 4
  }
}
```

The four rows give counts of labels zero and one per cell. Each table has 1 to 1,000,000 cases. The response ratio is an integer from 1 to 64. The risk threshold is inclusive at 1/5 and the one-message privacy factor is at most four. The [stable study](../stable_study/README.md) states which quantities are exact and which belong to a randomized assessment. The inner object is also accepted directly.

## A response request

The native count format remains valid, for example [tie.json](../counts/tie.json). A bare public artificial row format can instead supply one record per case.

```json
{
  "format": "certhead.paired.public/1",
  "public_artificial": true,
  "name": "three_cases",
  "responses": 3,
  "allowance": 0,
  "rows": [[0,0,0,0],[1,2,1,2],[1,0,1,2]]
}
```

A row gives the binary signal, correct reference, primary answer and alternative answer. Answer indices range from zero to the catalogue size minus one. There are 2 to 32 available answers and 1 to 5,000 cases. The allowance is an integer from zero to the number of cases. Names match `[a-z][a-z0-9_-]{0,47}`. The rows are reduced to a 2 by 5 count table.

Column order is both correct, same wrong answer, correction, harm and different wrong answers. The last column must be zero for a binary catalogue. Allowing the reference of any case to change can reverse the benefit of a call. The [mathematical specification](METHOD.md) states the model. A supplied count table confers no privacy by itself.

## Decision rules

In the finite assessment the reported values are the lowest margin among original optima, the highest such margin and the revised optimum, in that order. A margin must be strictly positive. The output distinguishes `all_original_optima`, `some_original_optima`, `revision_required` and `family_excluded`. A negative decision can still include an optimal diagnostic rule. No operation is permitted by that rule.

For the fixed joint illustration the ratio limit is a reduced rational string in [1,16]. The program applies the strict analytical exclusion at or below 79/19. It tests a linear rule and the instruction optimum. The open interval (79/19, 21/5) returns `unresolved`. At or above 21/5 at least one of the two witnesses satisfies the limits. If both succeed the witness with the larger minimum slack is reported. No search over all feasible joint rules is claimed.

```python
from certhead_unified import assess, example, verify
from certhead_unified.pipeline import calculate

request = example("joint")
for limit in ("4", "79/19", "25/6", "21/5", "6"):
    request["data"]["ratio_limit"] = limit
    report = assess(request)
    receipt = verify(request, report)
    print(limit, receipt["status"], report["result"]["transcript"]["rule"])

linked = calculate()
print(linked["variants"]["orders"]["summary"])
```

The five limits give two exclusions, one unresolved decision and two successes. The calculation is invariant to rearranging JSON object keys. Operating permission, external replication and field validation remain false. The evidence does not extend to the assessment files themselves or to the full output of a language service.

## Exclusion and verification in the second candidate

```sh
python -ISB run.py check
python -ISB run.py audit language
python -ISB run.py screen counts/tie.json
python -ISB run.py assess counts/tie.json --out ../tie.report.json
python -ISB run.py verify counts/tie.json ../tie.report.json --out ../tie.receipt.json
python -ISB run.py verify counts/tie.json ../tie.report.json --receipt ../tie.receipt.json
```

The installed command uses `check` for the bundled evidence. The archive adds `check.py` for file checks and additional tests. The command `suite` returns computed summaries only. The audit expects the seven named JSON files described in the [language study](../language/README.md). It compares complete records, including type and version, with the stated design and score replay. It cannot establish the actual execution history.

The [preliminary test](../proof/README.md) accepts a bare `certhead.counts.review/1` table. The two possible results are `family_excluded` and `unresolved`. A positive finding requires full assessment. This use of `unresolved` concerns a preliminary calculation. The unresolved interval in the joint illustration is an open mathematical question for that rule family.

The linked command displays a summary by default. `pipeline --full` prints the complete report. `pipeline --out NEW` saves the complete report and prints a summary. Earlier individual and linked reports use the same scientific calculations. The new verifier checks their earlier version identity and corresponding digests without modifying the supplied files.
