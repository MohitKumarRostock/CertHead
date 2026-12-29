# CertHead research candidate qualification

The archive is the unchanged `certhead-unified 0.1.0rc4` candidate from Phase 12.30. It contains worked examples. This directory supports controlled software checks and makes no change to the stable release v2.1.0. The original archive records the status at preparation.

The candidate ZIP has SHA-256 `fb897995e26eb6ca548a5a087b78d2d6c151322142a2beb2589a33eb200a9660`. Compare it with an independent record before execution.

## Native comparison

On a test machine with CPython 3.12 or 3.13, pip supporting `--python`, and venv, the following command runs the unmodified package checks in temporary directories.

```sh
python -IB qualify.py --out observed.json
```

The host and target interpreter are the same unless `--python PATH` specifies a second local interpreter. The host supplies pip. No model files, network calls during assessment, service credentials or service records are required. A clean run checks the complete scientific comparison, installer controls, transitions from RC3 to RC4 and back, original stable exports, installed interface and receipt replay. A skipped control prevents a complete result. A failure report may contain local paths. Review such paths before sharing and retain the original privately.

The experiment requires a completed run on each specified architecture for every interpreter claimed. Jobs without a complete artifact supply no passing evidence. A common digest covers the scientific outputs after removing only hardware and interpreter labels from the relevant sections. Separate tests preserve native stable exports. The runner verifies the original bytes on each system. All claims are limited to the tested program and inputs. No independent human validation, support commitment, commercial benefit or permission to operate follows from these checks.

The archive retains the source and attribution notices. The qualification script is supplied under the project's Apache 2.0 license.
