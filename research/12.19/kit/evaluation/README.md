# External technical review of the integrated research candidate

This offline exercise assesses a new public artificial case, the registered studies and the scope of a privacy statement. A completed calculation does not establish an independent review. A reviewer supplies the scientific judgment and a separate statement. No data are sent by the program.

The commands use Python 3.12 or 3.13 and its standard library. They start in the unpacked kit directory containing `run.py`. Keep the directory structure intact. The evaluator loads the three local wheels in temporary storage. The exercise requires no installation, service access or model files.

## 1. Choose the case before running the software

Obtain the expected SHA-256 of `certhead_unified-0.1.0rc2-py3-none-any.whl` independently of the received kit. The wheel is inside `dist`. The form asks for this wheel digest. A locally computed digest alone cannot authenticate origin. If a separate reference is unavailable, record this limitation and classify the exercise as a rehearsal.

The kit includes worked examples. Record prior access. Before looking at their results or running the candidate, read the [mathematical specification](METHOD.md), choose a new table and reason through its decision. Enter the plan using the [offline form](plan.html), or copy and complete the [JSON template](plan-template.json). Use public artificial counts only. The written fields remain in the returned file. Omit names, personal data and confidential information.

Each row corresponds to one signal. The five columns count both correct, both wrong with the same answer, correction by the alternative, harm from switching, and two different wrong answers. The last count must be zero with two available answers. Choose 2 to 32 possible answers, 1 to 5,000 cases and an integer allowance between zero and the total number of cases. The allowance limits the number of reference answers that can change.

| Prediction code | Decision at this allowance |
|---|---|
| `all_original_optima` | Every rule optimal for the original references succeeds |
| `some_original_optima` | Some original optima succeed and others fail |
| `revision_required` | Only a rule outside the original optimum set succeeds |
| `family_excluded` | No rule meets all four strict requirements |

The JSON role is `outside_reviewer` or `project_rehearsal`. Record an independent calculation supporting the prediction. The optional reoptimized margin is an integer or reduced fraction written as a string, or `null` when omitted. A zero margin fails.

## 2. Retain the registration separately

Place the downloaded `plan.json` alongside `run.py`. Use unused output filenames throughout.

```sh
python -ISB evaluation/evaluate.py freeze plan.json --out registration.json
```

This validates the plan, checks the supplied wheel identity, verifies the exact [dependency lock](../requirements.lock) and compares all three wheels against its entries. It runs no candidate code. Retain the registration and the printed digests with a separate custodian or independently dated record before proceeding. A local file cannot prove chronology or independence.

## 3. Evaluate the registered case

```sh
python -ISB evaluation/evaluate.py run registration.json --out returned.json
```

The program compares the [necessary conditions](../proof/README.md) with a full assessment, verifies the complete report and receipt, and separately checks the two instruction laws. It tests rejection of a modified decision with a recomputed digest and of a false verification flag. A preliminary result of `unresolved` can accompany either success or exclusion in the full calculation.

The program also invokes `run.py check`, `run.py audit language` and `run.py pipeline --verify language/pipeline.json`. These check the sixteen built-in calculations, seven language records and linked study using stored scores. They perform no fresh inference. They do not authenticate the full kit or the origin of the evidence.

| Exit code | Meaning | Preserve |
|---|---|---|
| 0 | The full decision and any proposed margin agreed with the calculation | Complete return and registration |
| 1 | Calculation completed with a disagreement | Complete return and first account of the difference |
| 2 or other failure | Registration, setup, verification or calculation failed | First error, command, environment and original registration |

The printed summary omits evidence included in the saved return. An adverse decision can pass verification. A disagreement requires examination of both the prediction and the calculation.

## 4. Complete the review

Complete the [reviewer statement](STATEMENT.md) separately. Classify any optional installation or model study that was omitted as untested. After inspecting the files for sensitive information, transmit the registration, return and statement through the agreed channel. The program performs no submission.

The coordinator uses a trusted kit and the separately retained registration to recompute the machine evidence. The coordinator should receive only data files for this comparison.

```sh
python -ISB evaluation/evaluate.py compare registration.json returned.json
```

An exit code of 1 with `matched_recalculation` true means that the original disagreement was reproduced. The comparison cannot authenticate the evaluator, host metadata, time spent or reasoning. External review remains a separate human determination. No role selection, calculated result or review grants operating permission.
