# Assessment of independent evidence

The [blank intake ledger](intake.csv) is a template for a private working copy. The unit of assessment is one registered review of one research candidate. Use a study code and a separate row for each attempt. Keep names, correspondence, private paths and raw submissions outside the ledger and the public repository.

## Intake and comparison

1. Confirm the reviewer's relationship to the project, relevant conflicts, prior access, source of the candidate digest and evidence of registration before execution. Record any dependence on the project team. A self-selected role cannot establish independence.
2. Retain the original submission unchanged in private storage. Match the registration to its separately retained copy. Record the printed plan identifier separately from any byte digest of the registration file. Keep the first error and any discrepancies. Link subsequent attempts to the first.
3. Use a trusted extraction of the version identified in the [review protocol](README.md). Accept the registration and returned observations as data. Run only the evaluator supplied in the trusted kit. The coordinator's comparison uses the separately retained registration.

```sh
python -ISB evaluation/evaluate.py compare registration.json returned.json
```

| Comparison | Interpretation |
|---|---|
| Exit 0 and `matched_recalculation` true | The machine evidence was reproduced and agrees with the prediction. |
| Exit 1 and `matched_recalculation` true | The disagreement itself was reproduced. Preserve the original prediction and investigate both calculations. |
| Missing return, other exit or missing confirmation | Reproduction remains unestablished. Record the first missing item or failure. |

A comparison cannot establish reviewer identity, timing or the validity of the reasoning. Assess the written statement separately.

## Decision by claim

| Claim | Minimum evidence for a supported finding |
|---|---|
| Independent technical reproduction | Independence and chronology documented, identities matched, machine evidence reproduced and the reviewer's reasoning assessed. |
| Finite decision | A justified independent prediction or documented resolution of a discrepancy. The argument addresses the stated allowance, relevant alternatives and strict inequalities. A single successful rule alone cannot establish that every optimum succeeds. |
| Privacy interpretation | The reviewer identifies the observation, adjacency, fixed parameters and excluded outputs. A hand calculation checks one comparison. A universal claim also requires a proof or exhaustive coverage of its stated domain. |
| Language illustration | The reviewer distinguishes the model comparison from the prediction task and accounts for paired cases. A fresh inference claim requires separate evidence of the inputs, model versions, numerical environment and recomputation. |
| Operational performance | A separately authorized prospective study with defined sampling, baseline, reference procedure, uncertainty analysis and outcome measures. This review cannot establish operational performance. |

Classify each claim as **supported within scope**, **contradicted**, **unresolved** or **untested**. A discrepancy in software identity, decision, strict threshold, observation or privacy bound leaves the affected claim open until investigated. Confirmed contradictions remain attached to the tested version. Preserve both the first and corrected calculations. A changed distribution requires its own identity and a fresh assessment.

Report the number of distinct reviews, incomplete returns, disagreements and resolutions separately. Treat repeat attempts by the same reviewer as linked observations. A rehearsal does not count as an independent review. A public summary requires clearance for the material disclosed. Neither a comparison nor a review changes the stable release or grants operating permission.
