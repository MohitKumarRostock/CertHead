<a id="certhead-210-validation-kit"></a>

# How to evaluate predictions with CertHead 2.1.0

[Evaluation protocol](https://mohitkumarrostock.github.io/CertHead/validation.html) · [Report template](REPORT_TEMPLATE.md) · [Public results](https://mohitkumarrostock.github.io/CertHead/dashboard.html) · [Submission form](https://certhead-evaluation.coyswordfish5.chatgpt.site/)

**CertHead · Joint privacy and risk certification for trustworthy AI**

A model can be accurate on earlier records yet have no permission to predict today. This kit helps a reviewer check how CertHead chose a model, what its scores reveal about an input and when the service must withhold a prediction.

The v2.1.0 study uses a fixed **encoder**, a function that extracts features from each input. Training changes the prediction model and leaves the encoder unchanged. The [v2.2.0 assessment](https://mohitkumarrostock.github.io/CertHead/joint.html) considers a separate question. When can a service ask another source for help, given what the recipient may learn?

<a id="take-part-in-phase-2"></a>

<a id="choose-an-evaluation"></a>

## Which question do you want to answer?

For an independent calculation, the [worksheet](INDEPENDENT_REVIEW.md) is the starting point. Both V3 calculations must be recorded before consulting the source code, protocol or dashboard, which contain reference answers.

| Question | Evidence | Procedure |
|---|---|---|
| Can the software reproduce the model choices and detect altered evidence? | A checked installation, the sequence of decisions and the response to changing a count | [V1, V2 and V4](START_HERE.md) |
| What is the smallest prediction error allowed by the model family? How much can changing one input alter the chances of each message? | An independent derivation using exact fractions | [V3](INDEPENDENT_REVIEW.md) |
| How does the software track privacy use? | Mathematical reasoning and tests of the database that records privacy charges | [V5](INDEPENDENT_REVIEW.md#v5--privacy-accounting-worksheet) |
| When must the service withhold predictions? | Tests of the decision to train, limits on review workload, expiry and suspension | [V6 and V7](https://mohitkumarrostock.github.io/CertHead/validation.html#v6-withhold-when-evidence-is-insufficient) |
| Does the software follow an agreed plan in another application? | Criteria chosen before the trial and a record of each decision | [V8 application plan](APPLICATION_PLAN.md) and [site study guide](SHADOW_TRIAL.md) |

A reproducible report identifies the software distribution, version and file checksum. It gives the kit identifier separately because different kits can test the same software. For files and [notebooks](../notebooks) from the repository, the Git commit identifies the exact version used.

<a id="phase-4-independent-reproduction"></a>
<a id="phase-4--independent-reproduction"></a>
<a id="reproduce-the-five-wind-study-decisions"></a>

<a id="reproduce-model-selection-decisions"></a>

## Can the software reproduce the five model choices?

The example uses historical wind measurements. The simulation assumed the timing of requests, delays in receiving measured outcomes and the cost of errors and reviews. The published statistics and event log suffice to reconstruct the decisions without the original measurements.

[Download the evaluation kit and verify its checksum](https://mohitkumarrostock.github.io/CertHead/reproduce.html). The [installation instructions](START_HERE.md) cover online and offline use. The following command runs in the extracted folder with Python 3.10 or later.

```sh
python -I reproduce.py
```

The program installs the specified package in a temporary environment. It checks the decisions and tests the response to an altered copy of the evidence. A [separate program](inspect_wind.py) reads the package file, called a *wheel*, without importing CertHead. It checks 12 candidate models against nine requirements in each of five periods. It then compares the reconstructed decisions with the event log.

Both programs come from the project. They take the published lower and upper bounds as given. They cannot establish the origin of the observations, prove those bounds or authorize deployment. The [project test records](rehearsal.json) describe two runs of the same kit, one with a PyPI download and one with a saved wheel.

For a console-only evaluation, compare the wheel hash in [benchmark.py](benchmark.py) with the [release record](../RELEASE.md). Copy the script into an empty directory and run `python -I benchmark.py --reproduce` there. The script uses `venv` and access to PyPI. It sends no report.

<a id="review-a-reproduction"></a>

### What counts as a successful reproduction?

| Check | Evidence needed for a pass |
|---|---|
| V1 | The installation uses the identified wheel in a clean environment. The package hash and version match the release and the dependency check succeeds. |
| V2 | Verification accepts the original export under the trusted identifier. All five decisions and associated counts match. Each selected model meets all nine requirements. Verification consumes no additional privacy budget and grants no permission to deploy. |
| V4 | Increasing the report count by one in a copy causes the verifier to reject that copy because the contents differ. An unrelated error leaves the result inconclusive. |

The [short report](SHORT_REPORT.md) covers the three outcomes, repeated attempts, assistance and conflicts of interest. A reviewer checks why the service stopped predicting between expiry and the next decision. The review also examines any disagreement between the two programs. A JSON file cannot establish either person’s independence.

<a id="download-and-report-without-github"></a>

## How to share a result with or without GitHub

The [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html) links to the demonstration, archive and [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/). The form sends a summary for review. A [GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) publishes the report and account name immediately. Each evaluation needs only one submission.

Only an approved summary may be shared. Individual records, identifiers, local JSON files, logs, receipts, credentials and privacy databases must remain private. Suspected disclosures, incorrect certificates and unauthorized predictions require [confidential reporting](../SECURITY.md).

<a id="maintainer-procedure-for-external-reports"></a>
<a id="maintain-the-public-register"></a>

<a id="review-and-consent"></a>

### Who reviews the evidence and what becomes public?

A submission through the report form stays private without explicit permission to publish. Listing in the [public register](reports.json) requires separate consent and a check for sensitive information. The three additional V8 fields require further approval.

A person other than the evaluator reviews the evidence, scope, registered criteria, assistance and connection to the project. The reviewer classifies the evaluator as independent, collaborating or undetermined. A verified report can describe a failed experiment.

Withdrawn reports leave the active totals. Public issues and Git history may remain accessible. The [register procedure](https://github.com/MohitKumarRostock/CertHead/blob/c0ffb2e9155989c213944dce355c98214b3642d4/validation/README.md#maintain-the-public-register) explains how decisions and corrections are recorded.

<a id="review-phase-2-evidence"></a>
<a id="count-reports-toward-the-evaluation-targets"></a>

<a id="interpretation-of-the-evaluation-totals"></a>

### How are independent evaluations counted?

The [counting rules](https://mohitkumarrostock.github.io/CertHead/dashboard.html#phase-2-counting-rules) apply to [four evaluation targets](https://mohitkumarrostock.github.io/CertHead/participate.html). Duplicate submissions and repeated runs of one evaluation count once. A report may contribute to several targets.

- A complete independent reproduction records a pass or fail for each of V1, V2 and V4. A successful reproduction requires all three to pass.
- An independent review of V3 requires the evaluator’s own derivation. Passing V5 requires both mathematical justification and successful ledger tests.
- A V8 integration test can pass even if the software correctly withholds every prediction. The report must explain whether a model met all nine requirements.
- A prospective industrial trial observes a real process as it runs, with people retaining control. Historical data and simulations cannot establish that this trial took place.

For qualifying V8 trials, `application_id` and `encoder_id` distinguish applications and encoders. The register assigns these numbers independently of site identifiers. The field `site_shadow` records whether the trial observed an industrial process during operation. If consent or evidence is insufficient, the register omits all three fields. The rest of the report can still count towards relevant experiments.

<a id="reproduce-the-project-checks"></a>

## How to repeat the project’s software checks

Use Python 3.10 or later. Run the commands from the repository root. In Windows PowerShell, replace the activation command with `.venv\Scripts\Activate.ps1`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r validation/wheel.txt
python -m pip check
python -I validation/benchmark.py
python -I validation/check_math.py
```

The benchmark runs in a temporary directory. It checks the installed command, the evidence identifier, five decisions, 60 candidate reports and 3,461 log entries. It also checks that the verifier rejects altered evidence. The expected results appear in [reference.json](reference.json).

Elapsed time may depend on the operating system and Python version. It includes startup and one complete verification. It cannot estimate how long one prediction takes.

The mathematical check uses exact fractions and the Python standard library. It finds the minimum prediction risk for a finite set of possible outcomes. It also checks how the device randomizes messages for two or three possible outputs. Running the supplied code reproduces the calculation. Independent review requires the evaluator’s own derivation.

The three notebooks run in separate Jupyter sessions using Python 3.12, the same wheel and the tools below. Installation in a clean environment requires access to PyPI. The script leaves the repository’s notebooks unchanged.

```sh
python -m pip install nbclient==0.11.0 nbformat==5.11.1 ipykernel==7.4.0
python -I validation/run_notebooks.py
```

The [kit builder](build_kit.py) produces a ZIP file and its checksum with `python -I validation/build_kit.py --out site/downloads`. The command `python -I validation/exercise_kit.py` tests a local build outside the source tree. Both commands run from the repository root. For a published result, the kit identifier in the report must match the archive used for that evaluation.
