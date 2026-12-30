<a id="external-validation-protocol"></a>

<a id="how-can-an-outside-team-test-certhead-210"></a>

# Independent evaluation of prediction and privacy in CertHead 2.1.0

**For an independent mathematical review, the [worksheet without solutions](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) is the starting point.** This page gives reference results. Reviewers who plan to do experiment V3 should record their calculations before reading further.

A model may make accurate predictions on the available records yet still need to stop when permission expires. The eight experiments below examine the evidence for model selection, the protection of individual records and the conditions for continued use. In CertHead v2.1.0, a fixed **encoder** converts each input to numerical features. The prediction model learns from those features.

[Reproduce the model choices](reproduce.md) · [Other evaluations](participate.md) · [V3 worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

| What would you like to check? | Experiments | Question |
|---|---|---|
| Software | V1, V2, V4 | Does the package install, reproduce the historical decisions and detect an altered result? |
| Mathematics and privacy | V3, V5 | Can a reviewer derive the numbers independently and explain the privacy limits? |
| Decisions to stop | V6, V7 | Does the service withhold predictions when evidence is insufficient or permission changes? |
| A different application | V8 | Does the software follow the agreed plan for the new task? |

The [evaluation template](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/REPORT_TEMPLATE.md) covers any subset of these experiments, including unsuccessful attempts. The [v2.2.0 assessment of a decision to seek help](joint.md) requires a separate test of which errors and missing answers can coincide and what the recipient can see.

**Before testing**, the evaluator states the claim, success criteria, number of attempts, connection to the project and planned assistance. Reproduction requires the exact [software release](https://doi.org/10.5281/zenodo.25585259). A source commit or file checksum identifies the instructions and notebooks used.

**After testing**, the report accounts for each planned attempt, including unfavorable results. Each new release of protected statistics requires an assessment of the additional privacy loss. Repeating the release in search of a better result could invalidate the guarantees.

An experiment can pass because the software correctly *withheld* a prediction. The expected response depends on the claim under test.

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

A clean installation helps rule out interference from earlier versions. This test uses Python 3.10 or later in an empty directory outside the CertHead source tree. The file `requirements.txt` contains the line below. It identifies the ready-to-install package, called a *wheel*, by version and SHA-256 checksum. That checksum must agree with the [publication record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md).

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

**Pass** requires a matching checksum, consistent dependencies and the version string `CertHead 2.1.0`. Any help needed belongs in the report.

The source commands for V3, V5 and V7 use this environment and the [v2.1.0 source tree](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0) at commit `84dd7233e08665cf83180b860c857557f5608d69`. Supporting notebooks need their own version references.

<a id="v2-reproduce-the-wind-decisions"></a>
<a id="v2--reproduce-the-wind-decisions"></a>
<a id="model-selection-verification"></a>

<a id="v2-reproduce-model-selection-decisions"></a>

<a id="v2-can-the-software-reproduce-the-five-model-choices"></a>

## V2 · Reproduction of five model choices

The verifier reconstructs which model the service chose and when it could issue predictions. The study used historical wind turbine measurements in a simulation. The [verification notebook](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb) and the commands below provide two ways to inspect the decisions.

The commands require an empty output directory. The expected evidence identifier comes from a separate published record. Retaining it independently prevents the exported file from serving as its own reference.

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

A result of `verified=true` and `deployable=false` is consistent. The verifier reproduced the recorded decisions in the [historical simulation](wind.md). It cannot authorize new predictions, validate the original private training procedure, establish where the measurements came from or predict future performance.

<a id="v3-check-the-mathematics-independently"></a>

<a id="v3-what-results-follow-from-the-mathematics-alone"></a>

## V3 · Independent calculation of prediction error and disclosure

The first calculation concerns accuracy. The second concerns the information a message can reveal. A reviewer derives both results without importing CertHead code, records the method and exact values before consulting the supplied solutions, and then documents any differences.

**First calculation.** How low can expected squared error be when a tree can use at most four leaves? The initial tree is a balanced binary tree with eight leaves in a fixed order. Their weights are `(1,1,2,0,2,0,1,1)`. Their targets in the same order are `(0,0,1,1,0,0,1,1)`. Both zero-weight leaves remain part of the tree.

1. A *pruning* replaces selected subtrees with leaves. The comparison includes every pruning with at most four leaves.
2. A *decoder* lists the predictions associated with the possible output indices. Permitted decoders include every nondecreasing sequence of one to four values from 0, 1/5, …, 1. Values may repeat. The decoder with the single value 1/2 is also permitted.
3. For a decoder with *k* values, each leaf of the pruned tree receives one index. Randomized response returns that index with probability 4/(*k* + 3) and each alternative with probability 1/(*k* + 3). The prediction is the decoder value at the returned index.
4. Each original leaf inherits the index of the pruned leaf that contains it. Its contribution is its expected squared error over randomized outputs times its original weight divided by 8, the total weight. The objective is the sum of these contributions. The minimum ranges over every permitted pruning, index assignment and decoder. One feasible solution alone gives only an upper bound.

**Second calculation.** How much can the input change the probability of a particular message? The historical simulation uses a different randomized response rule. For two outputs and then three, the reviewer constructs a matrix with one row per input index and one column per output index. The entry matching the input index has weight 369 and every other entry has weight 50.

Dividing by the row total gives conditional output probabilities. Each row must sum to 1. For each output the reviewer compares its probabilities under every pair of inputs and finds the largest ratio.

**Pass** requires an exact minimum of **4/25** with at most four leaves, row sums of 1 and a maximum probability ratio of **369/50**. After recording the derivation, the reviewer can compare it with `python -m examples.finite_law` and the [standalone reference check](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/check_math.py). Running supplied code alone counts as reproduction.

<a id="v4-reject-altered-evidence"></a>

<a id="v4-does-the-verifier-detect-an-altered-report"></a>

## V4 · Detection of altered evidence

A rejected file is useful evidence only if the reason for rejection is known. After V2 succeeds, the following code adds one to the report count in a separate copy and preserves the original export.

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

A service may use data to screen a proposed model, train it and evaluate its performance. Each release of protected statistics can reveal something about a record. The [privacy ledger](privacy.md) tracks use of the privacy budget. The review checks the [privacy mechanisms](certificates.md) and the assumptions behind their limits.

For screening, training and evaluation, the review identifies which record can change, the largest change this can cause in the summaries and the amount of random noise added for protection. It checks that the sets share no records and that the encoder and preprocessing were fixed independently of the protected records.

For a new input, the reviewer identifies what the device transmits in one randomized message. The same input identifier must never produce a second response. If a step fails after the ledger reserves a charge, the ledger must retain it. The following command tests the accounting on synthetic data.

```sh
python -m unittest discover -v -s tests -p "test_ledger.py"
```

**Pass** requires both a mathematical justification and successful tests. In pure differential privacy, a permitted change can increase the probability of any observable event by at most a factor exp(ε), where ε is the budget. The additive allowance δ is zero.

- **Central privacy** covers replacement of one record at a fixed position in one of the disjoint study sets (ε ≤ 1).
- **Local privacy** compares two admissible inputs under the same fixed model for one authorized randomized message (ε ≤ 2).

The report identifies assumptions that remain unverified at the site. Multiple records about one person or machine and reuse across datasets require separate analysis. Software tests and samples of random messages alone cannot establish differential privacy.

<a id="v6-withhold-when-evidence-is-insufficient"></a>

<a id="v6-will-insufficient-evidence-prevent-a-prediction"></a>

## V6 · Withholding predictions when evidence is insufficient

Two different outcomes can protect users. The software may leave training records unread, or it may train models and withhold predictions when none qualifies. The test uses synthetic data from the [bearing tutorial](tutorial.md) or [classification notebook](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb).

- **Too little evidence to justify training.** A small run with `N = 50` is specified in advance. The reviewer records the screening decision and counts calls to the function that reads training records. If screening stops the process, this count must be zero and the service must issue no prediction.
- **Too much expected demand for review.** A separate run uses the original sample size and limits the expected fraction sent for review to 10%. The software must exclude any candidate it cannot show to be within this limit.

**Pass** requires both the specified condition and the correct response. If random variation prevents the condition from arising, the result is **Inconclusive**. The report includes every attempt.

<a id="v7-check-expiry-suspension-and-recertification"></a>

<a id="v7-when-must-predictions-stop-and-when-may-they-resume"></a>

## V7 · Expiry, suspension and renewed permission

The [monitoring notebook](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) and synthetic tests in the tagged source examine the [authorization rules](operations.md) at expiry, during suspension and after a new evaluation.

```sh
python -m unittest discover -v -s tests -p "test_v191_clock.py"
python -m examples.renewal19_demo
```

**Pass** requires all clock tests to succeed. The service must withhold predictions while permission has expired or the model is suspended. Predictions may resume only after a model meets all nine requirements on a subsequent evaluation set and the service verifies the current authorization identifier.

A state that the experiment never reaches gives an **Inconclusive** result for that test. Simulated time and fixed noise values isolate the decision logic. They cannot establish whether a site’s clock is trustworthy or whether the privacy mechanism samples noise correctly.

<a id="v8-register-a-new-application"></a>
<a id="v8--register-a-new-application"></a>

<a id="v8-register-an-application-trial"></a>

<a id="v8-does-the-system-follow-a-plan-for-a-new-application"></a>

## V8 · Evaluation in a new application

The evaluator and site owner retain a dated [application plan](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md) before accessing protected records. The [integration guide](own-data.md) explains the model settings. A prospective site study also requires the [guide to a supervised trial](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/SHADOW_TRIAL.md). The model runs alongside the existing process. Its predictions cannot control equipment or influence operating decisions.

| Part of the plan | What the study records |
|---|---|
| Task and model | A two-class prediction or a numerical prediction in a bounded range. The plan identifies the fixed encoder, preprocessing, target range, feature, interval boundaries, reference model, candidates and all nine requirements. |
| Privacy and data | The protected unit, disjoint sets of records assigned in advance, the V5 budgets and how the ledger accounts for each expenditure. |
| Schedule | Sample sizes, one to five evaluation periods, expected arrival of true outcomes, the response to missing outcomes and the time when permission expires. |
| Evaluation | The primary comparison, decision rule, costs, review capacity and stopping rule. If the reference model lacks a privacy guarantee, the study needs permission to use its data and the model and to release results. |
| Operations | Which times and outcomes come from past records, which are simulated and which the site will observe. A named operator handles cases when the model withholds a prediction. |

The study retains the plan and event identifiers separately from the exported history. The [renewal verifier](verification.md) reconstructs the decisions. For each eligible set the report gives the number of candidates, results for all nine requirements, expected cost and expected review demand. Each rate needs its denominator and uncertainty bounds. The report also covers withheld predictions, computing time and departures from the plan. Only approved information may be shared.

**Pass** requires adherence to the registered plan, reproducible decisions and authorization for every action. A study can meet these conditions even when every model fails a requirement. The report must therefore say separately whether any model met all nine requirements in each period.

With the screening and evaluation records held fixed, the seven performance bounds hold together with probability at least 96% over the noise added to the summaries. This probability describes uncertainty from that noise. Future accuracy requires separate evidence.

<a id="submit-and-review"></a>

<a id="how-does-a-report-become-part-of-the-public-record"></a>

## Review and publication of results

The [report template](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/REPORT_TEMPLATE.md) stays local. The [form without a GitHub account](https://certhead-evaluation.coyswordfish5.chatgpt.site/) sends a summary for review. The [public GitHub form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) is suitable only for authorized, non-sensitive summaries. Suspected privacy violations, integrity failures or unauthorized predictions require the [private reporting route](https://github.com/MohitKumarRostock/CertHead/security/policy).

The [dashboard](dashboard.md) distinguishes four report states. A **submitted** report awaits review. A **verified** report has had a second person check the scope, the contributor’s connection to the project, the evidence and the stated outcome. Verification may confirm a failed experiment. A **disputed** report contains an unresolved discrepancy. A **withdrawn** report leaves the active counts. Corrections identify the previous report. The [community guide](community.md) describes other contributions.
