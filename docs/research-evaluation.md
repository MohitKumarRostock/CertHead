# Independent evaluation of joint privacy and risk certification

**Review protocol for research software `certhead-unified 0.1.0rc2`**

This protocol tests whether an evaluator can predict the decision for a new artificial case, reproduce the calculation and identify exactly what the privacy statement protects. The experiment uses the [v2.1.0 predictor](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). The [RC3 evaluation](integrated-evaluation.md) and [v2.2.0 assessment](joint.md) have separate specifications.

[Research kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) · [Local registration form](https://mohitkumarrostock.github.io/CertHead/research/12.19/plan.html) · [CertHead repository](https://github.com/MohitKumarRostock/CertHead) · [Coordinator protocol](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.19/evaluation/COORDINATION.md)

## Before examining the results

The review uses public artificial counts only. The evaluator records any prior access to the worked solutions and arranges a private return channel with the coordinator. The exercise excludes personal information, confidential records, credentials and service data.

| File | SHA-256 |
|---|---|
| `CertHead-Phase-12.19-RC2.zip` | `e2ce81c558c554b2b5b131a80701a4af279a2cc73c72cdb7b345a9b8a05023fc` |
| `dist/certhead_unified-0.1.0rc2-py3-none-any.whl` | `c6bf5396f611565c5de82237e1cab99556222d7d84091a8266053b4f8b42dd57` |

The evaluator compares the download with a trusted reference obtained separately before running any software. The form requires the **wheel digest** and the source of that reference. A digest copied from the downloaded kit cannot establish its origin. A mismatch requires investigation before execution. Without an independent reference, the exercise counts as a rehearsal.

## Registration and assessment

The offline procedure uses Python 3.12 or 3.13 and the standard library. It requires no service account, model weights or installation. The commands assume a working directory containing the extracted `run.py` and new output filenames for each attempt.

1. The evaluator uses `evaluation/README.md` and `evaluation/METHOD.md` to specify a new artificial table and the permitted changes to the reference answers.
2. Before running the software, the evaluator derives the expected decision and records the supporting inequalities or a feasible solution. The optional optimized margin takes an exact rational value.
3. The completed offline form `evaluation/plan.html` or a copy of `evaluation/plan-template.json` provides the file `plan.json` beside `run.py`.

The following command records the plan and prints its digest.

```sh
python -ISB evaluation/evaluate.py freeze plan.json --out registration.json
```

Before execution, the evaluator deposits the complete registration and printed digest with a separate custodian or in an independently dated record. This digest covers the canonical representation of the plan. The complete registration file has a different digest.

```sh
python -ISB evaluation/evaluate.py run registration.json --out returned.json
```

Exit code 0 records agreement with the prediction. Exit code 1 preserves a disagreement. For any other failure, the evaluator retains the first diagnostic and the original registration. A reproducible result can establish that a rule fails.

## Scientific assessment and return

The evaluator completes a separate copy of `evaluation/STATEMENT.md`. The statement explains the decision, compares the preliminary and full calculations and derives a probability ratio for a specified observation and a pair of neighboring inputs. It identifies information outside the privacy claim, states whether the evaluator used stored scores or ran the models again and lists any omitted tests.

The original registration, complete return if available and statement require a check for sensitive content before private submission. Public issues, discussions and repositories are unsuitable for these records. The software sends no data. Without an agreed channel, the records remain local.

An independent technical review covers the identified software and declared cases. It confers no service authorization and supplies no population risk bound.
