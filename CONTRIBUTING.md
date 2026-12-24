# Contributing to CertHead

CertHead supports human-supervised pilots. A useful contribution makes a decision easier to reproduce, a guarantee easier to check, or a failure easier to handle safely. Submit changes to the [CertHead repository](https://github.com/MohitKumarRostock/CertHead) through a pull request. Follow the [private reporting procedure](SECURITY.md) for security or privacy concerns.

## Contribute without changing code

- Use [Discussions](https://github.com/MohitKumarRostock/CertHead/discussions) for questions, proposed uses and public examples.
- Use the [issue chooser](https://github.com/MohitKumarRostock/CertHead/issues/new/choose) for a setup problem, feature request or an approved evaluation summary. Public issues are visible to everyone.
- Follow the [external validation protocol](docs/validation.md) and the [register procedure](validation/README.md) for reproducibility work. Include all planned attempts. A valid refusal can support a successful test.
- For notebook contributions, use synthetic or public data, pin the distribution version, clear cell outputs and test from a clean kernel. Never submit private diagnostics, ledgers or raw records.

## Start from a clean checkout

From the repository root, use Python 3.10 or later. The examples generate synthetic data and the historical verifier uses packaged evidence.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests
python -m certhead verify
python examples/first_task.py
python -m examples.finite_law
python -m examples.covertype
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. Test the installed package as well as the editable checkout when changing packaging, examples or resource paths. See the [release checklist](RELEASE.md).

The continuous integration workflow defines test jobs on Python 3.10, 3.12 and 3.13. Its packaging job checks citation metadata, builds the site and distributions, and verifies an installed wheel away from the source. A local run covers only the environment in which you ran it.

## Decide what to test

| Change | Evidence to include with the review |
|---|---|
| Calculation or privacy mechanism | State the affected claim, assumptions and bounds. Add a small hand-checkable example, a threshold case and an independent calculation. |
| Lifecycle, scheduling or inference | Exercise the successful path and refusal paths, including stale clients, interruption, duplicate identities and expiry where relevant. |
| Verifier or packaging | Run the [historical replay](docs/verification.md) from an installed wheel outside the source tree. Check that altered evidence is rejected. |
| Tutorial or documentation | Run each edited command and inspect the local site, including narrow screens and the PDF if the page is included. |

Use generated records, disposable directories and isolated test ledgers. Keep a deterministic fixture for exact arithmetic when needed. A stochastic example can legitimately withhold certification. Never rerun protected data to obtain a favorable result.

## Preserve the scientific record

The wind study commits to source bytes, roster definitions, model choices and recorded releases. A small edit to a committed module can break replay. Preserve the original profile and evidence identifier. Propose a separate versioned implementation for changes to the calculation. Never regenerate expected digests merely to clear a test failure.

Explain whether a change implements the [scientific framework](docs/foundations.md), extends a result or changes an operating control. Record the applicable theorem or source revision and update the limitations when assumptions change. Keep software authorship and research citations distinct.

## Build the guides

Use Python 3.12 for documentation and release tooling. A dedicated environment keeps these dependencies separate from the runtime.

```sh
python -m pip install -r requirements-docs.txt
python -m mkdocs build --strict
python -m mkdocs serve
```

Stop the local preview with Ctrl+C before rebuilding. To produce the printable guide from the repository root, install the manual dependencies in a compatible environment.

```sh
python -m pip install -r requirements-manual.txt
python tools/manual.py --out dist/manual
```

The print build needs the system libraries used by WeasyPrint, including Pango. The reference layout uses Lato and DejaVu Sans Mono. Install them locally for equivalent pagination. Keep generated output outside the source changes. Check diagrams, tables, code blocks and page breaks in the rendered files.

## Submit for review

Describe the user-visible behavior, changed files, test commands and any untested assumptions. Include attribution and redistribution terms for proposed fixtures in the [asset inventory](THIRD_PARTY.md). Contribute only material you have authority to share under the applicable terms.

Review the complete diff and file list. Exclude credentials, raw data, private ledgers, identity mappings, prediction logs and live URLs. Report suspected privacy or authorization failures using the [private reporting procedure](SECURITY.md).
