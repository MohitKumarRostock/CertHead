# Evaluate CertHead 2.1.0

These instructions refer to the extracted [evaluation ZIP](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Evaluation-Kit.zip).

Choose one check. All the worksheets are plain text. Keep originals and use separate local copies for your notes. No account is needed to run the checks.

| Goal | Start here |
|---|---|
| Derive a risk minimum from first principles (V3) | Open [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md) first. Save your own result before consulting the protocol, source or dashboard. |
| Check privacy accounting (V5) | Use the second part of [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md) with the tagged source. |
| Reproduce the public wind simulation (V1, V2, V4) | Follow the steps below and record all three outcomes in [SHORT_REPORT.md](SHORT_REPORT.md). |
| Check operational controls (V6, V7) | Follow the [validation protocol](https://mohitkumarrostock.github.io/CertHead/validation.html) and use [REPORT_TEMPLATE.md](REPORT_TEMPLATE.md). |
| Evaluate a new application or observe a site (V8) | Complete [APPLICATION_PLAN.md](APPLICATION_PLAN.md) before access to protected records. Use [SHADOW_TRIAL.md](SHADOW_TRIAL.md) for a prospective site trial. Keep operators in control. |

## Reproduce the wind study

1. Save a separate local copy of [SHORT_REPORT.md](SHORT_REPORT.md). Record the kit ID, environment, planned attempts and relationship to the project before starting. Keep every attempt, including failures.
2. Inspect [reproduce.py](reproduce.py), [benchmark.py](benchmark.py) and [inspect_wind.py](inspect_wind.py). Compare [wheel.txt](wheel.txt) and `EVIDENCE_ID.txt` with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). Stop if they differ.
3. In this extracted folder use Python 3.10 or newer with `venv` and `ensurepip`. In Windows PowerShell you can replace `python` with `py -3`.

```sh
python -I reproduce.py
```

The runner checks the kit ID, three scripts and two pins against the manifest. It downloads the exact PyPI wheel, checks its SHA-256, installs it in a temporary environment and runs V1, V2 and V4. A second reader checks the published wind record without importing CertHead. It starts from the released intervals and simulated timestamps. It cannot establish the correctness of the interval derivations, the privacy proofs or the original sensor data.

The runner saves `attempt-01.json` locally. It sends no report and removes the temporary environment. Use `--out attempt-02.json` for a second planned attempt. The JSON contains tool and artifact identifiers, date, OS family, Python version, method, public observations and outcomes. It confers no independent status or permission to deploy. The simulation used historical wind measurements and simulated timing and costs.

### Offline option

This archive omits the wheel and raw measurements. On a connected computer use the following command in the extracted folder. Transfer the saved wheel and checked ZIP to the test machine.

```sh
python -m pip download --only-binary=:all: --no-deps --require-hashes -r wheel.txt
```

Place the file beside the extracted scripts and supply it explicitly. The installation uses the same pinned hash and no package index.

```sh
python -I reproduce.py --wheel certhead_ai-2.1.0-py3-none-any.whl
```

To run only the additional reader, use `python -I inspect_wind.py certhead_ai-2.1.0-py3-none-any.whl`. That exercise alone does not cover V1, V2 or V4. The earlier console-only command `python -I benchmark.py --reproduce` remains available.

### If a check stops

Read the stage in the local record. An unavailable prerequisite can block V1. Recheck the ZIP, wheel, Python environment and network as appropriate. An unexpected error during replay or a nonspecific refusal leaves a result inconclusive. A contradiction can fail a check even when earlier checks passed. The extra reader has its own outcome. Report any disagreement separately. If the record could not be created, document the failure manually. Use the [manual procedure](https://mohitkumarrostock.github.io/CertHead/validation.html#v1-install-from-a-clean-environment) to investigate.

## Record the revision and share a result

The `KIT_ID.txt` is the SHA-256 digest of `SHA256SUMS`, which lists every payload file. The separate ZIP checksum covers the entire archive. Compare it with the checksum on the [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html) before use. The kit can change while the [software release](https://doi.org/10.5281/zenodo.25585259) remains fixed.

Use the [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html) for reporting options. Share only an authorized, non-sensitive summary. Keep logs, credentials, identifiers, ledgers and private data out of submissions. [Report suspected privacy, authorization or certification faults privately](https://github.com/MohitKumarRostock/CertHead/security/policy).

Software by Mohit Kumar. [Scientific work by Mohit Kumar and Somayeh Kargaran](https://arxiv.org/abs/2612.36569v1). The extracted folder includes `NOTICE`, `THIRD_PARTY.md`, the code license in `LICENSE` and the documentation license in `LICENSES/CC-BY-4.0.txt`. This kit adapts the evaluation guides for standalone use.
