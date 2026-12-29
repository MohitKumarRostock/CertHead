# Native qualification of the integrated development build

Phase 12.29 · Technical test branch. The development archive preserves its original Phase 12.28 identifier and describes its status at preparation. This branch makes that build visible for an installation experiment. Stable software v2.1.0, the published RC3 research candidate and their release channels remain separate. The test does not publish packages or authorize operation.

## Question

Can a fresh installation and an installation reached through a version transition reproduce the preserved evidence on the target host? Can the original verifier still read each native export after rollback? The two environments have the same operator. Execution on hosted runners is internal testing.

## Reproduction

In this directory the following command requires CPython 3.12 or 3.13, virtual environment support and a host pip supporting `--python`. All three installation wheels are inside the archive. No existing installation is changed. The version transition includes negative controls performed in a disposable environment. No model files, prompts or user data are needed.

```sh
python -IB qualify.py --out observed.json
```

An optional `--python PATH` selects another target interpreter on the same system. The output must be a new file. A successful run records the interpreter, architecture, file identities, earlier assessments, fresh comparisons, version transitions and rejections. Failures stop the process. Logs and incomplete runs should be retained for diagnosis. The report digest detects changes relative to a retained original. It cannot establish who ran the test or the origin of the program.

## Prespecified comparison

The unchanged archive has SHA-256 `d6f6e2135729a255c0d801848bd98808acb2bbb3f9bf5421507dfbdbe63430dc`. Both the direct installation and the temporary launcher must pass the complete archived suite. The installed program must reproduce all eleven saved browser records byte for byte. A separate calculation and the candidate must agree on all eight worked challenges in [the calculation study](theory/README.md). These are distinct from the prospective external review exercises. This directory contains worked answers.

In the second environment the procedure switches from RC3 to the development build, returns to RC3 and reinstalls the development build. At each of four states the original stable export must verify with its original identifier. Its raw bytes must equal the fixed host reference. Text mode on Windows can write CRLF. The Windows pin is derived from the reference LF bytes by replacing every newline with CRLF. No other transformation is accepted. A separate Windows run is needed to test this prediction. Unified records use a binary writer and retain a single byte reference. The source distributions and wheels are unmodified.

The integrated distribution uses the `certhead-ai` stable wheel. The GitHub wheel named `certhead` shares its import and commands. Installing both in an existing environment can cause loss of those files. Only the disposable conflict control deliberately combines them.

## Attribution

CertHead project, maintained by Mohit Kumar. The installed and transition scripts adapt the Phase 12.28 verification procedures. The code follows the Apache License 2.0. Original documentation follows CC BY 4.0. Earlier artifacts and adapted datasets retain their attributions and licenses inside the archive. No weights or raw benchmark text are included. AI assistance was used in preparing the calculations, software and documentation.
