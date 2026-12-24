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

1. Record the date, kit ID, environment, planned attempts and any assistance. Read the checks in [SHORT_REPORT.md](SHORT_REPORT.md) before running the script.
2. Inspect [benchmark.py](benchmark.py). Compare the values in [wheel.txt](wheel.txt) and `EVIDENCE_ID.txt` with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). Stop if they differ.
3. Open a terminal in this extracted folder. Use Python 3.10 or newer with `venv` and internet access to PyPI.

```sh
python -I benchmark.py --reproduce
```

The script creates a temporary environment, installs the pinned `certhead-ai==2.1.0` wheel from PyPI, checks the original and modified evidence and removes the environment. The wheel includes the evidence. This ZIP contains neither the wheel nor raw wind data. The script sends no report. On Windows, use `py -3` in place of `python` if needed.

If a stage stops, note the last completed check and consult the [manual steps](https://mohitkumarrostock.github.io/CertHead/validation.html#v1-install-from-a-clean-environment). Keep all attempts, including failures. The study uses historical measurements with simulated delays and costs. A successful replay grants no deployment authority.

## Record the revision and share a result

The `KIT_ID.txt` is the SHA-256 digest of `SHA256SUMS`, which lists every payload file. The separate ZIP checksum covers the entire archive. Compare it with the checksum on the [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html) before use. The kit can change while the [software release](https://doi.org/10.5281/zenodo.25585259) remains fixed.

Use the [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html) for reporting options. Share only an authorized, non-sensitive summary. Keep logs, credentials, identifiers, ledgers and private data out of submissions. [Report suspected privacy, authorization or certification faults privately](https://github.com/MohitKumarRostock/CertHead/security/policy).

Software by Mohit Kumar. [Scientific work by Mohit Kumar and Somayeh Kargaran](https://arxiv.org/abs/2612.36569v1). The extracted folder includes `NOTICE`, `THIRD_PARTY.md`, the code license in `LICENSE` and the documentation license in `LICENSES/CC-BY-4.0.txt`. This kit adapts the evaluation guides for standalone use.
