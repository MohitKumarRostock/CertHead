# Contributing to CertHead

Contributions can help other teams reproduce a model evaluation, check a mathematical guarantee or diagnose a failure. Submit contributions to the [CertHead repository](https://github.com/MohitKumarRostock/CertHead) through a pull request. Follow the [private reporting procedure](SECURITY.md) for security or privacy concerns.

<a id="scientific-questions-and-evaluation-reports"></a>

## Where should I send a question or a result?

- Use [Discussions](https://github.com/MohitKumarRostock/CertHead/discussions) for questions, proposed uses and public examples.
- Use the [issue chooser](https://github.com/MohitKumarRostock/CertHead/issues/new/choose) for a setup problem, feature request or an approved evaluation summary. Public issues are visible to everyone.
- For a study of when to ask for help, see the [v2.2.0 study guide](docs/evaluate.md). For the v2.1.0 prediction study, follow the [external validation protocol](docs/validation.md) and the [register procedure](validation/README.md) for reproducibility work. Include all planned attempts. For example, a test of the expiry rule succeeds when the service withholds a prediction after authorization expires.
- For notebook contributions, use synthetic or public data, specify the exact package version, clear cell outputs and run the notebook from a clean kernel. Never submit private diagnostics, ledgers or raw records.

<a id="reproducible-installation"></a>

## How can I run the software tests?

Run the commands below from the repository root with Python 3.10 or later. The verification command checks the historical results included in the installed package.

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

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. Test the installed package as well as the editable checkout when changing packaging, examples or resource paths. See the [distribution and verification guide](RELEASE.md).

The continuous integration workflow runs tests with Python 3.10, 3.12 and 3.13. The packaging job checks the citation metadata and builds the website and Python distributions. It then installs the wheel and verifies it outside the source directory. Record the Python version and platform used for local tests.

<a id="evidence-for-a-contribution"></a>

## What should a reviewer be able to check?

| Change | Evidence to include with the review |
|---|---|
| Calculation or privacy mechanism | State the affected claim, assumptions and bounds. Include an example that a reader can solve by hand, a test at the decision threshold and an independent calculation. |
| Authorization, scheduling or inference | Show when a prediction is permitted and when it must be withheld. Where relevant, test clients with expired authorization, interrupted evaluations and duplicate identifiers. |
| Verifier or packaging | Reproduce the [model selection decisions](docs/verification.md) from the wind power simulation using an installed wheel outside the source tree. Check that altered evidence is rejected. |
| Tutorial or documentation | Run each documented command. Inspect the local site on wide and narrow screens. Check the printed guide if it includes the page. |

Use synthetic records, temporary directories and isolated test ledgers. For tests of exact arithmetic, include an example with fixed inputs and a known result. Randomized procedures can produce inconclusive results. Retain all attempts. Never reuse protected data to obtain a favorable outcome.

<a id="preserve-the-scientific-record"></a>

## Which study records need to stay intact?

The wind study records identifiers for the source files, lists of records, model choices and released statistics. Modifying any of these inputs can prevent verification. Preserve the study configuration and evidence identifier. Propose a separately versioned implementation if the calculation must change. Investigate a checksum mismatch before accepting a different checksum.

Explain whether a change implements the [scientific framework](docs/foundations.md), extends a result or changes an operating control. Cite the applicable theorem or source commit. Document how any change in assumptions affects the guarantees. Keep software authorship and research citations distinct.

<a id="documentation-builds"></a>

## How can I preview the guides?

Use Python 3.12 for documentation and release tooling. A dedicated environment keeps these dependencies separate from the runtime.

```sh
python -m pip install -r requirements-docs.txt
python -m mkdocs build --strict
python -m mkdocs serve
```

Stop the local preview with Ctrl+C before rebuilding. The printable manual describes version 2.1.0. Its reproduction requires a separate checkout of [the v2.1.0 tag](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0). In that checkout, install the packages in `requirements-manual.txt` in an environment compatible with WeasyPrint.

```sh
python -m pip install -r requirements-manual.txt
python tools/manual.py --out dist/manual
```

The print build needs the system libraries used by WeasyPrint, including Pango. The reference layout uses Lato and DejaVu Sans Mono. Install them locally for equivalent pagination. Exclude generated files from the pull request. Check diagrams, tables, code blocks and page breaks in the rendered files.

<a id="scientific-and-technical-review"></a>

## What belongs in a pull request?

Describe the user-visible behavior, changed files, test commands and any untested assumptions. Include the source and redistribution terms for test files in the [asset inventory](THIRD_PARTY.md). Contribute only material you have authority to share under the applicable terms.

Review the complete diff and file list. Exclude credentials, raw data, private ledgers, identity mappings, prediction logs and live URLs. Report suspected privacy or authorization failures using the [private reporting procedure](SECURITY.md).
