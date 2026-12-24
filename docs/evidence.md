---
title: Validation and reproducibility
description: Separate CertHead v2.1.0 release verification from synthetic assurance tests, retrospective analysis and independent evaluation.
---

# What can you reproduce?

Start with the claim you want to check. The released software can verify a historical decision. A short calculation can test a workload assumption. Establishing performance at a different site requires new evidence.

| Claim | Evidence available | How to check it |
|---|---|---|
| The released study can be reconstructed. | The v2.1.0 wheel contains the recorded evidence. | [Reproduce the five decisions and test a changed copy](reproduce.md). |
| Aggregate recall and expected workload can conceal operational risks. | Public synthetic counts and exact channel probabilities. | [Repeat the arithmetic](assurance.md#reproduce-the-illustration-with-python) or try **Assurance** in the [demo](https://mohitkumarrostock.github.io/CertHead/demo/). |
| The prototype withheld predictions in specific tests. | Project-reported findings below. The prototype is outside v2.1.0. | Review the assumptions and design an independent test. The release verifier covers only the original study. |
| An independent team reproduced a claim. | Only reviewed, consented reports count. | [Inspect the community register](dashboard.md#community-reports). |

## Released evidence

Install `certhead-ai==2.1.0` in an isolated environment with Python 3.10 or newer. The package name used for imports is `certhead`.

```sh
python -m pip install certhead-ai==2.1.0
python -I -m certhead verify
```

Expect `verified: true` and `deployable: false`. Compare the evidence identifier with the [verification guide](verification.md). The [evaluation kit](evaluation.md) also tests whether a deliberately changed copy is rejected for the intended reason. Preserve failures and incomplete runs.

The study used historical measurements from four ENGIE turbines at La Haute Borne, made available through OpenOA. Label delays, costs and request timing were simulated. Across five assessment periods, the selected head met all nine requirements on its own cohort. The service withheld 36 simulated requests during an authorization gap. A historical pass cannot authorize another request.

## Additional project evaluation

**Internal, AI-assisted evaluation · Phase 6.2 · 24 December 2026.** The project checked a separate prototype against the pinned v2.1.0 wheel. All 50 additional tests passed with no skips. All 109 installed package files matched the wheel. These are project checks and contribute zero independent reports.

### Two synthetic tasks

Each task had 20,000 assessment records. The prototype required lower support bounds of 1,000 records and 100 positives per named group, squared risk at most 0.10 and expected recall at least 70%. It also required at most 5% probability of excess review demand for the whole cohort and for any fixed mix in a separate 100-item window. The groups and staffing choices deliberately differed between tasks to exercise both paths.

| Example | Evidence from v2.1.0 | Additional decision |
|---|---|---|
| Inspection | All nine passed. The original lower bound for aggregate recall exceeded 83%. | **Hold.** Low-signal recall and high-signal risk failed their respective limits. A required subtype was unobservable. The 28-slot window also remained unresolved. The input reader stayed closed. |
| Bounded regression | All nine passed for synthetic targets of 2 or 8 hours on a 0–10 hour scale. | **Eligible for human review.** The full group and high-signal interval met their limits. The window had 93 slots. Simulated approval allowed one symbol. A monitoring fault blocked the next input, and the hold persisted after restart. |

The outcomes do not rank the models. In the second example the original permission was still active when the additional control stopped further work. The test covered a single host. Site-wide enforcement, trusted clocks, restored state and the actual encoder still need verification.

### Five completed industrial cohorts

A retrospective stress test added the aggregate and each of three individual score intervals as groups. It applied the same support, risk and recall thresholds and an illustrative 45-slot limit per 100 inputs. These criteria were chosen after the original study.

| Period | Records | Original decision | Intervals failing | Intervals unresolved | Added decision |
|---|---:|---|---:|---:|---|
| 1 | 51,754 | Certify head 6 | 0 | 3 | Hold |
| 2 | 50,960 | Renew head 6 | 2 | 1 | Hold |
| 3 | 51,865 | Switch to head 0 | 2 | 1 | Hold |
| 4 | 51,791 | Renew head 0 | 0 | 3 | Hold |
| 5 | 52,022 | Renew head 0 | 2 | 1 | Hold |

Across **258,392 records**, each whole cohort met the extra aggregate checks, including the workload calculation at its existing 45% limit. The short-window calculation could not establish the 5% overflow target for every mix in any period. Six of 15 interval checks failed and nine remained inconclusive. The lowest interval lacked sufficient positive support in every period.

These are hypothetical holds. The original actions stand. The analysis measured no actual queue overflows and made no new protected release. Requiring high recall within every low-score interval puts a structural limit of the randomized rule under stress. It does not establish a defect subtype or a fairness disparity.

## How to contribute evidence

Choose a specific claim, fix the plan in advance and keep unsuccessful attempts. For a blind mathematical review, save your own solution to the [worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) before opening reference answers. For application work, document the encoder, privacy unit, benchmark, critical groups, review capacity and human fallback. Keep all protected records and operational state at the site.

[Choose an evaluation](participate.md) · [Read the protocol](validation.md) · [View independent results](dashboard.md#community-reports) · [Cite the software and research](citation.md)
