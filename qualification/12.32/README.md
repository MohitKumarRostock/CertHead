# CertHead · Phase 12.32

This branch tests the integrated research build `certhead-unified 0.1.0rc5`. The main branch, published RC3 and stable software v2.1.0 are outside this experiment. The archive includes worked examples and the earlier scientific manuscript. Model weights and service data are unnecessary.

The candidate ZIP has SHA-256 `456e249e750193247fefa75873bc1f43c57c7aa5bfd433c9c3ebc0db3930590a`. The integrated wheel has SHA-256 `92d8a26df815c27d3346ee42dfdeb6fda7964bff535e4ed1755c8aa9c81806fc`. The standalone test program has SHA-256 `c0215ff0ffefc0d11794752646a07bd32c29e010bdb27a6dcdae4150b953c415`. Their identity requires a separately trusted record.

## Native comparison

Each trial uses CPython 3.12 or 3.13 with venv and pip supporting `--python`. The test checks the archive, scientific decisions, threshold cases in the unit suite, installation controls and restoration of the earlier installation within disposable environments. Browser rendering is evaluated separately. A skipped control leaves qualification incomplete.

```sh
python -IB qualify.py --out observed.json
```

On an Apple silicon Mac with native interpreters the following commands run both comparisons from this directory. The Apple check refuses Intel and translated interpreters. The two RC4 commands use the original driver in the adjacent 12.31 directory. The driver reports the architecture separately. Each output needs a new name.

```sh
python3.12 -IB qualify.py --apple --out rc5-312.json
python3.13 -IB qualify.py --apple --out rc5-313.json
python3.12 -IB ../12.31/qualify.py --out rc4-312.json
python3.13 -IB ../12.31/qualify.py --out rc4-313.json
```

Every Apple return must identify Darwin and arm64. A queued job or a job cancelled before execution supplies no test result. Linux on Arm and Intel macOS are separate comparisons. An outside evaluator retains the original reports, host description, commands, provenance and any failures. Error messages can contain local paths.

## Changes and limits

The command-line interface checks exact equality at strict positive charge thresholds, including long rational outputs. Equality fails the relevant strict test. The Workbench distinguishes small nonzero savings from zero. The scientific rule and the two dependency wheels have not changed. The public examples illustrate conditional statements. No independent evaluation, field result, deployment permission or commercial performance claim follows from the automated tests.

The test code is supplied under Apache 2.0. Attribution and terms for the kit are in the included notices.
