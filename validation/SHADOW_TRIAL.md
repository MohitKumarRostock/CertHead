# Run an industrial shadow evaluation

**CertHead 2.1.0 · V8 · Prospective observation**

A **shadow evaluation** records predictions alongside a real industrial process as it operates. The site’s operators make all decisions through the existing process. Trial predictions must have no effect on equipment, production queues or operator decisions.

A team can rehearse the procedure with historical records, synthetic data or simulated label delivery times. Report these rehearsals separately from observations of a live process.

## Prepare with the site owner

1. Complete the [application plan](APPLICATION_PLAN.md). Specify the observation period, which requests qualify for observation and when to expect them. Decide how the site will record label arrival times independently of CertHead. Name the person responsible for stopping the trial. Agree on access, retention of evidence and who may approve a public summary.
2. Use a read-only copy of the site’s data feed in a trusted local environment. Block all routes from the trial to production systems. Rehearse loss of authorization and incomplete label delivery using synthetic data and a separate test ledger.
3. Verify the encoder, lists of record identifiers, persistent site ledger and trusted clock. Assign one process to write the evaluation history. Check the plan and delivery manifest identifiers against independently retained copies.
4. Start the study once. Save the identifier of the latest entry in the evaluation history, called the `tip` in the API. Keep this identifier independently of the history files. Never reset the ledger or repeat a release of protected statistics to improve a result.

## During observation

| Condition | Action |
|---|---|
| Screening stops the study | Leave the training records unread. Record the screening result and end the trial. |
| The site is waiting for labels | Check the [delivery monitor](../docs/operations.md) against trusted delivery receipts. Admit only a complete batch of the planned records within its delivery window. A late batch alone does not cancel an existing authorization. Enforce any earlier site deadline separately. |
| CertHead records an evaluation | Retain the latest history identifier independently and retire clients tied to earlier decisions. Record the decision, counts of candidates evaluated and qualified, and all nine results for each candidate. |
| An eligible input arrives for the first time | Check current authorization through the [inference API](../docs/api.md) using the trusted history identifier. An active, unexpired authorization permits one randomized message. Derive the prediction score and review decision from that same message within the isolated trial. |
| Permission is absent or cannot be verified | Withhold the prediction and record the reason locally. Continue the existing human procedure. After suspension or expiry, resume predictions only after another evaluation qualifies and authorizes a model. |
| A delivery window closes without a complete batch, the clock fails, identifiers conflict, a release is interrupted or information is disclosed unexpectedly | Stop the trial from accepting requests and notify the person responsible for local review. Preserve the recorded privacy expenditure and evidence. Do not skip a batch, assign another token to retry an input or restore an earlier ledger. |

## Close and review

At the planned end of the trial, stop accepting requests. Ask a second person to check the retained plan, delivery receipts, authorization at each request and exported history. Run the [renewal verifier](../docs/verification.md#verify-decisions-for-another-application) against the latest independently retained history identifier. Reproducing the recorded decisions checks the history. The site needs separate evidence of actual event times and isolation from production.

Complete one row for every planned period, including periods without predictions. Keep the detailed record at the site.

| Period | Labels expected and received | Eligible requests and predictions | Evaluations and authorization gaps | Deviations and response |
|---|---|---|---|---|
| [Record the start and end times.] | [Give both counts and the observed delays.] | [Count eligible requests, issued predictions and predictions withheld for each reason.] | [List decisions and the start and end of each gap.] | [Describe each departure from the plan and the reviewer’s response.] |

Use the [evaluation report](REPORT_TEMPLATE.md) to record candidate results, uncertainty, runtime, expected cost and review workload. Separate expected savings under the specified costs from any outcomes the site actually measured.

A [V8 integration test](https://mohitkumarrostock.github.io/CertHead/validation.html#v8-register-a-new-application) passes only if the site followed the plan, the verifier reproduced the decisions and every action was authorized. Record whether any model qualified as a separate result. A correctly executed trial can end with zero qualifying models. Missing evidence cannot establish a pass.

Public sharing is optional. Use the [public form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) only for a summary approved for public disclosure. Dashboard listing requires separate consent. Keep individual records, identifiers, confidential checksums, logs and ledgers at the site. Use [private reporting](../SECURITY.md) for suspected software incidents.
