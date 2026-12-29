# Independent evaluation of joint privacy and risk certification

**Archived RC2 record.** The [integrated research candidate and current review materials](https://mohitkumarrostock.github.io/CertHead/research/12.26/) are available separately.

**CertHead · Phase 12.20**  
Research software under review — `certhead-unified 0.1.0rc2` from Phase 12.19. Stable software remains `certhead-ai 2.1.0`.

Can an evaluator predict the decision on a new artificial case, reproduce the calculation and identify exactly what the privacy statement protects? This protocol separates a prediction recorded before execution from subsequent software checks and scientific judgment.

[Download the research kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) · [Local registration form](https://mohitkumarrostock.github.io/CertHead/research/12.19/plan.html) · [CertHead repository](https://github.com/MohitKumarRostock/CertHead) · [Coordinator protocol](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.19/evaluation/COORDINATION.md)

## Before examining the results

The kit contains worked solutions. Reviewers should record any prior exposure. Only public artificial counts belong in this exercise. Please omit personal information, private records, credentials and operational data. Arrange a private return channel with the project coordinator before submitting any material.

| File | SHA-256 |
|---|---|
| `CertHead-Phase-12.19-RC2.zip` | `e2ce81c558c554b2b5b131a80701a4af279a2cc73c72cdb7b345a9b8a05023fc` |
| `dist/certhead_unified-0.1.0rc2-py3-none-any.whl` | `c6bf5396f611565c5de82237e1cab99556222d7d84091a8266053b4f8b42dd57` |

Compare the download with a separately trusted reference before execution. The registration form takes the **wheel digest**. Record how it was obtained independently of the received kit. A digest copied from the downloaded files cannot establish their origin. Without a separate reference, classify the exercise as a project rehearsal. A mismatch requires investigation before proceeding.

## Registration and assessment

The offline procedure uses Python 3.12 or 3.13 and the standard library. No service account, model weights or package installation are needed. All paths below start in the extracted directory containing `run.py`.

1. Read `evaluation/README.md` and `evaluation/METHOD.md`. Choose a new artificial table and a reference change allowance. Derive the expected decision independently and record the supporting inequalities or witness. The optional optimized margin is an exact rational number.
2. Use `evaluation/plan.html` offline or complete a copy of `evaluation/plan-template.json`. Save the result as `plan.json` beside `run.py`. Use a new output path for every attempt.

```sh
python -ISB evaluation/evaluate.py freeze plan.json --out registration.json
```

Retain the complete registration and the printed plan digest with a separate custodian or independently dated record **before** running the candidate. The digest covers the canonical plan inside the registration. The registration file has a different byte digest.

```sh
python -ISB evaluation/evaluate.py run registration.json --out returned.json
```

The first run matters. Status 0 records agreement with the prediction. Status 1 preserves a disagreement. For any other failure, retain the first diagnostic and the original registration. A failed scientific requirement may be reproduced correctly.

## Scientific assessment and return

Complete a separate copy of `evaluation/STATEMENT.md`. Explain the decision, compare the preliminary and full calculations, and derive a probability comparison for a specified observation and neighboring pair. Identify excluded information. Distinguish stored-score replay from fresh model execution and mark omitted tests as untested.

Share the original registration, complete return if available and statement through the agreed private channel after checking for sensitive content. **Keep returns out of public issues, discussions and repositories.** The software sends no data. If no channel has been arranged, retain the records locally.

An independent technical review concerns the verified version and declared cases. It confers no service authorization and supplies no population risk bound.
