# CertHead 2.1.0 validation kit

[Evaluation protocol](https://mohitkumarrostock.github.io/CertHead/validation.html) · [Report template](REPORT_TEMPLATE.md) · [Public results](https://mohitkumarrostock.github.io/CertHead/dashboard.html) · [Submission form](https://certhead-evaluation.coyswordfish5.chatgpt.site/)

An evaluator can reproduce a selection decision, derive a risk bound independently or observe how a model behaves during a trial. Each question requires different evidence. This kit assesses **fixed-encoder prediction in v2.1.0**. The [joint assessment in v2.2.0](https://mohitkumarrostock.github.io/CertHead/joint.html) examines a fixed intervention and its disclosure to a specified recipient.

<a id="take-part-in-phase-2"></a>

## Choose an evaluation

For an independent calculation, begin with the [worksheet](INDEPENDENT_REVIEW.md). The source code, protocol and dashboard contain reference results. Save both calculations in V3 before consulting them.

| Question | Evidence | Procedure |
|---|---|---|
| Does the software reproduce the published model choices and reject altered evidence? | Verified installation, decision history and response to a changed report count | [V1, V2 and V4](START_HERE.md) |
| Can an evaluator derive the minimum prediction risk and the probability ratios for randomized messages? | Independent derivation using exact fractions | [V3](INDEPENDENT_REVIEW.md) |
| How does the system account for privacy loss? | Mathematical argument and ledger tests | [V5](INDEPENDENT_REVIEW.md#v5--privacy-accounting-worksheet) |
| When must the service withhold predictions? | Tests of screening, review workload, expiry and suspension | [V6 and V7](https://mohitkumarrostock.github.io/CertHead/validation.html#v6-withhold-when-evidence-is-insufficient) |
| Does the implementation follow a registered plan on another task? | Prespecified criteria and a record of every decision | [V8 application plan](APPLICATION_PLAN.md) and [shadow trial guide](SHADOW_TRIAL.md) |

Each report identifies the software distribution, its version and file hash. The kit identifier describes the evaluation materials. Kits can differ even when they test the same software. For repository files and [notebooks](../notebooks), record the source commit.

<a id="phase-4-independent-reproduction"></a>
<a id="phase-4--independent-reproduction"></a>
<a id="reproduce-the-five-wind-study-decisions"></a>

## Reproduce model selection decisions

The historical simulation used wind turbine measurements together with assumed request times, label delays and costs. The published statistics and event log suffice to reconstruct the five decisions. No original turbine records are needed.

[Download the evaluation kit and verify its checksum](https://mohitkumarrostock.github.io/CertHead/reproduce.html). The [installation instructions](START_HERE.md) cover online and offline use. The following command runs in the extracted folder with Python 3.10 or later.

```sh
python -I reproduce.py
```

The program installs the specified package in a temporary environment, checks the decisions and tests the response to an altered copy. A [separate program](inspect_wind.py) opens the package file, or *wheel*, without importing CertHead. It checks 12 candidates against nine requirements over five periods using the published interval endpoints. It then compares the reconstructed decisions with the event log.

Both programs come from the project. They assume the interval endpoints are correct. They cannot establish the origin of the observations, the mathematical validity of the bounds or permission to deploy a model. The [project test records](rehearsal.json) describe two runs of the same kit, one with a PyPI download and one with a saved wheel.

For a console-only evaluation, compare the wheel hash in [benchmark.py](benchmark.py) with the [release record](../RELEASE.md). Copy the script into an empty directory and run `python -I benchmark.py --reproduce` there. The script uses `venv` and access to PyPI. It sends no report.

### Review a reproduction

| Check | Evidence needed for a pass |
|---|---|
| V1 | The installation uses the identified wheel in a clean environment. The package hash and version match the release and the dependency check succeeds. |
| V2 | Verification accepts the original export under the trusted identifier. All five decisions and associated counts match. Each selected model meets all nine requirements. Verification consumes no additional privacy budget and grants no permission to deploy. |
| V4 | Increasing the report count by one in a copy causes the verifier to reject that copy because the contents differ. An unrelated error leaves the result inconclusive. |

The [short report](SHORT_REPORT.md) records all three outcomes, repeated attempts, assistance and any conflicts of interest. A reviewer also checks the explanation for the gap between expiry and the next decision and examines any disagreement between the two programs. A JSON file alone cannot establish the reviewer’s or evaluator’s independence.

## Download and report without GitHub

The [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html) links to the demonstration, archive and [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/). The form sends a summary for review. The [GitHub issue form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) makes the report and account name public immediately. Select one route and share only an approved summary. Keep individual records, identifiers, local JSON files, logs, receipts, credentials and privacy ledgers private. Suspected data disclosures, incorrect certificates and unauthorized predictions require [confidential reporting](../SECURITY.md).

<a id="maintainer-procedure-for-external-reports"></a>
<a id="maintain-the-public-register"></a>

### Review and consent

Listing in the [public register](reports.json) requires separate consent. Without explicit permission for publication, a submission through the report form remains private. With permission, a reviewer checks the summary for sensitive information before any public listing. Publication of the three additional V8 fields requires separate approval.

A reviewer other than the evaluator checks the scope, evidence, registered criteria, assistance and relationship to the project. The reviewer classifies the evaluator as independent, collaborating or undetermined. A verified report can document a failed experiment. Withdrawn reports leave the active totals. Existing public issues and Git history may remain accessible. The [register procedure](https://github.com/MohitKumarRostock/CertHead/blob/c0ffb2e9155989c213944dce355c98214b3642d4/validation/README.md#maintain-the-public-register) specifies how decisions and corrections are recorded.

<a id="review-phase-2-evidence"></a>
<a id="count-reports-toward-the-evaluation-targets"></a>

### Interpretation of the evaluation totals

The [counting rules](https://mohitkumarrostock.github.io/CertHead/dashboard.html#phase-2-counting-rules) apply to [four evaluation targets](https://mohitkumarrostock.github.io/CertHead/participate.html). Duplicate submissions and repeated runs of one evaluation count once. A report may contribute to several targets.

- A complete independent reproduction records a pass or fail for each of V1, V2 and V4. A successful reproduction requires all three to pass.
- An independent review of V3 requires the evaluator’s own derivation. Passing V5 requires both mathematical justification and successful ledger tests.
- A V8 integration test can pass when the software correctly withholds every prediction. The report must explain whether any model met all nine requirements.
- A prospective industrial trial observes actual operations with human control. Historical or simulated observations cannot establish this result.

For qualifying V8 trials, the public fields `application_id` and `encoder_id` identify distinct applications and fixed encoders. The register assigns numbers independently of site identifiers. The field `site_shadow` indicates whether the trial observed an industrial process during operation. If consent or evidence is insufficient, all three fields are omitted. The remaining report can still contribute to the applicable experiment totals.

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

The mathematical check uses exact fractions and the Python standard library. It calculates minimum risk for a finite distribution and checks randomized response for two and three possible outputs. Running the supplied code reproduces the calculation. Independent review requires the evaluator’s own derivation.

To run all three notebooks in separate Jupyter kernels, use Python 3.12, the same wheel and the tools listed below. The installation cells require access to PyPI in a clean environment. The script leaves the notebook files in the repository unchanged.

```sh
python -m pip install nbclient==0.11.0 nbformat==5.11.1 ipykernel==7.4.0
python -I validation/run_notebooks.py
```

The [kit builder](build_kit.py) produces a ZIP file and its checksum with `python -I validation/build_kit.py --out site/downloads`. The command `python -I validation/exercise_kit.py` tests a local build outside the source tree. Both commands run from the repository root. For a published result, the kit identifier in the report must match the archive used for that evaluation.
