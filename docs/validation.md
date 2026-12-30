# External validation protocol

**CertHead 2.1.0** · [Reproduce model selection decisions](reproduce.md) · [Other evaluations](participate.md) · [Independent calculation and privacy worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

**The protocol includes reference results.** Reviewers conducting experiment V3 should record both independent calculations using the [V3 worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) before reading further.

The eight experiments assess fixed-encoder prediction in v2.1.0. Each tests a separate claim. The [evaluation template](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/REPORT_TEMPLATE.md) accepts any subset, including unsuccessful attempts. The [v2.2.0 assessment of intervention](joint.md) requires its own test of dependence assumptions and information available to the recipient.

| Evaluation | Experiments | Question |
|---|---|---|
| Software reproduction | V1, V2, V4 | Does the software install, reconstruct the historical decisions and detect a change to the results? |
| Method review | V3, V5 | Can an evaluator derive the numerical results independently and verify the privacy accounting under the stated assumptions? |
| Operational checks | V6, V7 | Does the service withhold predictions when evidence is insufficient or authorization changes? |
| Application trial | V8 | Does the software follow a prespecified evaluation plan for a different task? |

A test plan specifies the claim, success criteria and number of attempts. It records the evaluator’s relationship to the project and any assistance received. Reproduction requires the exact [software release](https://doi.org/10.5281/zenodo.25585259) and the source commit or file hash for the instructions and notebooks used.

The report should account for every planned attempt. Repeated releases of statistics from protected records require separate privacy accounting. A study must retain unfavorable results and cannot repeat a release simply to obtain a more favorable one.

The expected response depends on the claim. For example, withholding a prediction after authorization expires meets the requirement under test.

| Experiment outcome | Meaning |
|---|---|
| **Pass** | All stated conditions hold. |
| **Fail** | A result contradicts a tested condition. |
| **Inconclusive** | The available evidence cannot settle the question. |
| **Blocked** | A missing prerequisite prevented the experiment. |
| **Not run** | The experiment was outside the planned scope. |

## V1 · Install from a clean environment

The installation test uses Python 3.10 or later in an empty directory outside any CertHead source tree. The following line gives the contents of `requirements.txt`. Before installation, compare the SHA-256 digest of the package file (the wheel) with the [publication record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md).

```text
certhead-ai==2.1.0 --hash=sha256:f6603785354450a4e7bf313f1a5f2f3f836e662ce86c1ccfa8549db9f7b86d90
```

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r requirements.txt
python -m pip check
python -I -m certhead --version
```

On Windows PowerShell, the activation command is `.venv\Scripts\Activate.ps1`. The package name on PyPI is `certhead-ai`. The Python module is `certhead`.

**Pass** requires a matching hash, consistent dependencies and the version string `CertHead 2.1.0`. Record any assistance needed.

The source commands for V3, V5 and V7 use this environment and the [v2.1.0 source tree](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0) at commit `84dd7233e08665cf83180b860c857557f5608d69`. Supporting notebooks require their own version references.

<a id="v2-reproduce-the-wind-decisions"></a>
<a id="v2--reproduce-the-wind-decisions"></a>
<a id="model-selection-verification"></a>

## V2 · Reproduce model selection decisions

The verifier reconstructs selection and authorization decisions from a simulation with historical wind turbine measurements. The [verification notebook](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb) and the following commands provide two ways to examine the decisions. The commands require an empty output directory. Retain the published evidence identifier independently of the exported file.

```sh
python -m certhead export --out evidence.json
python -m certhead verify --file evidence.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
```

**Pass** requires successful verification with that identifier and agreement with every entry below. Each candidate number identifies a prediction head, a task-specific model fitted to features from a fixed encoder.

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

The check covers the published results of the [historical simulation](wind.md). It cannot validate the original privacy-preserving training procedure, establish the provenance of the sensor measurements or predict future performance.

## V3 · Check the mathematics independently

An independent calculation uses a separate derivation and imports no CertHead code. The reviewer records the method and exact results before consulting the supplied solutions, then documents any discrepancies.

The first calculation concerns a balanced binary tree with eight leaves in a fixed order. The weights of the leaves are `(1,1,2,0,2,0,1,1)`. Their targets in the same order are `(0,0,1,1,0,0,1,1)`. Both zero-weight leaves remain part of the tree.

1. Enumerate every pruning with at most four leaves. A pruning replaces selected subtrees by leaves.
2. A decoder assigns a prediction value to each possible output index. Use all nondecreasing sequences of one to four values from the grid 0, 1/5, …, 1. Values may repeat. Include the additional decoder with the single value 1/2.
3. For a decoder with *k* values, assign one index to each leaf of the pruned tree. Randomized response returns that index with probability 4/(*k* + 3) and each alternative with probability 1/(*k* + 3). The decoder predicts the value at the returned index.
4. For each original leaf, calculate the expected squared error over the randomized outputs for its assigned index. Weight this error by the original leaf weight divided by 8, the total weight. Sum over the original leaves and find the minimum across all permitted prunings, assignments and decoders. A single feasible solution gives only an upper bound on the minimum.

The second calculation concerns randomized response in the historical simulation. For two outputs and then three, the reviewer constructs a matrix with one row per input index and one column per output index. The entry for the selected index receives weight 369 and every other entry receives weight 50. Dividing by the row total gives the conditional output probabilities. Each row must sum to 1. For each output, the reviewer determines the largest ratio of its probabilities under two input indices.

**Pass** requires an exact minimum of **4/25** with at most four leaves, row sums of 1 and a maximum likelihood ratio of **369/50**. Compare your results with `python -m examples.finite_law` and the [standalone reference check](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/check_math.py). Running supplied code alone counts as reproduction. An independent result requires your own derivation.

## V4 · Reject altered evidence

This test distinguishes rejection of altered evidence from other causes of verification failure. After V2 succeeds, the following code increases the report count by one in a separate file and preserves the original export.

```python
import json
from pathlib import Path

data = json.loads(Path("evidence.json").read_text())
data["summary"]["reports"] += 1
with Path("changed.json").open("x") as f:
    json.dump(data, f)
```

Run the verifier from the same directory.

```sh
python -m certhead verify --file changed.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
```

**Pass** requires the original file to verify and the altered copy to return a nonzero exit code **because of the evidence mismatch**. A missing file or dependency leaves the question unresolved.

## V5 · Review privacy accounting

The [privacy ledger](privacy.md) records privacy expenditure. First, compare the implementation of the [privacy mechanisms](certificates.md) with their mathematical assumptions. For screening, training and evaluation, specify which record can be replaced, how much that replacement can change the released statistics and how the software chooses the noise scale.

Confirm that screening, training and evaluation use disjoint datasets. Check that the encoder and preprocessing were fixed independently of the protected records. Identify what the device transmits in one randomized message. Verify that the same input identifier cannot be used to generate a second response. If a step fails after the ledger reserves a privacy charge, the ledger must retain that charge.

The second part runs the accounting tests on synthetic data.

```sh
python -m unittest discover -v -s tests -p "test_ledger.py"
```

**Pass** requires a mathematical justification of the privacy accounting and successful tests.

For pure differential privacy, a permitted change can increase the probability of any observable event by at most a factor exp(ε). The additive allowance δ is zero. Central privacy covers replacement of one record at a fixed position in one of the disjoint screening, training or evaluation sets (ε ≤ 1). Local privacy compares two admissible inputs under the same fixed model for a single authorized randomized message (ε ≤ 2).

Report any assumptions about the site that remain unverified. Multiple records linked to one person or machine and reuse of records across datasets require separate analysis. Software tests and samples of randomized outputs cannot establish differential privacy on their own.

## V6 · Withhold when evidence is insufficient

This experiment uses only synthetic data from the [bearing tutorial](tutorial.md) or [privacy-preserving classification notebook](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb). It tests two reasons for withholding predictions.

- **Insufficient screening evidence.** Specify a small run with `N = 50` in advance. Inspect the screening result and count calls to the function that reads training data. If screening stops the procedure, the function must remain unused and the service must issue no prediction.
- **Excessive expected workload.** In a separate run, restore the original sample size and limit the expected review fraction to 10%. The software must exclude a candidate from selection if it cannot establish that the candidate meets this limit.

A pass requires both the specified condition and the correct response. If screening stops, for example, the training reader must receive zero calls. When random variation prevents the condition from occurring, the result is **Inconclusive**. Every attempt belongs in the report.

## V7 · Check expiry, suspension and recertification

Use the [monitoring notebook](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) and the synthetic tests in the tagged source.

```sh
python -m unittest discover -v -s tests -p "test_v191_clock.py"
python -m examples.renewal19_demo
```

Check the [authorization rules](operations.md) at expiry, during suspension and after the next evaluation. A **Pass** requires all clock tests to succeed. The service must withhold predictions whenever authorization has expired or the model is suspended. Predictions may resume only after a model meets all nine requirements on a subsequent evaluation set and the service verifies the current authorization identifier.

If the experiment never reaches a particular state, record **Inconclusive** for the corresponding test. The clock tests use simulated time and fixed noise values to isolate the decision logic. They cannot establish whether a site’s clock is trustworthy or whether the privacy mechanism samples noise correctly.

<a id="v8-register-a-new-application"></a>
<a id="v8--register-a-new-application"></a>

## V8 · Register an application trial

The [application plan](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md) defines the task and test criteria. A prospective evaluation at a site also requires the [shadow trial guide](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/SHADOW_TRIAL.md). The evaluator and site owner must retain a dated plan before accessing protected records. The [integration guide](own-data.md) explains how to configure the model.

- **Task and model.** Specify a binary classification or bounded regression task. Record the fixed encoder, preprocessing steps, target range, selected feature, interval boundaries, reference model and family of candidates. State all nine requirements.
- **Privacy and data.** Define the unit protected by differential privacy. Assign records to prespecified disjoint datasets and describe how the ledger will record each expenditure. Use the privacy budgets in V5.
- **Schedule.** Specify the sample sizes and the number of evaluation periods, from one to five. Record when labels should arrive, how the team will handle missing labels and when authorization expires.
- **Evaluation.** Define the primary comparison, decision rule, costs, review capacity and stopping rule. If the reference model lacks a privacy guarantee, establish permission to use its data source and the model and to release the results.
- **Operations.** State which event times and outcomes were recorded in the past, which are simulated and which the site will observe during the trial. Assign an operator to handle cases when the model withholds a prediction. In a shadow evaluation, the trial predictions cannot influence equipment control or operating decisions.

Save the plan and event identifiers separately from the exported history. Reconstruct the decisions with [the renewal verifier](verification.md). For every eligible evaluation set, report the number of candidates, results for all nine requirements, expected cost and expected demand for review. Include the denominator and uncertainty bounds for each rate. Report withheld predictions, computation time and deviations from the plan. Disclose only information approved for release.

The integration test passes only if the system followed the registered plan, the recorded decisions can be reproduced and every action was authorized. Report separately whether any candidate met all nine requirements on each evaluation set.

Under the specified protocol, the seven performance bounds hold simultaneously with probability at least 96% over the noise added to the screening and evaluation statistics. The screening and evaluation records are fixed. This probability concerns the simultaneous validity of the bounds. Estimating accuracy on future inputs requires separate evidence.

## Submit and review

Complete the [report template](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/REPORT_TEMPLATE.md) locally. The [account-free report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) sends a summary for maintainer review. The [public GitHub form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) is suitable only for authorized, non-sensitive summaries. Report suspected privacy violations, integrity failures or unauthorized predictions through the [private reporting route](https://github.com/MohitKumarRostock/CertHead/security/policy).

The [dashboard](dashboard.md) distinguishes four report states. **Submitted** means the report awaits review. **Verified** means a second person checked the scope, the contributor’s relationship to the project, the evidence and the outcome. Verification may confirm a failed experiment. **Disputed** indicates an unresolved discrepancy. **Withdrawn** removes the report from active counts. A correction should identify the previous report. The [community guide](community.md) describes other contributions.
