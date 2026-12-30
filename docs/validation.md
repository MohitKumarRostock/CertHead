<a id="external-validation-protocol"></a>

<a id="how-can-an-outside-team-test-certhead-210"></a>

# Independent evaluation of prediction and privacy in CertHead 2.1.0

**Independent mathematical review.** Experiment V3 requires a derivation before access to the reference results on this page. Reviewers should complete the [worksheet without solutions](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) and record their calculations before reading further.

A model can meet the accuracy requirement on a specified set of records and later lose authorization to predict. The eight experiments below assess the evidence for model selection, protection of individual records and conditions for continued use. In CertHead v2.1.0, a fixed **encoder** converts each input into numerical features. The prediction model learns from those features.

[Reproduce the model choices](reproduce.md) · [Other evaluations](participate.md) · [V3 worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

| Scope | Experiments | Objective |
|---|---|---|
| Software | V1, V2, V4 | Verify installation, reproduce the historical decisions and test whether the verifier detects an altered result. |
| Mathematics and privacy | V3, V5 | Derive the numerical results independently and justify the privacy limits. |
| Conditions for withholding predictions | V6, V7 | Check whether the service withholds predictions when evidence is insufficient or authorization changes. |
| A new application | V8 | Determine whether the software follows the agreed plan for the new task. |

The [evaluation template](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/REPORT_TEMPLATE.md) covers any subset of these experiments, including unsuccessful attempts. The [v2.2.0 assessment of a rule for requesting evidence from a second source](joint.md) requires separate analysis of how often errors and missing answers can coincide and what the recipient can observe.

**Study design.** Before testing, the evaluator records the claim, success criteria, number of attempts, connection to the project and any planned assistance. Reproduction requires the exact [software release](https://doi.org/10.5281/zenodo.25585259). A source commit or file checksum identifies the instructions and notebooks used.

**Reporting.** The report accounts for each planned attempt, including unfavorable results. Each new release of protected statistics requires assessment of the additional privacy loss. Repeated releases in search of a better result could invalidate the guarantees.

The expected outcome depends on the claim under examination. For example, after authorization expires, a successful test requires the software to withhold predictions.

| Outcome | Meaning |
|---|---|
| **Pass** | All stated conditions hold. |
| **Fail** | A result contradicts a tested condition. |
| **Inconclusive** | The evidence cannot settle the question. |
| **Blocked** | A missing prerequisite prevented the experiment. |
| **Not run** | The planned study excluded the experiment. |

<a id="v1-install-from-a-clean-environment"></a>

<a id="v1-does-the-published-package-install-correctly"></a>

## V1 · Installation of the published package

A clean installation reduces the possibility of interference from earlier versions. This test uses Python 3.10 or later in an empty directory outside the CertHead source tree. Create a file named `requirements.txt` containing the line below. The version and SHA-256 checksum identify the installation package, called a *wheel*. Compare the checksum with the [publication record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md).

```text
certhead-ai==2.1.0 --hash=sha256:f6603785354450a4e7bf313f1a5f2f3f836e662ce86c1ccfa8549db9f7b86d90
```

The commands create a separate Python environment, check the wheel against the specified digest during installation and report the version.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r requirements.txt
python -m pip check
python -I -m certhead --version
```

On Windows PowerShell, the activation command is `.venv\Scripts\Activate.ps1`. The PyPI name is `certhead-ai`. The Python module is `certhead`.

**Pass** requires a matching checksum, consistent dependencies and the version string `CertHead 2.1.0`. Record any assistance received during installation.

The source commands for V3, V5 and V7 require this environment and the [v2.1.0 source tree](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0) at commit `84dd7233e08665cf83180b860c857557f5608d69`. Record the version of each supporting notebook separately.

<a id="v2-reproduce-the-wind-decisions"></a>
<a id="v2--reproduce-the-wind-decisions"></a>
<a id="model-selection-verification"></a>

<a id="v2-reproduce-model-selection-decisions"></a>

<a id="v2-can-the-software-reproduce-the-five-model-choices"></a>

## V2 · Reproduction of five model choices

A simulation using historical wind turbine measurements recorded the selected model and the periods in which the service could issue predictions. The [verification notebook](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb) and the commands below provide two ways to reconstruct those decisions.

Run the commands with an empty output directory. Retain the expected evidence identifier from a separate published record so that verification has a reference independent of the exported file.

```sh
python -m certhead export --out evidence.json
python -m certhead verify --file evidence.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
```

**Pass** requires successful verification with that identifier and agreement with every entry below. Each candidate number identifies a *prediction head*, the model fitted to features from the fixed encoder.

| Field in the verification output | Expected value |
|---|---|
| `verified` | `true` |
| `deployable` | `false` |
| Additional privacy expenditure (`replay_privacy_spend`) | 0 |
| Evaluation records (`assessed`) | 258,392 |
| Candidate evaluation reports (`reports`) | 60 |
| Entries in the event log (`journal_entries`) | 3,461 |
| Decision sequence in `history` | CERTIFY → RENEW → REPLACE → RENEW → RENEW |
| Selected prediction heads in `history` | 6, 6, 0, 0, 0 |
| Requirements met in each period (`passed`) | `[9, 9, 9, 9, 9]` |
| Predictions issued (`served`) | 1,525 |
| Predictions matched to measured power values (`joined`) | 1,525 |
| Predictions withheld after expiry (`expired`) | 36 |

The combination `verified=true` and `deployable=false` means that the verifier reproduced the decisions in the [historical simulation](wind.md) and granted no authorization for new predictions. Reproduction cannot validate the original private training procedure, establish the origin of the measurements or determine future performance.

<a id="v3-check-the-mathematics-independently"></a>

<a id="v3-what-results-follow-from-the-mathematics-alone"></a>

## V3 · Independent calculation of prediction error and disclosure

The first calculation establishes the minimum expected prediction error. The second quantifies what a randomized message can reveal about its input. The reviewer derives both results without importing CertHead code, records the method and exact values before consulting the supplied solutions, and documents any differences.

**Minimum expected squared error.** The objective is to find the smallest expected squared error attainable by a tree with at most four leaves. The initial tree is a balanced binary tree with eight leaves in a fixed order. Their weights are `(1,1,2,0,2,0,1,1)` and their targets in the same order are `(0,0,1,1,0,0,1,1)`. Both zero-weight leaves remain part of the tree.

1. A *pruning* replaces selected subtrees with leaves. The comparison includes every pruning with at most four leaves.
2. A *decoder* lists the predictions associated with the possible output indices. Permitted decoders include every nondecreasing sequence of one to four values from 0, 1/5, …, 1. Values may repeat. The decoder with the single value 1/2 is also permitted.
3. For a decoder with *k* values, each leaf of the pruned tree receives one index. Randomized response returns that index with probability 4/(*k* + 3) and each alternative with probability 1/(*k* + 3). The prediction is the decoder value at the returned index.
4. Each original leaf inherits the index of the pruned leaf that contains it. Its contribution is its expected squared error over randomized outputs times its original weight divided by 8, the total weight. The objective is the sum of these contributions. The minimum ranges over every permitted pruning, index assignment and decoder. One feasible solution alone gives only an upper bound.

**Disclosure through a message.** The second calculation determines how much a change of input can increase the probability of any particular message. The historical simulation uses a different randomized response rule. For two outputs and then three, the reviewer constructs a matrix with one row per input index and one column per output index. The entry matching the input index has weight 369 and every other entry has weight 50.

Dividing each entry by its row total gives the conditional probability of that output for the specified input. Each row must sum to 1. For every output, compare its probabilities under all pairs of inputs and identify the largest ratio.

**Pass** requires an exact minimum of **4/25** with at most four leaves, row sums of 1 and a maximum probability ratio of **369/50**. After recording the derivation, the reviewer can compare it with `python -m examples.finite_law` and the [standalone reference check](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/check_math.py). Running supplied code alone counts as reproduction.

<a id="v4-reject-altered-evidence"></a>

<a id="v4-does-the-verifier-detect-an-altered-report"></a>

## V4 · Detection of altered evidence

To establish that the verifier detects altered evidence, the test must isolate the reason for rejection. After V2 succeeds, the following code increases the report count by one in a separate copy and preserves the original export.

```python
import json
from pathlib import Path

data = json.loads(Path("evidence.json").read_text())
data["summary"]["reports"] += 1
with Path("changed.json").open("x") as f:
    json.dump(data, f)
```

The verifier runs in the same directory with the original expected identifier.

```sh
python -m certhead verify --file changed.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
```

**Pass** requires the original file to verify. The altered copy must return a nonzero exit code **because the evidence differs**. An unrelated error, such as a missing file or dependency, cannot establish that the change was detected.

<a id="v5-review-privacy-accounting"></a>

<a id="v5-does-the-software-account-for-each-privacy-charge"></a>

## V5 · Accounting for privacy loss

Screening, training and evaluation can each release statistics that reveal information about an individual record. The [privacy ledger](privacy.md) records how much of the privacy budget each operation consumes. The reviewer examines the [privacy mechanisms](certificates.md) and the assumptions underlying their limits.

For each stage, the reviewer identifies which record can change, the largest change this can cause in the summaries and the amount of random noise added for protection. The review also establishes whether the sets share any records and whether the study fixed the encoder and preprocessing independently of protected records.

For a new input, the reviewer identifies what the device transmits in one randomized message. The same input identifier must never produce a second response. If a step fails after the ledger reserves a charge, the ledger must retain it. The following command tests the accounting on synthetic data.

```sh
python -m unittest discover -v -s tests -p "test_ledger.py"
```

**Pass** requires a mathematical justification and successful tests. Under pure differential privacy, changing one protected input in a permitted way can increase the probability of any observable event by at most a factor of exp(ε), where ε is the privacy budget. The additive allowance δ is zero.

- **Central privacy** covers replacement of one record at a fixed position in one of the disjoint study sets (ε ≤ 1).
- **Local privacy** compares two admissible inputs under the same fixed model for one authorized randomized message (ε ≤ 2).

The report identifies assumptions that remain unverified at the site. Multiple records about one person or machine and reuse across datasets require separate analysis. Software tests and samples of random messages alone cannot establish differential privacy.

<a id="v6-withhold-when-evidence-is-insufficient"></a>

<a id="v6-will-insufficient-evidence-prevent-a-prediction"></a>

## V6 · Withholding predictions when evidence is insufficient

An evaluation can stop before training or end without a qualifying model after training. The two tests below use synthetic data from the [bearing tutorial](tutorial.md) or [classification notebook](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) to examine the required behavior in each case.

- **Insufficient evidence for training.** Specify a small run with `N = 50` in advance. Record the screening decision and count calls to the function that reads training records. If screening stops the process, the count must be zero and the service must issue no prediction.
- **Excessive review workload.** A separate run uses the original sample size and limits the expected fraction sent for review to 10%. The software must exclude any candidate for which the evidence fails to establish compliance with this limit.

**Pass** requires observation of the specified condition and the correct response. If random variation prevents the condition from arising, the result is **Inconclusive**. Include every attempt in the report.

<a id="v7-check-expiry-suspension-and-recertification"></a>

<a id="v7-when-must-predictions-stop-and-when-may-they-resume"></a>

## V7 · Expiry, suspension and renewed permission

The [monitoring notebook](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) and synthetic tests in the tagged source examine the [authorization rules](operations.md) at expiry, during suspension and after a new evaluation.

```sh
python -m unittest discover -v -s tests -p "test_v191_clock.py"
python -m examples.renewal19_demo
```

**Pass** requires all clock tests to succeed. The service must withhold predictions while permission has expired or the model is suspended. Predictions may resume only after a model meets all nine requirements on a subsequent evaluation set and the service verifies the current authorization identifier.

If the experiment never reaches a specified state, the result for that test is **Inconclusive**. Simulated time and fixed noise values isolate the decision logic. They cannot establish the reliability of a site’s clock or the accuracy of the mechanism that samples noise.

<a id="v8-register-a-new-application"></a>
<a id="v8--register-a-new-application"></a>

<a id="v8-register-an-application-trial"></a>

<a id="v8-does-the-system-follow-a-plan-for-a-new-application"></a>

## V8 · Evaluation in a new application

Before accessing protected records, the evaluator and site owner retain a dated [application plan](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md). The [integration guide](own-data.md) explains the model settings. For a prospective site study, follow the [guide to a supervised trial](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/SHADOW_TRIAL.md). The model runs alongside the existing process. Its predictions cannot control equipment or influence operating decisions.

| Part of the plan | What the study records |
|---|---|
| Task and model | A two-class prediction or a numerical prediction in a bounded range. The plan identifies the fixed encoder, preprocessing, target range, feature, interval boundaries, reference model, candidates and all nine requirements. |
| Privacy and data | The protected unit, disjoint sets of records assigned in advance, the V5 budgets and how the ledger accounts for each expenditure. |
| Schedule | Sample sizes, one to five evaluation periods, expected arrival of true outcomes, the response to missing outcomes and the time when permission expires. |
| Evaluation | The primary comparison, decision rule, costs, review capacity and stopping rule. If the reference model lacks a privacy guarantee, the study needs permission to use its data and the model and to release results. |
| Operations | Which times and outcomes come from past records, which are simulated and which the site will observe. A named operator handles cases when the model withholds a prediction. |

Keep the plan and event identifiers separately from the exported history. Use the [renewal verifier](verification.md) to reconstruct the decisions. For each eligible set, report the number of candidates, results for all nine requirements, expected cost and expected review demand. Give a denominator and uncertainty bounds for each rate. Record withheld predictions, computing time and departures from the plan. Share only approved information.

**Pass** requires adherence to the registered plan, reproducible decisions and authorization for every action. A study can meet these conditions even when every model fails a requirement. The report must therefore say separately whether any model met all nine requirements in each period.

For fixed screening and evaluation records, the seven performance bounds hold simultaneously with probability at least 96% over the noise added to the summaries. This probability quantifies uncertainty due to the added noise. Assessing future accuracy requires separate evidence.

<a id="submit-and-review"></a>

<a id="how-does-a-report-become-part-of-the-public-record"></a>

## Review and publication of results

Keep the [report template](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/REPORT_TEMPLATE.md) local. The [form without a GitHub account](https://certhead-evaluation.coyswordfish5.chatgpt.site/) sends a summary for review. Use the [public GitHub form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) only for authorized, non-sensitive summaries. Report suspected privacy violations, integrity failures or unauthorized predictions through the [private reporting route](https://github.com/MohitKumarRostock/CertHead/security/policy).

The [dashboard](dashboard.md) distinguishes four report states. A **submitted** report awaits review. A **verified** report indicates that a second person checked the scope, the contributor’s connection to the project, the evidence and the stated outcome. Verification may confirm a failed experiment. A **disputed** report contains an unresolved discrepancy. A **withdrawn** report no longer contributes to the active counts. Corrections identify the previous report. The [community guide](community.md) describes other contributions.
