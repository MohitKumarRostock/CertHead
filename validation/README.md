<a id="certhead-210-validation-kit"></a>

<a id="how-to-evaluate-predictions-with-certhead-210"></a>

# Evaluation of prediction models with CertHead 2.1.0

[Evaluation protocol](https://mohitkumarrostock.github.io/CertHead/validation.html) · [Report template](REPORT_TEMPLATE.md) · [Public results](https://mohitkumarrostock.github.io/CertHead/dashboard.html) · [Submission form](https://certhead-evaluation.coyswordfish5.chatgpt.site/)

**CertHead · Joint privacy and risk certification for trustworthy AI**

A prediction service needs evidence that a model meets the requirements for use and that its authorization remains valid when a request arrives. This kit allows reviewers to reconstruct the choice of model, assess how much a prediction message can reveal about an input and determine when the service must withhold a prediction.

In the v2.1.0 study, an **encoder** converts each input into numerical features. The encoder remains fixed while the prediction model learns from those features. The [v2.2.0 assessment](https://mohitkumarrostock.github.io/CertHead/joint.html) examines a separate decision. If a service requests evidence from a second source, the assessment considers both the effect on failures and what the recipient may infer from the request.

<a id="take-part-in-phase-2"></a>

<a id="choose-an-evaluation"></a>

<a id="which-question-do-you-want-to-answer"></a>

## Evaluation questions and supporting materials

For an independent calculation, the [worksheet](INDEPENDENT_REVIEW.md) is the starting point. Both V3 calculations must be recorded before consulting the source code, protocol or dashboard, which contain reference answers.

| Question | Evidence | Procedure |
|---|---|---|
| Can the software reproduce the model choices and detect altered evidence? | A checked installation, the sequence of decisions and the response to changing a count | [V1, V2 and V4](START_HERE.md) |
| What is the smallest prediction error allowed by the model family? How much can changing one input alter the chances of each message? | An independent derivation using exact fractions | [V3](INDEPENDENT_REVIEW.md) |
| How does the software account for privacy loss? | Mathematical reasoning and tests of the database that records privacy charges | [V5](INDEPENDENT_REVIEW.md#v5--privacy-accounting-worksheet) |
| When must the service withhold predictions? | Tests of the decision to train, limits on review workload, expiry and suspension | [V6 and V7](https://mohitkumarrostock.github.io/CertHead/validation.html#v6-withhold-when-evidence-is-insufficient) |
| Does the software follow an agreed plan in another application? | Criteria chosen before the trial and a record of each decision | [V8 application plan](APPLICATION_PLAN.md) and [site study guide](SHADOW_TRIAL.md) |

A reproducible report identifies the software distribution, version and file checksum. It records the kit identifier separately because different kits can test the same software. For files and [notebooks](../notebooks) from the repository, the Git commit identifies the exact version used.

<a id="phase-4-independent-reproduction"></a>
<a id="phase-4--independent-reproduction"></a>
<a id="reproduce-the-five-wind-study-decisions"></a>

<a id="reproduce-model-selection-decisions"></a>

<a id="can-the-software-reproduce-the-five-model-choices"></a>

## Reproduction of five model selection decisions

The study simulated a prediction service using historical wind measurements. Request times, delays in receiving measurements and the costs of errors and reviews were assumptions. Reviewers can reconstruct the decisions from the published statistics and event log without access to the original measurements.

The [evaluation kit and checksum](https://mohitkumarrostock.github.io/CertHead/reproduce.html) identify the files for the study. The [installation instructions](START_HERE.md) cover online and offline use. The following command runs in the extracted folder with Python 3.10 or later.

```sh
python -I reproduce.py
```

The program installs the specified package in a temporary environment. It checks the decisions and tests the response to an altered copy of the evidence. A [separate program](inspect_wind.py) reads the package file, called a *wheel*, without importing CertHead. It checks 12 candidate models against nine requirements in each of five periods. It then compares the reconstructed decisions with the event log.

The project supplies both programs. They use the published lower and upper bounds without deriving them. Reproduction cannot establish the origin of the observations, prove the bounds or authorize deployment. The [project test records](rehearsal.json) describe two runs of the same kit, one with a PyPI download and one with a saved wheel.

For a console-only evaluation, compare the wheel hash in [benchmark.py](benchmark.py) with the [release record](../RELEASE.md). Copy the script into an empty directory and run `python -I benchmark.py --reproduce` there. The script uses `venv` and access to PyPI. It sends no report.

<a id="review-a-reproduction"></a>

<a id="what-counts-as-a-successful-reproduction"></a>

### Criteria for successful reproduction

| Check | Evidence needed for a pass |
|---|---|
| V1 | The installation uses the identified wheel in a clean environment. The package hash and version match the release and the dependency check succeeds. |
| V2 | Verification accepts the original export under the trusted identifier. All five decisions and associated counts match. Each selected model meets all nine requirements. Verification consumes no additional privacy budget and grants no permission to deploy. |
| V4 | Increasing the report count by one in a copy causes the verifier to reject that copy because the contents differ. An unrelated error leaves the result inconclusive. |

The [short report](SHORT_REPORT.md) covers the three outcomes, repeated attempts, assistance and conflicts of interest. The reviewer examines why the service withheld predictions between the expiry of authorization and the next decision, as well as any disagreement between the programs. The JSON output alone cannot establish the independence of the evaluator or reviewer.

<a id="download-and-report-without-github"></a>

<a id="how-to-share-a-result-with-or-without-github"></a>

## Submission of an evaluation report

The [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluation.html) links to the demonstration, archive and [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/). The form sends a summary for review. A [GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) publishes the report and account name immediately. Each evaluation needs only one submission.

Only an approved summary may be shared. Individual records, identifiers, local JSON files, logs, receipts, credentials and privacy databases must remain private. Suspected disclosures, incorrect certificates and unauthorized predictions require [confidential reporting](../SECURITY.md).

<a id="maintainer-procedure-for-external-reports"></a>
<a id="maintain-the-public-register"></a>

<a id="review-and-consent"></a>

<a id="who-reviews-the-evidence-and-what-becomes-public"></a>

### Review of the evidence and consent to publication

A submission through the report form stays private without explicit permission to publish. Listing in the [public register](reports.json) requires separate consent and a check for sensitive information. The three additional V8 fields require further approval.

A person other than the evaluator reviews the evidence, scope, registered criteria, assistance and relationship to the project. The reviewer classifies the evaluator as independent, collaborating or undetermined. Verification concerns the accuracy of the report, so a verified report can document an unsuccessful experiment.

Withdrawn reports leave the active totals. Public issues and Git history may remain accessible. The [register procedure](https://github.com/MohitKumarRostock/CertHead/blob/c0ffb2e9155989c213944dce355c98214b3642d4/validation/README.md#maintain-the-public-register) explains how decisions and corrections are recorded.

<a id="review-phase-2-evidence"></a>
<a id="count-reports-toward-the-evaluation-targets"></a>

<a id="interpretation-of-the-evaluation-totals"></a>

<a id="how-are-independent-evaluations-counted"></a>

### Criteria for counting independent evaluations

The [counting rules](https://mohitkumarrostock.github.io/CertHead/dashboard.html#phase-2-counting-rules) apply to [four evaluation targets](https://mohitkumarrostock.github.io/CertHead/participate.html). Duplicate submissions and repeated runs of one evaluation count once. A report may contribute to several targets.

- A complete independent reproduction records a pass or fail for each of V1, V2 and V4. A successful reproduction requires all three to pass.
- An independent review of V3 requires the evaluator’s own derivation. Passing V5 requires both mathematical justification and successful ledger tests.
- A V8 integration test can pass even if the software correctly withholds every prediction. The report must explain whether a model met all nine requirements.
- A prospective industrial trial observes a real process as it runs, with people retaining control. Historical data and simulations cannot establish that this trial took place.

For qualifying V8 trials, `application_id` and `encoder_id` distinguish applications and encoders. The register assigns these numbers independently of site identifiers. The field `site_shadow` records whether the trial observed an industrial process during operation. If consent or evidence is insufficient, the register omits all three fields. The rest of the report can still count towards relevant experiments.

<a id="reproduce-the-project-checks"></a>

<a id="how-to-repeat-the-projects-software-checks"></a>

## Reproduction of the project’s software tests

These commands run from the repository root with Python 3.10 or later. In Windows PowerShell, the activation command is `.venv\Scripts\Activate.ps1`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r validation/wheel.txt
python -m pip check
python -I validation/benchmark.py
python -I validation/check_math.py
```

The benchmark runs in a temporary directory. It checks the installed command, the evidence identifier, five decisions, 60 candidate reports and 3,461 log entries. It also checks that the verifier rejects altered evidence. The expected results appear in [reference.json](reference.json).

Elapsed time includes startup and a complete verification. It can vary with the operating system and Python version. It does not measure the time needed for a single prediction.

The mathematical check uses exact fractions and the Python standard library. It finds the minimum prediction risk for a finite set of possible outcomes. It also checks how the device randomizes messages for two or three possible outputs. Running the supplied code reproduces the calculation. Independent review requires the evaluator’s own derivation.

The three notebooks run in separate Jupyter sessions using Python 3.12, the same wheel and the tools below. Installation in a clean environment requires access to PyPI. The script leaves the repository’s notebooks unchanged.

```sh
python -m pip install nbclient==0.11.0 nbformat==5.11.1 ipykernel==7.4.0
python -I validation/run_notebooks.py
```

The [kit builder](build_kit.py) produces a ZIP file and its checksum with `python -I validation/build_kit.py --out site/downloads`. The command `python -I validation/exercise_kit.py` tests a local build outside the source tree. Both commands run from the repository root. For a published result, the kit identifier in the report must match the archive used for that evaluation.
