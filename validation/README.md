# CertHead 2.1.0 validation kit

[Protocol](https://mohitkumarrostock.github.io/CertHead/validation.html) · [Report template](REPORT_TEMPLATE.md) · [Dashboard](https://mohitkumarrostock.github.io/CertHead/dashboard.html) · [Submit an authorized public summary](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml)

This directory belongs to the community review of v2.1.0. The kit and [notebooks](../notebooks) postdate the frozen software release. Record both the kit commit and the tested artifact. This kit does not issue deployment permissions.

## Phase 4 · Independent reproduction

[Run the extracted kit](https://mohitkumarrostock.github.io/CertHead/reproduce.html). Its new command `python -I reproduce.py` works inside the extracted folder. To build and exercise that exact path outside a checkout, run `python -I validation/exercise_kit.py` from the repository root. The additional [reader](inspect_wind.py) inspects published endpoints, decisions and journal entries directly in the pinned PyPI wheel without importing CertHead. Both implementations are project tools.

The [project rehearsal](rehearsal.json) pairs the PyPI and saved-wheel attempts with the same kit ID. Keep old records tied to their original revision when the kit changes. Never put evaluator JSON in this directory. Local records are editable and cannot authenticate an evaluator.

### Review a reproduction

1. Follow the consent and register procedures below. Check prior involvement, support and conflicts with the evaluator. A project run, a resubmission or a restatement of the reference answer contributes no new independent evidence.
2. Check the kit ID or earlier script revision, distribution name, wheel hash, CLI version, environment and installation route. Review the original export observation, evidence ID, five heads, decisions, nine checks per selected head, counts, replay spend and absence of deployment authority.
3. Confirm that the changed copy alone raised the report count by one and failed specifically for a content mismatch. Treat a generic command error as unresolved. Ask for a safe explanation of the gap between expiry and new evidence. Investigate any reader disagreement separately. Never request private logs.
4. Record the evaluator’s three outcomes together. Document any assistance, repeated attempts and the scope of your review. Never assign a pass solely from the JSON or a check-in. Count complete independent reports toward the five-report goal and display successful reproductions separately. The original console-only procedure remains valid.

## Download and report without GitHub

The [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html) links the demonstration, ZIP and [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/). Rebuild the ZIP and checksum from this revision with `python -I validation/build_kit.py --out site/downloads`. A kit ID can change without a software release.

### Maintainer procedure for external reports

1. Review new rows of the private evaluation inbox through the site owner account. Treat every entry as unverified. Never export the inbox, receipts or private text to the repository. Keep entries without public consent out of the register. Check for duplicates across both submission routes.
2. With explicit public consent, screen the evidence and prepare a minimal redacted summary. If cleared, open a public validation issue on behalf of the evaluator. Identify the submission route and use the evaluator’s relationship, not the posting account. Keep provenance and date. Exclude personal details and the receipt. Omit trial metadata without both permissions. If consent or redaction is uncertain, keep the entry private.
3. Follow the register procedure below. The person who evaluated the software and the person who reviews the evidence must be different. A declaration alone cannot establish independence. Leave unclear relationships undetermined. Do not infer an external reproduction from a check-in or internal test.

## Take part in Phase 2

[Choose an evaluation](https://mohitkumarrostock.github.io/CertHead/participate.html). For independent work open the [method worksheet](INDEPENDENT_REVIEW.md) first. For V8 use the [application plan](APPLICATION_PLAN.md) and [shadow procedure](SHADOW_TRIAL.md).

For V1, V2 and V4, compare the wheel digest in [benchmark.py](benchmark.py) with the [release record](../RELEASE.md). In an empty folder containing a copy of that script, run `python -I benchmark.py --reproduce` with Python 3.10+ and venv support. This installs the pinned wheel from PyPI into a temporary environment, checks it and the evidence, then removes the environment. No reports are sent. Record the script revision, platform, assistance and separate outcomes using the [report template](REPORT_TEMPLATE.md).

## Reproduce the project checks

Run these commands from the root of a checkout of the community materials using Python 3.10+. On Windows PowerShell use `.venv\Scripts\Activate.ps1` in place of the activation command.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r validation/wheel.txt
python -m pip check
python -I validation/benchmark.py
python -I validation/check_math.py
```

The benchmark checks the installed CLI, pinned evidence ID, five decisions, 60 reports, 3,461 journal entries and refusal of a changed copy. It uses a temporary directory. Compare the results with [reference.json](reference.json). OS, Python and elapsed time can vary. The timing is a single local wall-clock measurement of the verify subprocess including startup. It is not an inference latency measurement. The mathematical script checks a finite law and two channel sizes using rational arithmetic and the Python standard library. Running these project scripts alone cannot establish independent derivation.

To execute all three notebooks from fresh Jupyter kernels use Python 3.12 with the same wheel and the following tools. Execution creates no committed outputs. The install cells require PyPI access in a fresh environment.

```sh
python -m pip install nbclient==0.11.0 nbformat==5.11.1 ipykernel==7.4.0
python -I validation/run_notebooks.py
```

## Maintain the public register

1. Review each [validation issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) for safe content and explicit listing consent. Never copy private details or raw output. Use the [private reporting policy](../SECURITY.md) for sensitive findings. An issue without consent stays off the register.
2. The register is for non-maintainer reports. Classify the relationship as `Independent`, `Collaborating` or `Undetermined` after reviewing involvement and assistance. The link to the public issue carries attribution. Keep author results separate. A multi-check issue counts once. Consolidate corrections in the original entry.
3. Add a row to [reports.json](reports.json) only after screening. Use a positive GitHub issue number, an ISO date, the relationship, `consent` set to true, `state` set to `Submitted`, `review_comment` set to null, and `outcomes` mapping attempted experiment IDs to results. Record Pass, Fail, Inconclusive or Blocked. Omit unattempted checks. Use separate issues for different trials when outcomes cannot be combined without losing meaning.
4. A reviewer other than the evaluator checks steps, registered criteria, provenance, scope, evidence and outcome. Record a non-sensitive determination in a public issue comment. For Verified, Disputed or Withdrawn status, set `review_comment` to its numeric comment ID. A verified failure is retained as a failure. Only reviewed, independent results count toward per-experiment totals. If consent is withdrawn remove the row and regenerate the page. Git history and the public issue remain public.
5. Run the commands below. Review the changes and submit the register and dashboard together for maintainer review. Publish the approved documentation from main with the existing manual Pages workflow. No issue body is published automatically.

```sh
python validation/dashboard.py
python validation/dashboard.py --check
python -m unittest discover -s validation -p "test_*.py"
```

The Python tests contain synthetic in-memory examples for the register. The dashboard reads no submissions at runtime. Record source evidence and approval for any change to the dated project benchmarks separately.

## Review Phase 2 evidence

Use the [counting rules](https://mohitkumarrostock.github.io/CertHead/dashboard.html#phase-2-counting-rules) for the [four targets](https://mohitkumarrostock.github.io/CertHead/participate.html). A verified report can contribute to several targets. Consolidate duplicate reports of one evaluation. Count V3 only when the evaluator derived the result independently. V5 requires a reasoned review as well as ledger checks.

For a verified V8 **integration pass** from an independent or collaborating evaluator, check the dated registration, distinct application and frozen encoder, evidence replay and authorization history. With specific consent for the additional public metadata, include all three fields below in the report row. Otherwise omit all three. Remove these fields if the review no longer qualifies.

| Field | Reviewer action |
|---|---|
| `application_id` | Assign the next positive register number for a new application. Reuse it across repeat runs and encoder changes for that application. |
| `encoder_id` | Assign a separate positive register number for each distinct fixed encoder. Reuse it across applications. Changes to cutpoints or file names alone do not establish a new encoder. |
| `site_shadow` | Set to `true` only for a documented shadow evaluation alongside actual industrial operations with human control. Set to `false` for historical or simulated trials. |

These numbers are local to the public register. Never copy or derive them from site codes, device identifiers, hashes or private records. Check existing assignments before adding a row. If distinctness or site participation cannot be established safely, leave the metadata out. Existing reports without these fields remain valid and count toward the applicable experiment totals.
