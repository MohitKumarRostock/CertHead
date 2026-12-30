<a id="independent-evaluation-of-joint-privacy-and-risk-certification"></a>

<a id="how-to-check-whether-any-rule-for-seeking-help-can-work"></a>

<a id="can-any-rule-for-requesting-help-meet-all-the-requirements"></a>

# Feasibility of selecting a second source when errors coincide

**Review protocol for research software `certhead-unified 0.1.0rc2`**

A service can choose between two proposed answers. If both are wrong, no choice between them can prevent an error. The RC2 study examines whether any rule for consulting the second source can meet the privacy, error and cost requirements when the sources make some of the same mistakes.

For each batch of five cases, the service can consult the second source for at most one case. The instruction identifies that case or indicates that no consultation will occur. A qualifying rule must limit what the instruction reveals and respect the available capacity. Its error rate must remain below 20% overall and separately among cases without a consultation. Its expected cost must be lower than that of each source used alone.

An independent reviewer constructs a test case, derives the expected conclusion and compares that conclusion with the software result.

The exercise uses the [v2.1.0 predictor](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). The [RC3 evaluation](integrated-evaluation.md) and [v2.2.0 assessment](joint.md) instead examine a specific rule for obtaining missing evidence under their respective assumptions.

[Research kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) · [Local registration form](https://mohitkumarrostock.github.io/CertHead/research/12.19/plan.html) · [CertHead repository](https://github.com/MohitKumarRostock/CertHead) · [Coordinator protocol](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.19/evaluation/COORDINATION.md)

<a id="before-examining-the-results"></a>

<a id="which-files-and-data-can-a-reviewer-use"></a>

## Evidence and software for an independent check

The review uses public counts for artificial cases. Before testing, the reviewer records any prior exposure to expected results and agrees with the coordinator on a private channel for returning findings. Personal information, confidential records, passwords and service data remain outside the study.

| File | SHA-256 checksum |
|---|---|
| `CertHead-Phase-12.19-RC2.zip` | `e2ce81c558c554b2b5b131a80701a4af279a2cc73c72cdb7b345a9b8a05023fc` |
| `dist/certhead_unified-0.1.0rc2-py3-none-any.whl` | `c6bf5396f611565c5de82237e1cab99556222d7d84091a8266053b4f8b42dd57` |

A checksum is a value calculated from the contents of a file. Comparing a downloaded file with a checksum obtained from a separate trusted source provides evidence that the file arrived intact. A value supplied only within the kit cannot establish the origin of the kit. The reviewer investigates any discrepancy before running the software.

The registration form requires the checksum of the **wheel**, the Python installation file in the second row, and the source of the trusted value. Without a separate reference, the exercise counts as a rehearsal.

<a id="registration-and-assessment"></a>

<a id="how-does-a-reviewer-record-a-prediction-in-advance"></a>

## Recording the expected decision before testing

The calculation runs offline with Python 3.12 or 3.13 and the standard library. It requires no service account, model files or package installation. The commands run in the folder containing the extracted `run.py`. Each attempt uses distinct output filenames to preserve the earlier records.

1. The reviewer follows `evaluation/README.md` and `evaluation/METHOD.md` to construct a table of artificial cases. The table specifies which corrections to the reference answers are permissible.
2. A feasibility argument supplies one rule meeting every requirement. An impossibility argument derives inequalities that exclude every permitted rule. Before running the program, the reviewer records the relevant argument and may also calculate the largest margin by which a rule satisfies the limits, expressed as an exact fraction.
3. The reviewer saves the plan as `plan.json` beside `run.py`. Either the offline form `evaluation/plan.html` or a completed copy of `evaluation/plan-template.json` provides the required format.

The first command records the plan and prints its checksum.

```sh
python -ISB evaluation/evaluate.py freeze plan.json --out registration.json
```

Before running the test, the reviewer deposits the entire registration and the printed checksum with a separate person or in an independently dated record. The printed checksum covers a standard representation of the plan. Calculating a checksum over the entire registration file gives a different value.

The second command compares the prediction with the software decision.

```sh
python -ISB evaluation/evaluate.py run registration.json --out returned.json
```

Exit code 0 indicates agreement between the reviewer and the software. For instance, both may conclude that no permitted rule meets the requirements. Exit code 1 records a disagreement. For any other failure, the reviewer retains the original registration and the first diagnostic message.

<a id="scientific-assessment-and-return"></a>

<a id="what-should-the-report-explain"></a>

## Comparing the mathematical argument with the software

A preliminary test checks conditions that every qualifying rule must satisfy. Failure of a necessary condition excludes a rule. Satisfying the condition alone leaves feasibility open. In a separate copy of `evaluation/STATEMENT.md`, the reviewer compares this test with the full calculation.

The privacy analysis identifies the information visible to the recipient. The reviewer compares the probabilities of the same observation under two inputs that differ only in one protected fact. The report gives the probability ratio and its derivation.

The statement specifies the limits of the guarantee, any omitted checks and whether the assessment used saved scores or new model predictions.

The software transmits no data. The reviewer checks the registration, the complete result if available and the statement for sensitive information before sharing them through the agreed private channel. These files must remain outside public issues, discussions and repositories.

The conclusions apply to the specified software version and test cases. Establishing a risk limit for future requests requires additional evidence. The review grants no permission to operate a service.
