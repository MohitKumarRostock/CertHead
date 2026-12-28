# CertHead 2.1.0 validation kit

[Protocol](https://mohitkumarrostock.github.io/CertHead/validation.html) · [Report template](REPORT_TEMPLATE.md) · [Dashboard](https://mohitkumarrostock.github.io/CertHead/dashboard.html) · [Submit an authorized public summary](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml)

The validation kit checks installation, model selection and detection of altered evidence. It uses published statistics and an event log from a simulation with historical wind turbine measurements. Record the source commit for the kit and any [notebooks](../notebooks) you use. Identify the software you tested by package name, version and file hash. Reproducing the results grants no permission to deploy a model.

The [independent review worksheet](INDEPENDENT_REVIEW.md) describes two calculations for experiment V3. Find the minimum prediction risk and compare the probabilities of each possible message across input indices. Save both results before reading the reference results, source code or dashboard.

<a id="phase-4-independent-reproduction"></a>
<a id="phase-4--independent-reproduction"></a>

<a id="reproduce-the-five-wind-study-decisions"></a>

## Reproduce model selection decisions

[Download and extract the evaluation kit](https://mohitkumarrostock.github.io/CertHead/reproduce.html). Run `python -I reproduce.py` in the extracted folder. To build the kit from the repository and test it outside the source tree, run `python -I validation/exercise_kit.py` from the repository root.

The kit also runs a [separate Python program](inspect_wind.py). This program opens the Python package file, called a *wheel*, without importing CertHead. The program uses the published bounds to check each candidate against the nine requirements. It reconstructs the model selection decisions and checks them against the event log. It assumes that the published interval endpoints are correct. The project supplies both programs. An independent mathematical derivation requires a separate calculation.

The [project test records](rehearsal.json) document two runs with the same kit identifier. One used a download from PyPI. The other used a saved wheel. Keep each record associated with the identifier of the kit that produced it.

Keep evaluators’ JSON files outside this directory. The files can be edited locally, so they cannot establish an evaluator’s identity or independence.

### Review a reproduction

1. Confirm the evaluator’s consent to public listing. Ask about prior involvement, assistance and conflicts of interest. Exclude project tests, duplicate submissions and repetitions of the published answer from the count of independent reports.
2. For V1, check the kit identifier or the source commit of the standalone script. Confirm the distribution name, wheel hash, software version reported by the command line, computing environment and installation method.
3. For V2, confirm that the verifier accepted the unaltered export with the published evidence identifier. Check the selected model and all nine requirements in each of the five periods. Compare the decisions and counts with the published results. Confirm that verification consumed no privacy budget and granted no permission to deploy.
4. For V4, confirm that the evaluator increased the report count by one in a copy only. The verifier must reject the copy specifically because its contents differ from the published evidence. An unrelated command error leaves the test inconclusive.
5. Ask the evaluator to explain why the service withheld predictions between authorization expiry and the next decision. The explanation should use the published dates. Investigate any disagreement with the separate Python program. Never request private logs.
6. Record the three outcomes together. Describe the assistance received, repeated attempts and the checks you performed. A JSON file or a demo check-in alone cannot justify a Pass. Reports from the console-only procedure are also eligible.
7. Count only verified independent reports with a Pass or Fail for all three tests toward the five-report target. Report the number of successful reproductions separately. A successful reproduction requires all three tests to pass.

## Download and report without GitHub

The [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html) links to the demonstration, ZIP archive and [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/). To build the ZIP and its checksum, run `python -I validation/build_kit.py --out site/downloads` from the repository root. The kit identifier refers to the files in the ZIP. The software version identifies the package under test.

### Maintainer procedure for external reports

1. Use the site owner account to review submissions in the private evaluation inbox. Treat every entry as unverified. Check for duplicate submissions across the form and GitHub. Never copy the inbox, receipts or private text into the repository.
2. Check for explicit consent to publication. Without consent, keep the entry private and exclude it from the public register. If consent is unclear, the same restrictions apply.
3. With consent, examine the evidence and write a summary containing only the facts needed to evaluate the claim. Remove personal details and the receipt. Exclude trial registration details unless the evaluator has also approved publication of those details. If you cannot remove sensitive information reliably, keep the entry private.
4. After these checks, open a public validation issue on behalf of the evaluator. Identify the source, submission route and date. Classify the relationship of the person who performed the evaluation, regardless of whose account posted the issue.
5. Follow the public register procedure below. The evaluator and reviewer must be different people. Check the declared relationship against the available evidence. Use `Undetermined` if independence remains uncertain. A demo check-in or an internal test cannot establish an external reproduction.

<a id="take-part-in-phase-2"></a>

## Choose an evaluation

[Choose an evaluation](https://mohitkumarrostock.github.io/CertHead/participate.html) that addresses the claim you want to test. For V8, use the [application plan](APPLICATION_PLAN.md) and [shadow evaluation procedure](SHADOW_TRIAL.md).

For the console-only test of V1, V2 and V4, compare the wheel hash in [benchmark.py](benchmark.py) with the [release record](../RELEASE.md). Copy the script to an empty folder. Run `python -I benchmark.py --reproduce` in that folder using Python 3.10 or later with `venv`.

The script installs the specified wheel from PyPI in a temporary environment. It checks the installation and the evidence, then removes the environment. It sends no report. Use the [report template](REPORT_TEMPLATE.md) to record the script’s source commit or hash, operating system, Python version, assistance received and outcome for each test.

## Reproduce the project checks

Use Python 3.10 or later. Run the commands from the repository root. In Windows PowerShell, replace the activation command with `.venv\Scripts\Activate.ps1`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r validation/wheel.txt
python -m pip check
python -I validation/benchmark.py
python -I validation/check_math.py
```

The benchmark uses a temporary directory. It checks the installed command-line program, evidence identifier, five model decisions, 60 candidate reports and 3,461 entries in the event log. It also verifies that the software rejects an altered copy of the evidence. Compare the results with [reference.json](reference.json).

The operating system, Python version and elapsed time can vary. The benchmark measures the time required to start the verification process and complete a single run. It gives no estimate of the time needed for an individual prediction.

The mathematical check uses exact fractions and the Python standard library. It calculates minimum risk for a finite probability distribution and checks the randomized response probabilities for two and three possible outputs. Running the supplied check reproduces the calculation. An independent review requires the evaluator’s own derivation.

To run all three notebooks in separate Jupyter kernels, use Python 3.12, the same wheel and the tools listed below. The installation cells require access to PyPI in a clean environment. The script leaves the notebook files in the repository unchanged.

```sh
python -m pip install nbclient==0.11.0 nbformat==5.11.1 ipykernel==7.4.0
python -I validation/run_notebooks.py
```

## Maintain the public register

1. Review each [validation issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) for sensitive information and explicit consent to public listing. Exclude issues without consent. Keep private details and raw output out of the register. Follow the [private reporting policy](../SECURITY.md) for sensitive findings.
2. The register covers reports from people outside the maintainer team. Classify each contributor’s relationship to the project as `Independent`, `Collaborating` or `Undetermined` after reviewing involvement and assistance. The public issue link provides attribution. Report the author’s own tests separately.
3. Count an issue that covers multiple experiments as one report. Consolidate corrections in the same entry. Use separate issues for different trials if combining them would obscure the individual results.
4. After screening, add the entry to [reports.json](reports.json). Record the positive GitHub issue number, date in YYYY-MM-DD format and contributor relationship. Set `consent` to `true`, `state` to `Submitted` and `review_comment` to `null`.
5. In `outcomes`, map each attempted experiment’s identifier to `Pass`, `Fail`, `Inconclusive` or `Blocked`. Omit experiments that the evaluator did not attempt.
6. A reviewer other than the evaluator checks the procedure, registered criteria, source of the evidence, scope and outcome. Record the decision in a public issue comment without disclosing sensitive information. For `Verified`, `Disputed` and `Withdrawn` reports, set `review_comment` to the numeric identifier of that comment.
7. A verified failure remains a failure. Only verified independent reports count toward the totals for each experiment. If the contributor withdraws consent, remove the entry and regenerate the dashboard. The public issue and Git history remain publicly accessible.
8. Run the commands below. Submit the register and dashboard together for maintainer review. Publish approved documentation from `main` using the manual GitHub Pages workflow. The workflow does not publish issue text automatically.

```sh
python validation/dashboard.py
python validation/dashboard.py --check
python -m unittest discover -s validation -p "test_*.py"
```

The tests use synthetic reports held in memory. The dashboard displays the register generated from `reports.json`. It does not retrieve submissions when a reader opens the page. For the dated project benchmarks, maintain a separate record of the supporting evidence and approval for each reported result.

<a id="review-phase-2-evidence"></a>

## Count reports toward the evaluation targets

Apply the [counting rules](https://mohitkumarrostock.github.io/CertHead/dashboard.html#phase-2-counting-rules) to the [four evaluation targets](https://mohitkumarrostock.github.io/CertHead/participate.html). A verified report can contribute to several targets. Consolidate duplicate reports of one evaluation. Count V3 only when the evaluator derived the result independently. V5 requires a mathematical justification of the privacy accounting and successful tests of the privacy ledger.

A V8 integration test checks whether the system followed the registered plan. For a verified Pass from an independent or collaborating evaluator, examine the dated registration, application, fixed encoder and authorization history. Confirm that the recorded decisions can be reproduced.

If the evaluator also consents to publication of the registration details, include all three fields below in the report. Otherwise omit all three. Remove them if the report ceases to meet the criteria.

| Field | Reviewer action |
|---|---|
| `application_id` | Assign the next positive register number when an application first appears. Reuse it across repeat runs and encoder changes for that application. |
| `encoder_id` | Assign a separate positive register number for each distinct fixed encoder. Reuse it across applications. An encoder retains its number when only the interval thresholds or file names change. |
| `site_shadow` | Set to `true` only for a documented shadow evaluation alongside actual industrial operations with human control. Set to `false` for historical or simulated trials. |

Check existing assignments before adding a report. The numbers identify entries only within the public register. Never copy or derive them from site codes, device identifiers, hashes or private records.

If the evidence is insufficient to distinguish applications or encoders, or to verify site participation safely, omit all three fields. Reports without these fields can still count toward the applicable experiment totals.
