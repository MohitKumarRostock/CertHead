# Joint privacy and risk certification under uncertain dependence

CertHead v2.2.0 assesses a fixed rule for seeking assistance. A primary procedure and an alternative can supply the same underlying answer. A timely call can recover a missing answer when the alternative is available. It can also turn a correct answer into a failure if the alternative is unavailable. The benefit therefore depends on how often errors and absences coincide.

The [evaluation kit](evaluate.md) provides three software comparisons, tests with altered evidence and a separate mathematical exercise. The [cost comparison](intervention/cost.html) examines the effect of additional charges.

## Evidence and protected observation

The case file describes a population with two groups. It gives the probability of an incorrect answer in each group, the common absence rate and bounds on how the three events overlap. Positions are independent conditional on group membership. The share of the second group may range from one quarter to three quarters. Each candidate distribution specifies one conditional law per group. It qualifies only if the same pair of laws meets the requirements throughout this range.

A randomized report indicates whether the primary answer is absent. It is truthful with probability 4/5. A rule selects a position to call or skips the call. Only a timely call following a positive report can substitute the alternative. A wrong or missing answer counts as a failure.

The agreement specifies who receives the instruction and what else that recipient can see. For any two assignments that differ in one primary absence indicator, the probability of every observable event under either assignment must be at most a specified factor times its probability under the other. The comparison covers all delay mechanisms permitted by the agreement. The example sets the maximum factor at 17/8. This is a pure privacy bound with parameter ln(17/8) for a single decision.

## Reproducible calculation

The [GitHub release](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) and [PyPI](https://pypi.org/project/certhead-ai/2.2.0/) provide the distributions. The [versioned build guide and checksums](https://github.com/MohitKumarRostock/CertHead/tree/v2.2.0/release/2.2.0) identify the Python distribution and explain how to reconstruct the reviewed files.

The following example uses Python 3.10 or later in a fresh virtual environment with unused output filenames. The distribution is `certhead-ai`. The import name is `certhead`. For an offline installation, the first command becomes `python -m pip install --no-index --no-deps certhead_ai-2.2.0-py3-none-any.whl` in the directory containing the verified wheel.

```sh
python -m pip install certhead-ai==2.2.0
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

**Supported.** With the limit at 1/51, the risk and cost requirements hold for all compatible distributions. The minimum saving relative to the primary procedure is approximately 0.03815 failure units per 1,000 requests.

**Unresolved.** At 1/48, some compatible distributions meet the requirements and others fail. The minimum saving relative to the primary procedure falls to approximately −0.11535 failure units per 1,000 requests.

**Excluded.** With the original limit of 1/51, revealing the identity of the supplier changes the privacy conclusion. A permitted delay pattern can suppress a substitution for one input and allow it for an adjacent input. An event with positive probability on one input then has probability zero on the other. No finite ratio suffices. The performance calculation is unchanged.

## Interpretation and limits

The expected squared error in predicting primary failure must be at most 1/5. Overall intervention failure and failure conditional on receiving no call must each be strictly below 1/5. Savings must be strictly positive relative to each procedure used alone for every permitted price multiplier. Costs use one failure as the unit. Their values do not measure financial return.

All three records verify. With `--require-supported`, an unresolved or excluded result returns exit code 3. Invalid assessment input returns 2. Neither an error nor an inconsistent case supports a decision. The [mathematical specification](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) specifies the costs, rational input format, timing assumptions and proof checks.

The probability comparison covers one decision and one protected indicator. It cannot establish privacy for answer text, repeated decisions, logs or input files. The [nine prediction requirements](certificates.md) apply to a separate assessment. Their statistical coverage does not transfer to this example.

## Illustration with language-model judgments

The [Stanford Natural Language Inference corpus](https://aclanthology.org/D15-1075/) contains pairs of passages and statements. A study used 2,147 archived model judgments about whether the passage supported the statement. Grouping by word overlap yielded 60 errors among 1,127 cases and 61 among 1,020. These proportions enter the calculation as fixed inputs. They do not estimate future risk with a specified confidence level.

Each procedure was assumed to lack an answer with probability 3/25. The probability of simultaneous absence was at most 1/50 in each group. Within each group, the absolute covariance between the error indicator and each absence indicator was at most 1/4,000. At most 5% of calls could be late in aggregate. The additional charges were 1/2,000 failure units per request and 1/200 per call.

| Rule | Observation | Minimum saving against the primary procedure per 1,000 requests | Decision |
| --- | --- | --- | --- |
| At most one call in five positions | Instruction | +0.00846 | Supported |
| One call in ten positions | Instruction | −0.35547 | Unresolved |
| At most one call in five positions | Instruction and supplier | +0.00846 | Excluded |
| One call in ten positions | Instruction and supplier | −0.35547 | Excluded |

The figures are rounded for presentation. The small positive margin is sensitive to [additional charges](application.md). The comparison uses stored judgments and hypothetical service conditions. It establishes neither a financial return nor privacy for generated text.

[Software and study versions](releases.md) · [Earlier intervention study](research-integrated.md) · [Citation and reuse](citation.md)
