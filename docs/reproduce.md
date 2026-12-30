---
title: How to check the five model choices in CertHead 2.1.0
description: A local test checks which model was selected, why predictions stopped for nine days and whether the software detects a change to the evidence.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.1.0 &nbsp; / &nbsp; Independent reproduction</div>

<a id="can-you-verify-a-model-decision"></a>

<a id="how-can-you-verify-model-selection-decisions"></a>

<a id="reproduction-of-model-selection-decisions"></a>

# Why did a qualifying model stop issuing predictions?

The model met all nine requirements in each of five periods. Yet the simulated service withheld 36 predictions between two evaluations. This exercise checks which model the service chose, when its permission expired and when the next decision took effect. It also tests whether the software detects a change in the evidence.

<div class="ch-links" markdown="1">

[Download the evaluation kit](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip) [Download the checksum](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip.sha256)

</div>
</div>

**What the exercise covers.** The study combines historical wind turbine measurements with simulated request times, delays in receiving actual power values and assumed costs. A local program reconstructs the five decisions. It then changes the count of evaluation reports from 60 to 61 in a copy of the evidence and checks the response.

This exercise tests the published software and its evidence. The [independent worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) covers the underlying mathematics and privacy accounting. A separate [v2.2.0 example](joint.md) examines a decision to seek help from another source.

**What the computer needs.** The script uses Python 3.10 or later with `venv` and `ensurepip`. It obtains the Python package, called a *wheel*, from PyPI or a [saved copy](#use-a-saved-wheel). The wheel contains the public evidence. The test requires no GitHub account, training records, sensor files or API keys.

<a id="run-one-attempt"></a>

## How to run the test

1. **Check the download.** The checksum identifies the ZIP file before extraction. On Linux the command is `sha256sum -c CertHead-2.1.0-Evaluation-Kit.zip.sha256`. On macOS it is `shasum -a 256 -c CertHead-2.1.0-Evaluation-Kit.zip.sha256`. On Windows the result of `Get-FileHash .\CertHead-2.1.0-Evaluation-Kit.zip` must match the checksum.
2. **Record the plan.** The ZIP should be extracted into an empty folder. `START_HERE.md` describes the procedure. A copy of `SHORT_REPORT.md` records the evaluator’s connection to the project, computing environment, planned attempts and assistance before the test.
3. **Check the scripts and expected values.** The wheel checksum in `wheel.txt` and the identifier in `EVIDENCE_ID.txt` must agree with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). A mismatch is grounds to stop.
4. **Start the program.** The following command runs in the folder containing `reproduce.py`. On Windows, `py -3` can replace `python` if needed.

```sh
python -I reproduce.py
```

The script downloads the specified wheel, installs it in a temporary environment, runs the checks and removes the environment. The results remain on the computer.

The local file `attempt-01.json` records the kit identifier, script and wheel checksums, computing environment, last step reached and observations. The script preserves existing files. Each planned repetition needs a different filename, such as `--out attempt-02.json`.

<a id="what-counts-as-a-result"></a>

## Which results would confirm the software behaved as expected?

The protocol numbers each experiment. The kit covers three of them.

| Check | Evidence for a pass |
|---|---|
| **V1 · Installation** | The wheel checksum matches the published value, the dependency checks succeed and the command line reports CertHead 2.1.0. |
| **V2 · Model selection** | The verifier accepts the original file with the published evidence identifier. All [specified results](validation.md#model-selection-verification) match. Verification spends no additional privacy budget and grants no permission to issue predictions. |
| **V4 · Altered copy** | The verifier accepts the original. Increasing the report count from 60 to 61 produces a nonzero exit code specifically because the evidence differs. |

**Explaining the gap.** The study identifies each fitted prediction model by a number called the *head* number. The report should identify the head in use before expiry and the one chosen at the next decision. Comparing both times explains the gap in permission.

A **Fail** means the result contradicts a stated condition. **Blocked** means a missing prerequisite prevented testing. **Inconclusive** means an unrelated error left the question open. **Not run** applies to a check outside the plan.

If the script stops, the report should record the last step reached. The [manual procedure](validation.md) explains the individual checks. Every attempt, including unsuccessful ones, belongs in the record.

<a id="look-beyond-the-cli"></a>

<a id="check-the-decisions-with-a-separate-program"></a>

## Does a second calculation give the same decisions?

The kit also runs [a separate Python program](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/inspect_wind.py) that reads the wheel as an archive without importing CertHead. It checks each of 12 candidates against all nine requirements for each of five periods. The program uses the published upper and lower limits and the comparisons between models on the same records. It then compares periods of authorization with the times of requests and arrival of the true outcomes.

The field `cross_check` records the result. A discrepancy warrants investigation even if V1, V2 and V4 pass.

The program accepts the published limits as inputs. It cannot establish whether training, the calculation of those limits or the privacy proofs were correct. It also cannot confirm the source measurements or predict future performance. Both programs come from the project. An independent mathematical review requires a separate derivation.

<a id="use-a-saved-wheel"></a>

### How to run the checks offline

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

## What can an evaluator share?

An evaluator can [submit a report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or [open a public GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml). One submission covers the study. **V2** is the primary experiment, with a separate outcome for V1, V2 and V4. The report includes the kit identifier, installation method, assistance, repeated attempts, observations and discrepancies.

JSON files, raw logs, credentials, personal information and private data must remain local. Suspected privacy violations, incorrect certificates or unauthorized predictions require the [private reporting route](https://github.com/MohitKumarRostock/CertHead/security/policy).

GitHub displays the issue and username immediately. The alternative form requests separate consent to publish a summary with identifying details removed. A second person reviews the origin of the evidence, the conclusions it supports and the evaluator’s independence. The [public register](dashboard.md#phase-4-independent-reproduction) separates outside evaluations from project tests.

[Model selection and authorization](wind.md) · [Other evaluations](evaluation.md) · [Citation of the research and software](citation.md)
