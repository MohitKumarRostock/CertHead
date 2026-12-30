# Contributing to CertHead

Contributors can reproduce a model evaluation, check a mathematical guarantee, improve an example or diagnose a failure. Submit proposed changes to the [CertHead repository](https://github.com/MohitKumarRostock/CertHead) through a pull request. Use the [private reporting procedure](SECURITY.md) for security and privacy concerns.

<a id="scientific-questions-and-evaluation-reports"></a>

<a id="where-should-i-send-a-question-or-a-result"></a>

## Questions, evaluation reports and public examples

- Use [Discussions](https://github.com/MohitKumarRostock/CertHead/discussions) for questions, proposed uses and public examples.
- Use the [issue chooser](https://github.com/MohitKumarRostock/CertHead/issues/new/choose) for installation problems, feature requests and approved evaluation summaries. Everyone can read public issues.
- The [v2.2.0 study guide](docs/evaluate.md) covers decisions to request a missing record from a second source. For the v2.1.0 prediction study, use the [external validation protocol](docs/validation.md) and the [instructions for registering results](validation/README.md). Account for every planned attempt. A successful test can require the service to withhold a prediction, for example after authorization expires.
- For notebooks, use public or synthetic data and specify the exact package version. Run the cells in order from a clean kernel, then clear the outputs before submission. Exclude private diagnostics, privacy ledgers and raw records.

<a id="reproducible-installation"></a>

<a id="how-can-i-run-the-software-tests"></a>

## Software tests and reproducible installation

The following commands create a separate environment, install the local package, run the tests and exercise the examples. Run them from the repository root with Python 3.10 or later. The verification command checks the historical results included in the installed package.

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

In Windows PowerShell, use `.venv\Scripts\Activate.ps1` to activate the environment. For changes to packaging, examples or file locations, test both the editable source installation and the distributed package. The [distribution and verification guide](RELEASE.md) identifies the published files.

The continuous integration workflow runs tests with Python 3.10, 3.12 and 3.13. The packaging job checks the citation metadata and builds the website and Python distributions. It then installs the wheel, the ready-to-install Python package, and verifies it outside the source directory. Record the Python version and platform used for local tests.

<a id="evidence-for-a-contribution"></a>

<a id="what-should-a-reviewer-be-able-to-check"></a>

## Evidence for scientific and technical review

| Change | Evidence to include with the review |
|---|---|
| Calculation or privacy mechanism | State the affected claim, assumptions and bounds. Include an example that a reader can solve by hand, a test at the decision threshold and an independent calculation. |
| Authorization, scheduling or inference | Show when a prediction is permitted and when it must be withheld. Where relevant, test clients with expired authorization, interrupted evaluations and duplicate identifiers. |
| Verifier or packaging | Reproduce the [model selection decisions](docs/verification.md) from the wind power simulation using an installed wheel outside the source tree. Check that altered evidence is rejected. |
| Tutorial or documentation | Run each documented command. Inspect the local site on wide and narrow screens. Check the printed guide if it includes the page. |

Use synthetic records, temporary directories and isolated test ledgers. For exact arithmetic, include a test with fixed inputs and a known result. Retain all attempts, including inconclusive outcomes from randomized procedures. Never reuse protected data to obtain a favorable result.

<a id="preserve-the-scientific-record"></a>

<a id="which-study-records-need-to-stay-intact"></a>

## Integrity of the scientific record

The wind study identifies its source files, lists of records, model choices and released statistics. A change to any of these inputs can prevent verification. Preserve the study configuration and evidence identifier. If a calculation requires modification, propose a separately versioned implementation. Investigate any checksum mismatch before accepting a different checksum.

Explain whether the contribution implements the [scientific framework](docs/foundations.md), extends a result or modifies an operating control. Cite the applicable theorem or source commit. Describe how any change in assumptions affects the guarantees. Credit software authorship separately from research citations.

<a id="documentation-builds"></a>

<a id="how-can-i-preview-the-guides"></a>

## Website and printable manual

Use Python 3.12 for documentation and release tools. A dedicated environment keeps their dependencies separate from those required to run CertHead.

```sh
python -m pip install -r requirements-docs.txt
python -m mkdocs build --strict
python -m mkdocs serve
```

Stop the local preview with Ctrl+C before rebuilding. To reproduce the printable manual for version 2.1.0, use a separate checkout of [the v2.1.0 tag](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0). In that checkout, install the packages in `requirements-manual.txt` in an environment compatible with WeasyPrint.

```sh
python -m pip install -r requirements-manual.txt
python tools/manual.py --out dist/manual
```

The printable manual requires the system libraries used by WeasyPrint, including Pango. Install Lato and DejaVu Sans Mono locally to reproduce the reference pagination. Check diagrams, tables, code blocks and page breaks in the rendered files. Exclude generated files from the pull request.

<a id="scientific-and-technical-review"></a>

<a id="what-belongs-in-a-pull-request"></a>

## Pull request contents

Describe how the proposed change affects users. List the files involved, commands used for testing and assumptions that remain untested. Record the source and redistribution terms for test files in the [asset inventory](THIRD_PARTY.md). Contribute only material you have authority to share under the applicable terms.

Review the complete set of changes and the file list. Exclude credentials, raw data, private ledgers, identity mappings, prediction logs and live URLs. Report suspected privacy or authorization failures through the [private reporting procedure](SECURITY.md).
