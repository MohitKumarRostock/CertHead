<a id="run-an-industrial-shadow-evaluation"></a>

<a id="how-to-observe-predictions-without-changing-operations"></a>

# Prospective evaluation of predictions alongside normal operations

**CertHead 2.1.0 · V8 · Prospective observation**

In a **shadow evaluation**, an industrial site records what a model would predict as new requests arrive. Operators continue to use the existing procedure. Trial predictions must have no effect on equipment, production queues or operator decisions.

A rehearsal may use historical records, synthetic data or simulated delays in receiving outcomes. A prospective study observes an operating process after the parties agree on the plan. The report identifies which observations come from each setting.

<a id="prepare-with-the-site-owner"></a>

<a id="what-must-the-site-owner-and-evaluator-agree-on"></a>

## Agreement between the site owner and the evaluator

1. The [application plan](APPLICATION_PLAN.md) defines when the study runs, which requests qualify and when they are expected. The site records when measured outcomes, called labels, arrive independently of CertHead. The plan names the person who can stop the trial and establishes access, evidence retention and approval of public summaries.
2. The trial uses a read-only copy of the site’s data feed in a trusted local environment. It must have no route back into production systems. A rehearsal tests incomplete delivery and loss of permission using synthetic data and a separate database for privacy charges.
3. The site checks the encoder that extracts input features, the record identifiers, the permanent database of privacy charges (the ledger) and the trusted clock. One process writes the evaluation history. The plan and delivery schedule must match their independently stored identifiers.
4. The study starts once. The identifier of the latest entry in the history, called the `tip`, needs a trusted copy outside the history files. The ledger must remain intact. Releasing protected statistics again to improve a result can invalidate the guarantees.

<a id="during-observation"></a>

<a id="when-can-the-trial-record-a-prediction"></a>

## Conditions for recording or withholding a prediction

| Condition | Action |
|---|---|
| Screening finds insufficient reason to train | Record the screening result and end the trial. Leave the training records unread. |
| The site is waiting for measured outcomes | Compare the [delivery monitor](../docs/operations.md) with trusted delivery receipts. Only a complete batch of the planned records can begin evaluation within its registered window. A late batch alone does not cancel existing permission. An earlier site deadline needs separate enforcement. |
| CertHead records a decision | Save the new history identifier separately. Retire software clients tied to earlier decisions. Record the decision, the numbers of models tested and qualified, and all nine results for each model. |
| An eligible input arrives for the first time | Check current permission through the [prediction interface](../docs/api.md) using the trusted history identifier. Active, unexpired permission allows one randomized message. Use that message to obtain both the score and the review decision inside the isolated trial. |
| Permission is absent or uncertain | Withhold the prediction and record the reason locally. Continue the existing human procedure. After suspension or expiry, a further evaluation must qualify and authorize a model before predictions resume. |
| A batch is incomplete at the deadline, the clock fails, identifiers disagree, a release is interrupted or an unexpected disclosure occurs | Stop accepting requests and notify the person responsible for local review. Preserve all evidence and privacy charges. Never skip a batch, retry an input under a new identifier or restore an earlier ledger. |

<a id="close-and-review"></a>

<a id="what-evidence-should-a-second-reviewer-check"></a>

## Verification of trial records by a second reviewer

At the scheduled end of the trial, the study stops accepting requests. A second reviewer checks the plan, delivery receipts, authorization at the time of each request and exported history. The [verification software](../docs/verification.md#verify-decisions-for-another-application) checks the decisions against the latest independently stored history identifier. The site supplies separate evidence of event times and isolation from production systems.

The site records every planned period, including periods in which it issued no predictions.

| Period | Labels expected and received | Eligible requests and predictions | Evaluations and periods without authorization | Deviations and response |
|---|---|---|---|---|
| [Record the start and end times.] | [Give both counts and the observed delays.] | [Count eligible requests, issued predictions and predictions withheld for each reason.] | [List decisions and the start and end of each period without authorization.] | [Describe each departure from the plan and the reviewer’s response.] |

The [evaluation report](REPORT_TEMPLATE.md) records model results, uncertainty, runtime, expected cost and review workload. It must distinguish calculated savings under assumed costs from savings measured at the site.

A [V8 integration test](https://mohitkumarrostock.github.io/CertHead/validation.html#v8-register-a-new-application) can pass even if no model qualifies. The site must demonstrate adherence to the plan, successful reproduction of the decisions and authorization for every action. Insufficient evidence precludes a pass.

Public sharing is optional. The [GitHub form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) makes a summary public immediately and requires prior approval for disclosure. Dashboard listing and publication of registration details each require separate consent. Individual records, identifiers, confidential checksums, logs and ledgers stay at the site. Suspected software incidents belong in the [private reporting channel](../SECURITY.md).
