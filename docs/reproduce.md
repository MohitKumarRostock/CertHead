---
title: Reproduce a CertHead decision
description: Test whether released evidence supports a model decision and whether a changed export is rejected. Use the pinned CertHead v2.1.0 evaluation kit.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.1.0 &nbsp; / &nbsp; Independent reproduction</div>

# Can you verify a model decision?

Check that the released evidence leads to the recorded decisions. Then change one count in a copy. Can you tell whether the verifier detects that specific change?

<div class="ch-links" markdown="1">

[Download the evaluation kit](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip) [Get the checksum](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip.sha256)

</div>
</div>

**The test case.** A historical wind simulation recorded five decisions and 36 requests withheld after permission expired. Reconstruct how a head could pass nine checks and still be unable to serve. The timing and costs were simulated. This checks the release and its evidence. The [independent worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) addresses the mathematics and privacy accounting separately.

**You need** Python 3.10 or newer with `venv` and `ensurepip`, and access to PyPI or a [saved wheel](#use-a-saved-wheel). The public evidence is included in the wheel. No GitHub account, training records, sensor files or API keys are needed.

## Run one attempt

1. Compare the ZIP with its downloaded checksum before extracting it. On Linux use `sha256sum -c CertHead-2.1.0-Evaluation-Kit.zip.sha256`. On macOS use `shasum -a 256 -c CertHead-2.1.0-Evaluation-Kit.zip.sha256`. On Windows compare the value from `Get-FileHash .\CertHead-2.1.0-Evaluation-Kit.zip` with the checksum.
2. Extract the ZIP into a new folder. Read `START_HERE.md`. Make a working copy of `SHORT_REPORT.md` and record your relationship to the project, environment, planned attempts and any help before starting.
3. Review the scripts. Compare the pinned wheel hash in `wheel.txt` and the ID in `EVIDENCE_ID.txt` with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). Stop if they differ.
4. In the folder containing `reproduce.py`, run the command below. Use `py -3` in place of `python` on Windows if needed.

```sh
python -I reproduce.py
```

This downloads the pinned wheel, installs it in a temporary environment, performs the checks and removes the environment. **Nothing is submitted.** Keep `attempt-01.json` locally. It records the kit ID, script and wheel hashes, environment, stage and checked observations. Use a new name such as `--out attempt-02.json` for each further planned run. An existing record is never overwritten.

## What counts as a result?

| Check | Evidence for a pass |
|---|---|
| **V1 · Installation** | The published wheel hash matches, dependency checks succeed and the CLI reports CertHead 2.1.0. |
| **V2 · Historical replay** | The original export verifies under the published evidence ID, all [specified values](validation.md#v2-reproduce-the-wind-decisions) match and the replay spends zero additional privacy budget. It grants no permission to serve predictions. |
| **V4 · Altered copy** | The original verifies. Changing the report count from 60 to 61 produces a nonzero exit specifically for an evidence mismatch. |

**Explain the gap in your own words.** Compare the simulated expiry time with the next assessment. Which head was active before the gap? Which head qualified when labels arrived? A correct installation alone cannot answer those questions.

A contradiction is a **Fail**. Missing prerequisites can leave a check **Blocked**. An unrelated error can leave it **Inconclusive**. Keep skipped checks as **Not run**. If the script stops, record the last stage, preserve every attempt and consult the [manual procedure](validation.md). A failure to run the script is also worth reporting.

## Look beyond the CLI

The kit also runs [a separate Python reader](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/inspect_wind.py). It reads the pinned wheel as an archive without importing CertHead. It compares the released bounds and paired margins against the nine thresholds for 12 candidates in each of five periods. It reconstructs the decisions and checks the simulated authorization clock against the request and label journal.

The reader records its own result under `cross_check`. Report any disagreement even if all three main checks pass. This extra check starts with the published interval endpoints. It cannot establish the original fit, interval derivations, privacy proofs, sensor provenance or future performance. Both tools come from the project. Running them alone does not establish an independent mathematical review.

### Use a saved wheel

Download the wheel once on a connected computer using the extracted `wheel.txt`.

```sh
python -m pip download --only-binary=:all: --no-deps --require-hashes -r wheel.txt
```

Transfer the checked ZIP and wheel to the evaluation machine. Place the wheel beside `reproduce.py` and run the following for a complete attempt without using a package index.

```sh
python -I reproduce.py --wheel certhead_ai-2.1.0-py3-none-any.whl
```

For a separate inspection without installing the wheel, run `python -I inspect_wind.py certhead_ai-2.1.0-py3-none-any.whl`. This covers only the additional reader.

## Share one short report

[Send a report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or [open a public validation issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml). Choose **V2** as the primary experiment. Include separate V1, V2 and V4 outcomes in the same report. Describe what you observed, your kit ID, installation route, assistance, repeated attempts and any disagreements. Use one route only.

Keep JSON records, raw logs, credentials, personal details and private data out of submissions. If you suspect a privacy leak, incorrect certificate or unauthorized inference, use the [private reporting route](https://github.com/MohitKumarRostock/CertHead/security/policy).

A GitHub issue is public immediately. The alternative form asks separately for permission to list a redacted summary. A second person reviews provenance, evidence and independence before a result counts. Project rehearsals stay separate from [external results](dashboard.md#phase-4-independent-reproduction).

[Wind study and simulation assumptions](wind.md) · [Other evaluations](evaluation.md) · [Cite the research and software](citation.md)
