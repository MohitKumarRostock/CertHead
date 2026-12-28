# Evaluate CertHead 2.1.0

These instructions apply to the [evaluation ZIP](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip). Compare the ZIP file’s SHA-256 checksum with the value on the [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html) before extracting the archive. If the checksums differ, stop.

Choose an evaluation from the table. The worksheets are plain text. Save a separate local copy of each worksheet you complete. The checks require no account.

| Evaluation | Procedure |
|---|---|
| V3 · Check prediction risk and message probabilities independently | Open [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md) first. Find the minimum prediction risk and compare the probabilities of each possible message across input indices. Save both results before consulting the protocol, source code or dashboard. |
| V5 · Check privacy accounting | Use the second part of [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md) with the source code tagged v2.1.0. |
| V1, V2 and V4 · Reproduce model selection decisions | Follow the steps below. Record the installation, verification and altered evidence test outcomes in [SHORT_REPORT.md](SHORT_REPORT.md). |
| V6 and V7 · Check when the service must withhold predictions | Follow the [validation protocol](https://mohitkumarrostock.github.io/CertHead/validation.html) and use [REPORT_TEMPLATE.md](REPORT_TEMPLATE.md). |
| V8 · Evaluate an application | Complete [APPLICATION_PLAN.md](APPLICATION_PLAN.md) before accessing protected records. For a prospective site trial, also use [SHADOW_TRIAL.md](SHADOW_TRIAL.md). Operators must retain control. |

<a id="reproduce-the-wind-study"></a>

## Reproduce model selection decisions

The evaluation kit checks whether the software can reconstruct the recorded model selection decisions and detect a deliberate change to a copy of the evidence. The five decisions come from a study that used historical wind turbine measurements and simulated request times, delays in receiving measured power values and costs.

1. Save a local copy of [SHORT_REPORT.md](SHORT_REPORT.md). Before testing, record the kit identifier, operating system, Python version, planned attempts and relationship to the project. Keep a record of every attempt, including failures.
2. Inspect [reproduce.py](reproduce.py), [benchmark.py](benchmark.py) and [inspect_wind.py](inspect_wind.py). Compare the Python package hash in [wheel.txt](wheel.txt) and the evidence identifier in `EVIDENCE_ID.txt` with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). Stop if either value differs.
3. From the extracted folder, run the command below using Python 3.10 or later with `venv` and `ensurepip`. In Windows PowerShell, you can replace `python` with `py -3`. For a computer without internet access, follow the offline procedure below instead.

```sh
python -I reproduce.py
```

The script checks the kit identifier and compares five files with the list of checksums in `SHA256SUMS`. These files are the three Python programs, `wheel.txt` and `EVIDENCE_ID.txt`. The script downloads the specified Python package file, called a *wheel*, from PyPI. It verifies the SHA-256 checksum, installs the package in a temporary environment and runs V1, V2 and V4.

A separate program reads the wind study evidence without importing CertHead. It uses the published interval endpoints and simulated timestamps to check the decisions. It cannot verify the derivation of the intervals, the privacy proofs or the origin of the turbine measurements.

The script saves `attempt-01.json` on your computer, removes the temporary environment and sends no report. Use `--out attempt-02.json` for a second planned attempt. The JSON file records identifiers for the scripts and package, the date, operating system family, Python version, method, observations and outcomes. A local record cannot establish evaluator independence or authorize deployment.

### Offline option

The archive excludes the wheel and raw turbine measurements. On a computer with internet access, run the following command in the extracted folder.

```sh
python -m pip download --only-binary=:all: --no-deps --require-hashes -r wheel.txt
```

Transfer the wheel and verified ZIP file to the test computer. Extract the ZIP file and place the wheel beside the scripts. The following command checks the same package hash and installs directly from the saved wheel without contacting a package index.

```sh
python -I reproduce.py --wheel certhead_ai-2.1.0-py3-none-any.whl
```

To run only the separate Python program, use `python -I inspect_wind.py certhead_ai-2.1.0-py3-none-any.whl`. This command alone cannot establish a Pass for V1, V2 or V4. For a console-only test of those three experiments with access to PyPI, run `python -I benchmark.py --reproduce`.

### If a check stops

Find the last step recorded in the local JSON file. If the script could not create the file, document the failure manually. Check the archive, wheel, Python environment and network access as appropriate. Use the [manual procedure](https://mohitkumarrostock.github.io/CertHead/validation.html#v1-install-from-a-clean-environment) to investigate.

A missing prerequisite can block V1. A verification error unrelated to the evidence or a refusal without a specific reason leaves the corresponding result inconclusive. A result that contradicts a requirement can fail a test even if the preceding tests passed. Report the separate Python program’s outcome and any discrepancies with the verifier.

<a id="record-the-revision-and-share-a-result"></a>

## Identify the kit and share a result

The file `KIT_ID.txt` contains the SHA-256 digest of `SHA256SUMS`, which lists the files supplied for evaluation. The ZIP checksum covers the complete archive. Record the kit identifier separately from the [software release](https://doi.org/10.5281/zenodo.25585259) because different kits can test the same software version.

Use the [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html) for reporting options. Share only an authorized, non-sensitive summary. Exclude logs, credentials, sensitive identifiers, privacy ledgers and private data from submissions. [Report suspected privacy, authorization or certification faults privately](https://github.com/MohitKumarRostock/CertHead/security/policy).

Mohit Kumar developed the software. [Mohit Kumar and Somayeh Kargaran developed the mathematical framework](https://arxiv.org/abs/2612.36569v1). The extracted folder includes `NOTICE`, `THIRD_PARTY.md`, the code license in `LICENSE` and the documentation license in `LICENSES/CC-BY-4.0.txt`.
