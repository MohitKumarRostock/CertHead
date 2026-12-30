# Joint privacy and risk certification under uncertain dependence

CertHead v2.2.0 assesses a fixed intervention. A primary procedure and an alternative can supply the same underlying answer. A timely call can recover a missing answer when the alternative is available. It can also turn a correct answer into a failure if the alternative is unavailable. The benefit therefore depends on how often errors and absences coincide.

## Evidence and protected observation

The case describes a population with two groups. It gives the probability of an incorrect answer in each group, the common absence rate and bounds on how the three events overlap. Positions are independent conditional on group membership. The mean share of the second group may range from one quarter to three quarters. One pair of conditional distributions must meet the requirements throughout this range.

A randomized report indicates whether the primary answer is absent. It is truthful with probability 4/5. A rule selects a position to call or skips the call. Only a timely call following a positive report can substitute the alternative. A wrong or missing answer counts as a failure.

The agreement identifies the recipient and the observation. For any two assignments that differ in one primary absence indicator, the probability of every observable event under either assignment must be at most a specified factor times its probability under the other. The comparison covers all delay mechanisms permitted by the agreement. The example uses a factor of 17/8.

## Reproducible calculation

The [GitHub release](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) and [PyPI](https://pypi.org/project/certhead-ai/2.2.0/) provide the distributions. The [versioned build guide and checksums](https://github.com/MohitKumarRostock/CertHead/tree/main/release/2.2.0) identify the Python distribution and explain how to reconstruct the reviewed files.

The commands assume a new virtual environment with Python 3.10 or later, a trusted copy of the v2.2.0 wheel in the current directory and unused output filenames. The distribution is `certhead-ai`. The Python module is `certhead`.

```sh
python -m pip install --no-index --no-deps certhead_ai-2.2.0-py3-none-any.whl
python -m certhead --version
python -m certhead joint example tighter --out case.json
python -m certhead joint example terms --out terms.json
python -m certhead joint issue case.json terms.json --out record.json
python -m certhead joint verify case.json terms.json record.json --require-supported
```

The case and agreement are separate inputs to verification. The receipt reports `verified=true`, `status=supported` and `operating_permission=false`. Verification establishes that the result follows from the supplied inputs. It cannot establish their origin or accuracy.

## Illustration with synthetic evidence

In the five-position example, each procedure lacks an answer with probability 1/8. At most one call is made. The fraction of calls that may be late is at most 1/20 in aggregate. Each procedure's absence is separately independent of the underlying error in each group. The overlap of the two absences is uncertain.

```python
from certhead import joint

for data, agreement in [("tighter", "terms"), ("separate", "terms"), ("tighter", "supplier")]:
    case = joint.example(data)
    terms = joint.example(agreement)
    record = joint.issue(case, terms)
    receipt = joint.verify(case, terms, record)
    print(data, agreement, receipt["verified"], receipt["status"], receipt["factor"])
```

| Joint absence limit in each group | Recipient sees | Largest probability ratio | Verified decision |
| --- | --- | --- | --- |
| 1/51 | Instruction | 17/8 | Supported |
| 1/48 | Instruction | 17/8 | Unresolved |
| 1/51 | Instruction and supplier | No finite bound | Excluded |

With the tighter limit, every compatible distribution meets the performance requirements. The looser limit admits qualifying and failing distributions. With the supplier visible, delay can prevent a substitution on one assignment while permitting it on an adjacent assignment. This violates the privacy requirement even though the performance calculation is unchanged.

## Interpretation and limits

The assessment requires expected squared prediction loss at most 1/5. Overall intervention failure and failure conditional on receiving no call must each be strictly below 1/5. Savings must be strictly positive relative to each procedure used alone for every permitted price multiplier. Costs use one failure as the unit. Their values do not measure financial return.

All three records verify. With `--require-supported`, an unresolved or excluded result returns exit code 3. Invalid assessment input returns 2. Neither an error nor an inconsistent case supports a decision. The installed file `certhead/joint/METHOD.md` specifies the costs, rational input format, timing assumptions and proof checks.

The probability comparison covers one decision and one protected indicator. It cannot establish privacy for answer text, repeated decisions, logs or input files. The [nine prediction requirements](certificates.md) apply to a separate assessment. Their statistical coverage does not transfer to this example.

## Illustration with language-model judgments

A separate research comparison used 2,147 archived judgments about whether a passage supported a statement. With assumed availability, delay and costs, the decision depended on the allowed association between error and absence. When each absolute covariance was bounded by 1/4,000, the five-position instruction alone retained a minimum modeled saving of about 0.00846 failure units per 1,000 requests. Revealing the supplier violated the privacy requirement. This illustration used stored judgments and hypothetical service conditions. It provides no evidence of live service effectiveness or the privacy of generated text.

The [earlier research candidate](research-integrated.md) has its own inputs and calculations. The [v2.1.0 prediction examples](quickstart.md) remain reproducible in a separate environment. [Citation and reuse](citation.md) identifies the software versions and the underlying research.
