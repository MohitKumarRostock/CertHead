<a id="independent-evaluation-of-joint-privacy-and-risk-certification"></a>

# How to check whether any rule for seeking help can work

**Review protocol for research software `certhead-unified 0.1.0rc2`**

When should a service ask a second source for help? In this study, the service has room for at most one call per five cases. It must limit disclosure, keep errors below a threshold and cost less than relying on either source alone. A reviewer designs a new example, predicts whether a rule can meet all these conditions and checks that prediction against the software.

This exercise uses the [v2.1.0 predictor](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). The [RC3 evaluation](integrated-evaluation.md) and [v2.2.0 assessment](joint.md) use different assumptions.

[Research kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) · [Local registration form](https://mohitkumarrostock.github.io/CertHead/research/12.19/plan.html) · [CertHead repository](https://github.com/MohitKumarRostock/CertHead) · [Coordinator protocol](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.19/evaluation/COORDINATION.md)

<a id="before-examining-the-results"></a>

## Which files and data can a reviewer use?

The review uses only public, artificial counts. Reviewers note any answers they have already seen and agree with the coordinator on a private way to return results. The exercise excludes personal information, confidential records, passwords and service data.

| File | SHA-256 checksum |
|---|---|
| `CertHead-Phase-12.19-RC2.zip` | `e2ce81c558c554b2b5b131a80701a4af279a2cc73c72cdb7b345a9b8a05023fc` |
| `dist/certhead_unified-0.1.0rc2-py3-none-any.whl` | `c6bf5396f611565c5de82237e1cab99556222d7d84091a8266053b4f8b42dd57` |

A checksum is a short string calculated from a file. Matching a checksum from a trusted, separate source helps confirm that the intended file arrived intact. Copying a value from the kit itself cannot establish the kit’s origin. A mismatch needs investigation before the software runs.

The form requires the checksum of the **wheel**, the Python installation file in the second row, and the source of the trusted value. Without a separate reference, the exercise counts as a rehearsal.

<a id="registration-and-assessment"></a>

## How does a reviewer record a prediction in advance?

The calculation runs offline with Python 3.12 or 3.13 and its standard library. No service account, model files or installation are needed. The starting folder contains the extracted `run.py`. Each attempt uses new output filenames so earlier records remain intact.

1. The reviewer uses `evaluation/README.md` and `evaluation/METHOD.md` to construct a table of artificial cases. The table specifies which changes to the answers used for comparison are allowed.
2. Before running the program, the reviewer predicts the result. The explanation includes either the inequalities that rule out every option or a rule that meets all the requirements. A reviewer who calculates the best margin above the limits can report that value as an exact fraction.
3. The reviewer saves the plan as `plan.json` beside `run.py`. The offline form `evaluation/plan.html` creates this file. A completed copy of `evaluation/plan-template.json` also works.

The first command records the plan and prints its checksum.

```sh
python -ISB evaluation/evaluate.py freeze plan.json --out registration.json
```

Before running the test, the reviewer deposits the entire registration and the printed checksum with a separate person or in an independently dated record. The printed checksum covers a standard representation of the plan. Calculating a checksum over the entire registration file gives a different value.

The second command compares the prediction with the software decision.

```sh
python -ISB evaluation/evaluate.py run registration.json --out returned.json
```

An exit code of 0 means the two decisions agree. An exit code of 1 preserves a disagreement. For any other failure, the reviewer keeps the original registration and the first diagnostic message. Agreement can mean that both calculations reject the proposed rule.

<a id="scientific-assessment-and-return"></a>

## What should the report explain?

A separate copy of `evaluation/STATEMENT.md` records how the preliminary screening and full calculation compare. For the privacy check, the reviewer specifies what a recipient sees. They compare the probability of the same observation for two inputs differing only in the protected detail and derive the ratio.

The statement also lists what the guarantee leaves out, any checks the reviewer omitted and whether the assessment used saved scores or new model predictions.

The software sends no data. Before sharing the registration, the complete result if available and the statement, the reviewer checks them for sensitive material. These files stay local until the parties have agreed on a private channel. They do not belong in public issues, discussions or repositories.

A technical review can establish what happened for the tested cases and software version. It cannot establish a risk limit for future users or authorize a service to operate.
