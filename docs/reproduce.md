---
title: Reproduce model selection decisions
description: Reconstruct model selection decisions, check when authorization expired and test whether the CertHead v2.1.0 verifier detects altered evidence.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.1.0 &nbsp; / &nbsp; Independent reproduction</div>

<a id="can-you-verify-a-model-decision"></a>

# How can you verify model selection decisions?

The evaluation kit checks whether CertHead reproduces the recorded model selection decisions. It then changes the number of candidate reports from 60 to 61 in a copy of the evidence and tests whether the verifier detects the discrepancy.

<div class="ch-links" markdown="1">

[Download the evaluation kit](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip) [Get the checksum](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip.sha256)

</div>
</div>

The example uses historical wind turbine measurements and simulated request times, label delays and costs. The model selected in each of five periods met all nine requirements. Why did the service still withhold 36 predictions between two evaluations? The test compares the expiry time of the previous authorization with the time at which the next set of labels became available.

This exercise checks the software and the published results. The [independent worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) covers the mathematics and privacy accounting separately.

**Requirements.** The script uses Python 3.10 or later with `venv` and `ensurepip`. It obtains the Python package file (the wheel) from PyPI or a [saved copy](#use-a-saved-wheel). The wheel contains the public evidence. No GitHub account, training records, sensor files or API keys are necessary.

## Run one attempt

1. Verify the downloaded ZIP against its checksum before extracting it. On Linux, use `sha256sum -c CertHead-2.1.0-Evaluation-Kit.zip.sha256`. On macOS, use `shasum -a 256 -c CertHead-2.1.0-Evaluation-Kit.zip.sha256`. On Windows, compare the result of `Get-FileHash .\CertHead-2.1.0-Evaluation-Kit.zip` with the checksum.
2. Extract the ZIP into an empty folder and read `START_HERE.md`. Before starting, use a copy of `SHORT_REPORT.md` to describe your relationship to the project, computing environment, planned attempts and any assistance.
3. Inspect the scripts. Compare the wheel hash in `wheel.txt` and the identifier in `EVIDENCE_ID.txt` with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). Stop if either differs.
4. Run the following command in the folder containing `reproduce.py`. On Windows, substitute `py -3` for `python` if necessary.

```sh
python -I reproduce.py
```

The script downloads the specified wheel, installs the package in a temporary environment, runs the checks and removes the environment. It sends no report.

Keep `attempt-01.json` locally. It records the kit identifier, hashes of the script and wheel, computing environment, last step reached and observations. The script preserves existing results. Use a distinct file name for each planned repetition, for example `--out attempt-02.json`.

## What counts as a result?

The validation protocol assigns a code to each experiment. This exercise covers three of them.

| Check | Evidence for a pass |
|---|---|
| **V1 · Installation** | The wheel hash matches the published value, dependency checks succeed and the command-line interface (CLI) reports CertHead 2.1.0. |
| **V2 · Model selection** | The verifier accepts the original file with the published evidence identifier. All [specified results](validation.md#model-selection-verification) match. Verification uses no additional privacy budget and grants no permission to make predictions. |
| **V4 · Altered copy** | The verifier accepts the original. Changing the report count from 60 to 61 causes a nonzero exit code specifically because the evidence differs. |

**Check when authorization expired.** A prediction head is the task-specific model fitted to features from a fixed encoder. Identify the head in use before authorization expired and the head selected when the next set of labels arrived. Compare the expiry time with the time of the next decision. Explain why predictions were unavailable between those times.

Record **Fail** if the result contradicts a stated condition. Use **Blocked** when a missing prerequisite prevents testing. Use **Inconclusive** when an unrelated error leaves the question open and **Not run** for checks omitted from the plan.

If the script stops, record the last step reached and consult the [manual procedure](validation.md). Keep all attempts, including unsuccessful ones.

<a id="look-beyond-the-cli"></a>

## Check the decisions with a separate program

The kit runs [a separate Python program](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/inspect_wind.py) that reads the wheel as an archive without importing CertHead. The program checks each of 12 candidates against all nine requirements in each of five periods. It uses the published interval endpoints and paired comparisons to reconstruct the decisions. It then compares authorization periods with the recorded times of requests and label arrivals.

The result appears under `cross_check`. Report discrepancies even if V1, V2 and V4 pass.

The program assumes the published interval endpoints are correct. It cannot verify model training, the derivation of the intervals, the privacy proofs, the source of the sensor measurements or future performance. The project supplies both programs. An independent mathematical review requires a separate derivation.

### Use a saved wheel

On a computer with internet access, download the wheel once using the extracted `wheel.txt`.

```sh
python -m pip download --only-binary=:all: --no-deps --require-hashes -r wheel.txt
```

Transfer the verified ZIP and wheel to the evaluation computer. Place the wheel beside `reproduce.py`. The following command runs the complete test offline.

```sh
python -I reproduce.py --wheel certhead_ai-2.1.0-py3-none-any.whl
```

To run only the separate Python program without installing the wheel, use `python -I inspect_wind.py certhead_ai-2.1.0-py3-none-any.whl`.

## Share one short report

[Send a report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or [open a public validation issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml). Use one route. Select **V2** as the primary experiment and report the V1, V2 and V4 outcomes separately in that submission. Include the kit identifier, installation method, assistance, repeated attempts, observations and any discrepancies.

Exclude JSON files, raw logs, credentials, personal details and private data. For suspected privacy violations, incorrect certificates or unauthorized inference, use the [private reporting route](https://github.com/MohitKumarRostock/CertHead/security/policy).

GitHub displays the issue and your username immediately. The alternative form requests separate consent for publication of a redacted summary. A second person checks the source of the evidence, the conclusions it supports and the evaluator’s independence. The project reports its own tests separately from [external results](dashboard.md#phase-4-independent-reproduction).

[Model selection and authorization](wind.md) · [Other evaluations](evaluation.md) · [Cite the research and software](citation.md)
