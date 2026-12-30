---
title: Reproducing the five model choices in CertHead 2.1.0
description: A local test checks which model was selected, why predictions stopped for nine days and whether the software detects a change to the evidence.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.1.0 &nbsp; / &nbsp; Independent reproduction</div>

<a id="can-you-verify-a-model-decision"></a>

<a id="how-can-you-verify-model-selection-decisions"></a>

<a id="reproduction-of-model-selection-decisions"></a>

<a id="why-did-a-qualifying-model-stop-issuing-predictions"></a>

<a id="reproducing-model-choices-and-interruptions-in-prediction"></a>

# Reproduction of model selection and authorization decisions

A model that meets all nine requirements may issue predictions only while its authorization remains valid. In a simulated service, each selected model qualified at the time of evaluation. The service nevertheless withheld 36 predictions between two evaluations. The study reconstructs the five model choices and the interval without authorization.

<div class="ch-links" markdown="1">

[Download the evaluation kit](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip) [Download the checksum](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip.sha256)

</div>
</div>

**Illustration with historical measurements.** The simulation uses historical turbine measurements and assumes request times, delays in receiving measured power and costs of errors and reviews. A local program reconstructs the decisions. In a separate test, it changes the number of candidate reports from 60 to 61 in a copy of the evidence and checks whether the verifier rejects the altered copy.

This exercise tests the software against its published evidence. The [independent worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) covers the mathematical derivation and privacy accounting. A separate [v2.2.0 example](joint.md) examines a rule for obtaining missing evidence from a second source.

**Software requirements.** The script uses Python 3.10 or later with `venv` and `ensurepip`. It obtains a Python installation file, called a *wheel*, from PyPI or a [saved copy](#use-a-saved-wheel). The wheel contains the public evidence. The test requires no GitHub account, training records, sensor files or API keys.

<a id="run-one-attempt"></a>

<a id="how-to-run-the-test"></a>

<a id="preparing-and-running-the-test"></a>

## Preparation and execution of the study

1. **Archive integrity.** Before extraction, the evaluator compares the checksum calculated from the downloaded ZIP with the published value. The Linux command is `sha256sum -c CertHead-2.1.0-Evaluation-Kit.zip.sha256`. The macOS command is `shasum -a 256 -c CertHead-2.1.0-Evaluation-Kit.zip.sha256`. On Windows, the output of `Get-FileHash .\CertHead-2.1.0-Evaluation-Kit.zip` includes the checksum.
2. **Study plan.** The evaluator extracts the ZIP into an empty folder. The file `START_HERE.md` describes the procedure. Before testing, the evaluator records any connection to the project, the computing environment, planned attempts and assistance in a copy of `SHORT_REPORT.md`.
3. **Expected values.** Before running the scripts, the evaluator compares the wheel checksum in `wheel.txt` and the identifier in `EVIDENCE_ID.txt` with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). A discrepancy requires investigation before testing proceeds.
4. **Execution.** The command below runs in the folder containing `reproduce.py`. Windows also supports `py -3` in place of `python`.

```sh
python -I reproduce.py
```

The script downloads the specified wheel, installs it in a temporary environment, runs the checks and removes the environment. The results remain on the computer.

The local file `attempt-01.json` records the kit identifier, script and wheel checksums, computing environment, last step reached and observations. The script preserves existing files. Each planned repetition needs a different filename, such as `--out attempt-02.json`.

<a id="what-counts-as-a-result"></a>

<a id="which-results-would-confirm-the-software-behaved-as-expected"></a>

## Evidence required for a successful reproduction

The three tests establish which software ran, whether the model choices agree with the original evidence and whether the verifier detects a specified discrepancy.

| Check | Evidence for a pass |
|---|---|
| **V1 · Installation** | The wheel checksum matches the published value, the dependency checks succeed and the command line reports CertHead 2.1.0. |
| **V2 · Model selection** | The verifier accepts the original file with the published evidence identifier. All [specified results](validation.md#model-selection-verification) match. Verification spends no additional privacy budget and grants no permission to issue predictions. |
| **V4 · Altered copy** | The verifier accepts the original. Increasing the report count from 60 to 61 produces a nonzero exit code specifically because the evidence differs. |

**Duration of the interruption.** Each trained prediction model has an identifier called a *head number*. The report identifies the model in use before permission expired and the model chosen next. The interval between expiry and the next qualifying decision accounts for the withheld predictions.

A **Fail** means the result contradicts a stated condition. **Blocked** means a missing prerequisite prevented testing. **Inconclusive** means an unrelated error left the question open. **Not run** applies to a check outside the plan.

If the script stops, the report should record the last step reached. The [manual procedure](validation.md) explains the individual checks. Every attempt, including unsuccessful ones, belongs in the record.

<a id="look-beyond-the-cli"></a>

<a id="check-the-decisions-with-a-separate-program"></a>

<a id="does-a-second-calculation-give-the-same-decisions"></a>

## A second calculation from published bounds

The kit includes [a separate Python program](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/inspect_wind.py) that reads the wheel as an archive without importing CertHead. In each of five periods, it tests 12 models against all nine requirements. The inputs are the published upper and lower bounds and the comparisons between models on the same records. The program then compares the authorization periods with the times of requests and the arrival of measured outcomes.

The field `cross_check` records the result. A discrepancy warrants investigation even if V1, V2 and V4 pass.

The separate calculation takes the reported bounds as inputs. It does not validate their derivation, training or privacy proofs. It cannot authenticate the measurements or predict future performance. Both programs come from the project. An independent mathematical review requires a separate derivation.

<a id="use-a-saved-wheel"></a>

<a id="how-to-run-the-checks-offline"></a>

### Offline installation and testing

On a computer with internet access, the following command downloads the wheel specified in the extracted `wheel.txt`.

```sh
python -m pip download --only-binary=:all: --no-deps --require-hashes -r wheel.txt
```

The evaluation computer needs the verified ZIP and wheel. Once the wheel is beside `reproduce.py` in the extracted folder, the next command runs the complete test offline.

```sh
python -I reproduce.py --wheel certhead_ai-2.1.0-py3-none-any.whl
```

The command `python -I inspect_wind.py certhead_ai-2.1.0-py3-none-any.whl` runs only the separate calculation without installing the wheel.

<a id="share-one-short-report"></a>

<a id="what-can-an-evaluator-share"></a>

<a id="sharing-an-evaluation-summary"></a>

## Evaluation reports and confidentiality

An evaluator may [submit a report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or [open a public GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml). One submission identifies **V2** as the primary experiment and gives separate outcomes for V1, V2 and V4. The report includes the kit identifier, installation method, assistance, repeated attempts, observations and discrepancies.

JSON files, raw logs, credentials, personal information and private data must remain local. Suspected privacy violations, incorrect certificates or unauthorized predictions require the [private reporting route](https://github.com/MohitKumarRostock/CertHead/security/policy).

GitHub displays the issue and username immediately. The alternative form requests separate consent to publish a summary with identifying details removed. A second person reviews the origin of the evidence, the conclusions it supports and the evaluator’s independence. The [public register](dashboard.md#phase-4-independent-reproduction) separates outside evaluations from project tests.

[Model selection and authorization](wind.md) · [Other evaluations](evaluation.md) · [Citation of the research and software](citation.md)
