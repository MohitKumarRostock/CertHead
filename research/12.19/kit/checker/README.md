# Verification of finite intervention rules

From the kit directory, use Python 3.12 or later with its standard library. The first command checks an individual report against a separately trusted table. The other commands check all applicable examples and test rejection of inconsistent evidence.

```sh
python -ISB checker/check_policy.py counts/tie.json examples/reports/tie.json
python -ISB checker/check_policy.py --all
python -ISB checker/test_policy.py
```

A valid receipt means that the finite calculation follows from the supplied counts. A negative scientific finding can pass verification. Invalid evidence returns a nonzero exit status without a receipt. Each UTF-8 JSON document may contain at most 1 MiB. The examples use ten distinct tables for eleven reports. Both joint examples use the same table.

The [mathematical notes](MARGINS.md) define the three margins and their first failures. For each of two rules, the checker reconstructs 32 distributions over six instructions and checks 960 directed probability comparisons. It also checks the call rates, capacity, symmetry, priority and four worst slacks. The embedded finite record must match the checked record in canonical JSON. A report digest identifies content without authenticating its source.

For language models, the count table is an assumption. No prompts, scores or answers are verified here. For joint observation, the receipt applies only to `result.intervention`. In particular, passing both finite checks does not establish privacy for the five messages and instruction together. Use `certhead-unified verify` with the original request for complete replay.

The standalone programs share verification code with the unified package. They require no optimizer or installed CertHead wheel. These checks provide internal evidence and confer no operating permission.
