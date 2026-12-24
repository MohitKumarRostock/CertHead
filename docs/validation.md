# External validation protocol

**CertHead 2.1.0** · [Reproduce the release](reproduce.md) · [Other evaluations](participate.md) · [Independent calculation and privacy worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

**Before an independent calculation** open the [V3 worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) and record your solution before reading further. This page includes the reference results.

Can another team reproduce a decision, check its mathematics or apply the method in a different setting? Each question needs different evidence. Report any subset of the eight experiments using the [evaluation template](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/REPORT_TEMPLATE.md). A well-documented failure is valuable.

| Choose a track | Experiments | What the result can establish |
|---|---|---|
| Reproduce a release | V1, V2, V4 | Installation, historical replay and one integrity check |
| Review the method | V3, V5 | Independent arithmetic and a scoped review of privacy accounting |
| Evaluate operating controls | V6, V7 | Behavior when evidence is weak or permission changes |
| Test a new application | V8 | Feasibility and results under one new, registered design |

Before running, record your affiliation with the project, assistance received, intended claim, acceptance criteria and any planned repetitions. Pin the [software release](https://doi.org/10.5281/zenodo.25585259) and the separate revision of these instructions or notebooks. Report every planned run, including failures. Never rerun a protected release to improve the result.

For each experiment record **Pass** when all stated conditions hold, **Fail** when a tested condition is contradicted, **Inconclusive** when evidence cannot settle it, **Blocked** when a prerequisite prevented testing, or **Not run** when outside scope. Record model decisions separately. Correctly refusing an unsupported prediction can earn a Pass.

## V1 · Install from a clean environment

Use Python 3.10 or newer outside the source tree. In an empty directory, save the following single line as `requirements.txt`. Check the wheel digest against the [publication record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md) before installing.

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

On Windows PowerShell replace the activation command with `.venv\Scripts\Activate.ps1`. Pass if the hash matches, dependencies are consistent and the command prints `CertHead 2.1.0`. Record whether assistance was needed. The PyPI name is `certhead-ai` and the module is `certhead`.

For V3, V5 and V7, keep this environment active and run source commands from the [tagged source](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0) at commit `84dd7233e08665cf83180b860c857557f5608d69`. Phase 1 materials on the main branch postdate this tag.

## V2 · Reproduce the wind decisions

Use the [wind notebook](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb) or run the following in a fresh output directory. Retain the published evidence identifier separately from the export.

```sh
python -m certhead export --out evidence.json
python -m certhead verify --file evidence.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
```

Pass if verification succeeds with that identifier and **all** of these results agree.

| Field | Expected value |
|---|---|
| Verified, deployable, replay privacy spend | true, false, 0 |
| Assessed records, reports, journal entries | 258,392 · 60 · 3,461 |
| Decisions | CERTIFY → RENEW → REPLACE → RENEW → RENEW |
| Selected heads | 6, 6, 0, 0, 0 with nine passes each |
| Served, joined, withheld due to expiry | 1,525 · 1,525 · 36 |

This checks the [historical simulation](wind.md). It uses published evidence. The original privacy-preserving training procedure, sensor provenance and future performance remain outside scope.

## V3 · Check the mathematics independently

Before consulting the supplied solutions, write a calculation without importing CertHead. Keep the method, exact results and any discrepancies.

1. Use an ordered balanced binary tree with weights `(1,1,2,0,2,0,1,1)` and targets `(0,0,1,1,0,0,1,1)`. Keep both zero-weight leaves. Enumerate prunings with at most four leaves and nondecreasing decoders of lengths 1–4 on the grid of fifths from 0 to 1, allowing repeats. Include the singleton 1/2.
2. For each decoder of length *k*, give the assigned output weight 4 and each alternative weight 1. Divide by *k* + 3. Minimize expected squared loss over leaf assignments and decoders, averaging with the normalized weights. A four-leaf witness alone establishes only an upper bound.
3. Separately check the industrial randomized channel. For two and three outputs use weight 369 on the assigned symbol and 50 elsewhere. Check row sums and the largest likelihood ratio over pairs of rows for each output.

Pass if the independent calculation obtains the exact four-leaf minimum **4/25**, every channel row sums to 1 and the maximum ratio is **369/50**. Compare with `python -m examples.finite_law` and the [standalone reference check](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/check_math.py). Running supplied code alone counts as reproduction. Only a separately derived calculation supports the independent claim.

## V4 · Reject altered evidence

After V2 succeeds, change one count in a disposable copy of the public export. Run this Python block in the same directory.

```python
import json
from pathlib import Path

data = json.loads(Path("evidence.json").read_text())
data["summary"]["reports"] += 1
with Path("changed.json").open("x") as f:
    json.dump(data, f)
```

```sh
python -m certhead verify --file changed.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
```

Pass if the original verifies and the copy exits unsuccessfully **because of the evidence mismatch**. A missing file or dependency cannot establish rejection. Keep the original unchanged.

## V5 · Review privacy accounting

Trace the [mechanisms](certificates.md) and [ledger](privacy.md) against the code. Document the replacement unit, sensitivity and noise scale for each role, disjointness across roles, fixed preprocessing and the boundary crossed by the single randomized symbol. Check that a repeated input token cannot fund another draw and that a downstream failure leaves a reserved charge spent.

```sh
python -m unittest discover -v -s tests -p "test_ledger.py"
```

Pass requires both a reasoned accounting check and successful synthetic ledger tests. The central bound is ε ≤ 1 per disjoint record and the local bound is ε ≤ 2 for one fresh authorized input, both with δ = 0. State any unverified site assumptions. Neither the tests nor a sample of outputs proves differential privacy. Linked identities or reuse across roles require separate accounting.

## V6 · Withhold when evidence is insufficient

Use the [bearing tutorial](tutorial.md) or [privacy-preserving classification notebook](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) with synthetic units only. Predeclare a small run with `N = 50`. Inspect the screen and count calls to the training reader. A stopped screen must leave training unopened and issue no prediction. Separately, try the 10% review cap with the original sample size. Check that a head failing capacity cannot qualify.

Pass for each tested refusal requires observing its trigger and the corresponding block. If randomness leaves a trigger unobserved, mark that part Inconclusive. Record the actual outcome and all attempted runs.

## V7 · Check expiry, suspension and recertification

Use the [monitoring notebook](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) and the tagged synthetic checks.

```sh
python -m unittest discover -v -s tests -p "test_v191_clock.py"
python -m examples.renewal19_demo
```

Check the [authorization rules](operations.md) at expiry, after suspension and on the next eligible cohort. Pass requires the clock tests to succeed, expired or suspended senders to withhold, and a fresh qualifying assessment and current identifier before service resumes. A missing transition is Inconclusive for that transition. The clock tests isolate control logic with simulated time and fixed noise. They cannot assess real clock integrity or privacy noise.

## V8 · Register a new application

Use the [application plan](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md) and, for prospective site work, the [shadow trial guide](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/SHADOW_TRIAL.md). Before access to protected records, retain a dated plan with the evaluator and site owner. Use the [integration guide](own-data.md) and record the following.

- A new binary or bounded regression task, fixed encoder identity and preprocessing, target range, score feature, cutpoints, benchmark, comparison family and all nine requirements.
- Privacy units, stable disjoint rosters, a persistent trusted ledger, unchanged V5 budgets, cohort sizes, one to five assessment periods, label windows and expiry conditions.
- Primary comparison, decision rule, cost assumptions, staffing limit, treatment of missing labels and stopping rule. Use a comparator without privacy guarantees only if its origin, execution and release are permitted under the plan.
- Whether timing and outcomes are historical, simulated or prospective. Name a human fallback for every refusal. Keep predictions in shadow mode, isolated from equipment control.

Retain plan and event identifiers independently. Reconstruct the decisions with [the renewal verifier](verification.md). Report every eligible cohort, candidate count, nine check statuses, denominators, expected cost and workload, refusals, compute time and deviations as permitted.

Pass the **integration test** only if the registered workflow was followed, evidence replays and every action respected its authorization. Separately report whether any head met all nine requirements on each cohort. State the observed denominator and uncertainty. The seven performance bounds have at least 96% simultaneous coverage over release noise on fixed cohorts under this profile. They do not predict future accuracy.

## Submit and review

Complete the [report template](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/REPORT_TEMPLATE.md) locally. Use the [account-free report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) for maintainer review, or the [public GitHub form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) only for authorized, non-sensitive summaries. Send suspected privacy, integrity or unauthorized inference failures through the [private reporting route](https://github.com/MohitKumarRostock/CertHead/security/policy).

On the [dashboard](dashboard.md), **Submitted** means awaiting review. **Verified** requires a reviewer other than the submitter to check the stated scope, independence disclosure, evidence and outcome. A verified report may document a failed experiment. **Disputed** flags unresolved discrepancies. **Withdrawn** retires a report from active counts. Identify any correction by its prior report reference. See [community participation](community.md) for other ways to contribute.
