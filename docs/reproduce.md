---
title: Reproduction of model selection decisions
description: Reconstruct model selection decisions, check when authorization expired and test whether the CertHead v2.1.0 verifier detects altered evidence.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.1.0 &nbsp; / &nbsp; Independent reproduction</div>

<a id="can-you-verify-a-model-decision"></a>

<a id="how-can-you-verify-model-selection-decisions"></a>

# Reproduction of model selection decisions

The kit reconstructs the five model selection decisions published with v2.1.0. It then changes the report count from 60 to 61 in a copy of the evidence and checks whether the verifier detects the discrepancy.

<div class="ch-links" markdown="1">

[Download the evaluation kit](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip) [Get the checksum](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip.sha256)

</div>
</div>

**Illustration with historical measurements.** The simulation combines wind turbine measurements with assumed request times, label delays and costs. The selected model met all nine requirements in each period. The service nevertheless withheld 36 predictions between two evaluations. Comparing the expiry time with the next decision time explains this interval.

The results concern the published software and its evidence. The [independent worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) covers the mathematics and privacy accounting. A separate [v2.2.0 example](joint.md) verifies a joint intervention record.

**Requirements.** The script uses Python 3.10 or later with `venv` and `ensurepip`. It obtains the Python package file (the wheel) from PyPI or a [saved copy](#use-a-saved-wheel). The wheel contains the public evidence. No GitHub account, training records, sensor files or API keys are necessary.

## Run one attempt

1. Verify the downloaded ZIP against its checksum before extracting it. On Linux, use `sha256sum -c CertHead-2.1.0-Evaluation-Kit.zip.sha256`. On macOS, use `shasum -a 256 -c CertHead-2.1.0-Evaluation-Kit.zip.sha256`. On Windows, compare the result of `Get-FileHash .\CertHead-2.1.0-Evaluation-Kit.zip` with the checksum.
2. Extract the ZIP into an empty folder and read `START_HERE.md`. Before starting, use a copy of `SHORT_REPORT.md` to describe your relationship to the project, computing environment, planned attempts and any assistance.
3. Inspect the scripts. Compare the wheel hash in `wheel.txt` and the identifier in `EVIDENCE_ID.txt` with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). Stop if either differs.
4. Run the following command in the folder containing `reproduce.py`. On Windows, substitute `py -3` for `python` if necessary.

```sh
python -I reproduce.py
```

The script downloads the specified wheel, installs it in a temporary environment, runs the checks and removes the environment. The results remain local.

The file `attempt-01.json` records the kit identifier, hashes of the script and wheel, computing environment, last step reached and observations. Retain it locally. The script preserves existing files. Each planned repetition needs a distinct filename, such as `--out attempt-02.json`.

## What counts as a result?

The validation protocol assigns a code to each experiment. This exercise covers three of them.

| Check | Evidence for a pass |
|---|---|
| **V1 · Installation** | The wheel hash matches the published value, dependency checks succeed and the command-line interface (CLI) reports CertHead 2.1.0. |
| **V2 · Model selection** | The verifier accepts the original file with the published evidence identifier. All [specified results](validation.md#model-selection-verification) match. Verification uses no additional privacy budget and grants no permission to make predictions. |
| **V4 · Altered copy** | The verifier accepts the original. Changing the report count from 60 to 61 causes a nonzero exit code specifically because the evidence differs. |

**Interpreting expiry.** A prediction head is a task-specific model fitted to features from a fixed encoder. The report should identify the head in use before expiry and the head selected at the next decision. It should give both times and explain the gap in authorization.

Record **Fail** if the result contradicts a stated condition. Use **Blocked** when a missing prerequisite prevents testing. Use **Inconclusive** when an unrelated error leaves the question open and **Not run** for checks omitted from the plan.

If the script stops, record the last step reached and consult the [manual procedure](validation.md). Keep all attempts, including unsuccessful ones.

<a id="look-beyond-the-cli"></a>

## Check the decisions with a separate program

The kit runs [a separate Python program](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/inspect_wind.py) that reads the wheel as an archive without importing CertHead. The program checks each of 12 candidates against all nine requirements in each of five periods. It uses the published interval endpoints and paired comparisons to reconstruct the decisions. It then compares authorization periods with the recorded times of requests and label arrivals.

The field `cross_check` records this calculation. A discrepancy warrants investigation even if V1, V2 and V4 pass.

The program treats the published interval endpoints as given. It cannot verify the original training, derivation of intervals, privacy proofs, source measurements or future performance. Both programs come from the project. An independent mathematical review requires a separate derivation.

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

GitHub displays the issue and username immediately. The alternative form requests separate consent to publish a redacted summary. A second person reviews the source of the evidence, the conclusions it supports and the evaluator’s independence. The [public register](dashboard.md#phase-4-independent-reproduction) distinguishes external evaluations from project tests.

[Model selection and authorization](wind.md) · [Other evaluations](evaluation.md) · [Cite the research and software](citation.md)
