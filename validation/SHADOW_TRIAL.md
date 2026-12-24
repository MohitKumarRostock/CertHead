# Run an industrial shadow evaluation

**CertHead 2.1.0 · Phase 2 · V8**

A site shadow evaluation observes a real industrial process prospectively. The existing operators make every decision through the normal workflow. Isolate CertHead from equipment, production queues and operator decisions. Historical replay, synthetic tests and simulated label timing can rehearse this procedure. Record them separately from a site trial.

## Prepare with the site owner

1. Complete the [application plan](APPLICATION_PLAN.md). Record the observation period, eligible request schedule, independently recorded label arrival times and a named person responsible for stopping the trial. Agree on access, evidence retention and who may approve a public summary.
2. Use a read-only copy of the site feed in a trusted local environment. Disable routes from the trial to production. Rehearse loss of authorization and an incomplete delivery using synthetic data and a separate test ledger.
3. Confirm the fixed encoder, rosters, persistent site ledger, trusted clock and single writer. Check the plan and manifest IDs against independently retained copies. Start once and save the history tip. Never reset the ledger or repeat a protected release to improve a result.

## During observation

| Condition | Action |
|---|---|
| Screen stops | Keep training closed. Record the stop and end the trial. |
| Labels pending | Use the [delivery monitor](../docs/operations.md) and trusted receipts. Admit only a complete registered batch within its window. A late batch does not itself revoke an existing grant. Apply any stricter site deadline separately. |
| Assessment committed | Retain the new tip independently. Retire prior clients and record the decision, candidate counts and all nine statuses for each assessed head. |
| Eligible fresh request | Check current authorization through the [guarded sender](../docs/api.md) at the trusted tip. Only an active, unexpired grant permits one randomized symbol. Decode the same symbol for score and flag inside the isolated trial. |
| No permission or uncertain state | Withhold. Record the reason locally. Continue the ordinary human process. After suspension or expiry, require a fresh qualifying assessment before resuming. |
| Missed window, clock fault, identity conflict, interrupted release or unexpected disclosure | Stop the trial request path and escalate for local review. Preserve charges and evidence. Never skip a batch, change an input token to retry or restore an earlier ledger. |

## Close and review

At the registered end, close the shadow request path. Have a second person check the retained plan, delivery receipts, authority at each request and exported history. Run the [renewal verifier](../docs/verification.md#your-own-pilot) against the independently held tip. Replay checks the history. The site must establish actual timing and isolation separately.

Complete one row per registered period, including gaps. Keep the detailed record local.

| Period | Labels expected / received | Eligible requests / issued / withheld | Assessments and authorization gaps | Deviations and response |
|---|---|---|---|---|
| [window] | [counts and delays] | [counts by reason] | [actions and duration] | [review decision] |

Use the [evaluation report](REPORT_TEMPLATE.md) to record candidate results, uncertainty, runtime, expected cost and workload. Distinguish expected savings from realized outcomes. A [V8 integration pass](https://mohitkumarrostock.github.io/CertHead/validation.html#v8-register-a-new-application) requires adherence to the plan, successful replay and authorized actions throughout. Report qualification separately, including zero qualifying heads. Missing evidence cannot establish a pass.

Public sharing is optional. Use the [public form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) only for an approved, non-sensitive summary. Opt in separately for dashboard listing. Keep records, identifiers, private digests, logs and ledgers local. Use [private reporting](../SECURITY.md) for suspected software incidents.
