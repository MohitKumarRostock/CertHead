<a id="evaluate-certhead-210"></a>

<a id="what-can-you-check-with-certhead-210"></a>

# Evaluation guide for CertHead 2.1.0

The [evaluation kit](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip) covers prediction with a fixed encoder. An encoder converts a measurement into numerical features. It remains fixed while the prediction model learns. Reviewers can use the kit to reproduce decisions, examine the mathematical foundations or plan a study at an operating site.

Before extraction, the SHA-256 checksum of the downloaded ZIP file must match the value linked from the [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html). A mismatch requires a new, verified copy.

The labels V1 to V8 identify the evaluation questions. The checks require no account. The evaluator retains each completed worksheet locally as a plain text file.

| Question | Starting point |
|---|---|
| V3 · How small can prediction error be, and what can a message reveal? | The [independent worksheet](INDEPENDENT_REVIEW.md) contains the inputs. An independent review requires both calculations to be saved before consulting the protocol, source code or dashboard. |
| V5 · How does the software track privacy use? | The second part of [the worksheet](INDEPENDENT_REVIEW.md) uses the source code tagged v2.1.0. |
| V1, V2 and V4 · Can another user reproduce the decisions and detect a changed result? | The procedure below covers installation, verification and a test with altered evidence. The [short report](SHORT_REPORT.md) records all three outcomes. |
| V6 and V7 · When must the service withhold predictions? | The [validation protocol](https://mohitkumarrostock.github.io/CertHead/validation.html) specifies the tests. The [full report](REPORT_TEMPLATE.md) records the evidence. |
| V8 · Could the system work for a specific application? | The [application plan](APPLICATION_PLAN.md) must precede access to protected records. A prospective study also needs the [guide to observing an operating service](SHADOW_TRIAL.md). Operators retain control. |

<a id="reproduce-the-wind-study"></a>

<a id="reproduce-model-selection-decisions"></a>

<a id="can-the-software-reproduce-five-model-choices"></a>

## Reproduction of five model selection decisions

The example uses historical wind measurements in a simulation. The study assumed the request times, delays in receiving measured outcomes and costs. The test examines whether the software can reconstruct the five model selections and detect a deliberate change in a copy of the evidence.

1. **Plan the test.** A local copy of the [short report](SHORT_REPORT.md) records the kit identifier, operating system, Python version, planned attempts and relationship to the project before testing. Each attempt needs its own record, including failures.
2. **Check the files.** The programs are [reproduce.py](reproduce.py), [benchmark.py](benchmark.py) and [inspect_wind.py](inspect_wind.py). After reviewing them, compare the package checksum in [wheel.txt](wheel.txt) and the evidence identifier in `EVIDENCE_ID.txt` with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). Any mismatch must be resolved before testing.
3. **Run the test.** The following command runs inside the extracted folder with Python 3.10 or later, `venv` and `ensurepip`. Windows PowerShell accepts `py -3` in place of `python`. The offline instructions below cover computers without internet access.

```sh
python -I reproduce.py
```

The script checks the kit identifier and the checksums of all three Python programs, `wheel.txt` and `EVIDENCE_ID.txt` against `SHA256SUMS`. It downloads the Python package file, called a **wheel**, from PyPI. After verifying its SHA-256 checksum, it installs the package in a temporary environment and runs V1, V2 and V4.

A separate program reads the wind study results without importing CertHead. It uses the reported upper and lower bounds and simulated times to check the decisions. It cannot establish how the bounds were derived, whether the privacy proofs hold or where the measurements came from.

The script saves `attempt-01.json` locally, removes the temporary environment and sends no report. A second planned attempt needs a new filename, such as `--out attempt-02.json`. Each file records the script and package identifiers, date, operating system family, Python version, method, observations and outcomes. A saved file alone cannot establish independence or authorize deployment.

<a id="offline-option"></a>

<a id="how-to-run-the-test-offline"></a>

### Installation and verification without network access

The archive excludes the wheel and the original turbine measurements. The following command runs in the extracted directory on a computer with internet access and downloads the wheel from PyPI.

```sh
python -m pip download --only-binary=:all: --no-deps --require-hashes -r wheel.txt
```

The test computer requires the verified ZIP file and the wheel. With the wheel in the same directory as the extracted scripts, the following command verifies the package checksum and installs the saved file without contacting a package index.

```sh
python -I reproduce.py --wheel certhead_ai-2.1.0-py3-none-any.whl
```

Two shorter procedures cover different parts of the evaluation.

- `python -I inspect_wind.py certhead_ai-2.1.0-py3-none-any.whl` runs the separate calculation alone. That result cannot establish a Pass for V1, V2 or V4.

- `python -I benchmark.py --reproduce` runs a console-only test of all three experiments with access to PyPI.

<a id="if-a-check-stops"></a>

<a id="what-if-the-test-stops"></a>

### Interrupted and inconclusive tests

The local JSON file identifies the last completed step. If the program could not create this file, a manual record should document the failure. The [manual procedure](https://mohitkumarrostock.github.io/CertHead/validation.html#v1-install-from-a-clean-environment) identifies potential problems with the archive, wheel, Python environment or network.

A missing prerequisite can block V1. A verification error unrelated to the evidence, or a refusal with no specific reason, leaves the result inconclusive. An observation that contradicts a requirement can fail a test even if earlier tests passed. The report should include the separate program’s result and any disagreement with the verifier.

<a id="record-the-revision-and-share-a-result"></a>

<a id="identify-the-kit-and-share-a-result"></a>

<a id="which-identifiers-belong-in-the-report"></a>

## Identification of the software and evaluation kit

The ZIP checksum covers the entire archive. Within the archive, `SHA256SUMS` lists the files and their checksums. The SHA-256 checksum of this list is the kit identifier in `KIT_ID.txt`. Different kits can test the same [software release](https://doi.org/10.5281/zenodo.25585259), so the report records both the software and the kit identifiers.

The [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html) explains how to share an approved summary. Logs, credentials, identifiers, privacy databases and private data remain local. Public listing and disclosure of V8 registration details require separate consent. [Confidential reporting](https://github.com/MohitKumarRostock/CertHead/security/policy) covers suspected failures of privacy, authorization or certification.

Mohit Kumar developed the software. [Mohit Kumar and Somayeh Kargaran developed the mathematical framework](https://arxiv.org/abs/2612.36569v1). The extracted folder includes `NOTICE`, `THIRD_PARTY.md`, the code license in `LICENSE` and the documentation license in `LICENSES/CC-BY-4.0.txt`.
