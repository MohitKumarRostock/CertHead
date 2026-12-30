<a id="monitoring-and-recovery"></a>

<a id="monitoring-recertification-and-recovery"></a>

<a id="when-must-a-service-stop-or-resume-predictions"></a>

<a id="monitoring-a-models-permission-to-predict"></a>

# Authorization and monitoring of predictions

A model can meet all requirements on an earlier set of records even when evidence about current requests is unavailable. CertHead distinguishes the **evaluation result**, which applies to a specified set of records, from **authorization**, which determines whether the service may issue a prediction at a particular time.

Versions 2.1.0 and 2.2.0 check authorization on every request during **shadow evaluation**. In this trial the model runs alongside the existing procedure, which retains control of operational decisions. The separate [assessment of a rule for obtaining evidence from a second source](joint.md) in v2.2.0 grants no permission to operate a service.

<a id="what-recertification-checks"></a>

<a id="why-repeat-the-evaluation"></a>

## Evidence for continued use

Model performance can change as the composition of requests changes. Each scheduled evaluation therefore uses fresh records with known outcomes, called labels. No record may have appeared in an earlier set. The function that extracts features (the encoder) and the candidate models remain fixed across evaluations.

The study plan allows one to five evaluations. At each evaluation, CertHead checks all nine requirements for every candidate. It can renew authorization for the current model, select a qualifying replacement or withhold predictions. The application must monitor the arrival of labels. A delay can allow authorization to expire even when the earlier results remain verifiable.

<a id="before-the-first-request"></a>

<a id="what-must-be-in-place-before-the-first-request"></a>

## Responsibilities before the first request

1. Check that the encoder and task match the approved plan and that screening, training and evaluation use separate records. Keep the [privacy ledger](privacy.md), which records consumption of the privacy budget, in trusted local storage with the registry of record identifiers.
2. Register a delivery window and an ordered list of record identifiers for each evaluation set. Keep trusted copies of the plan and delivery schedule identifiers separately from the files they verify. When the run starts, save the initial history identifier (`tip`).
3. Allow only one process to write the history. Keep labels, delivery confirmations and audit records in the trusted environment.
4. Arrange for human review if labels arrive late, authorization expires or a model fails a check.

<a id="two-clocks-to-plan-for"></a>

<a id="label-delivery-and-authorization-expiry"></a>

<a id="what-happens-if-the-next-results-arrive-late"></a>

## Late results and expiry of permission

The **delivery window** sets the earliest and latest times at which an evaluation may begin. The **authorization lifetime** limits how long the service may predict after a qualifying decision. If authorization expires before the next decision, predictions must stop.

A new evaluation may also interrupt predictions before authorization expires. The previous prediction client loses authorization as soon as the run enters `CHECKING`.

**Illustration with historical measurements.** In the [wind power simulation](wind.md), an authorization issued at 00:00 UTC on 3 March 2015 lasted 95 days. It expired at 00:00 UTC on 6 June. The next decision occurred on 15 June. During the intervening nine days, the simulated service withheld 36 predictions.

<a id="can-an-operator-require-an-earlier-stop"></a>

<a id="additional-stopping-conditions"></a>

<a id="does-a-missed-deadline-always-stop-predictions"></a>

## Site policy after a missed deadline

A delivery deadline can pass while the model still has authorization to predict. If site policy requires predictions to stop at the deadline, the application must enforce that policy on every request alongside the CertHead authorization check.

The scheduler reports whether the planned evaluations are complete. The prediction interface checks current authorization. These conditions can differ. For example, the schedule may be complete and authorization may have expired. Conversely, a monitoring error before an evaluation begins can leave authorization active.

A [separate prototype](evidence.md#two-synthetic-tasks) prevented predictions after a monitoring error even while authorization remained active. The restriction persisted when the application reopened the database. Sites that require this behavior must implement it in their application and test that every process withholds predictions while human review remains available.

<a id="register-delivery-windows"></a>

<a id="how-to-register-the-times-and-records-for-each-evaluation"></a>

## Registering the evaluation schedule

The application records which cases it expects and when their outcomes should arrive. This prevents a late or incomplete delivery from silently changing the group of cases under review.

```text
commit(plan, windows, *, expected_plan)
poll(track, encoder, manifest, *, expected_plan, expected_manifest,
     expected_tip, ready, keys, rows)
```

The function `commit` creates the **delivery manifest**, a schedule with one window for every planned evaluation, including the first. It returns the schedule and its identifier. Each opening time and deadline is an integer count of seconds since 1 January 1970 at 00:00 UTC. The windows must occur in order without overlap.

An evaluation may start at the opening time or later, but it must start before the deadline. A check that began within its window may finish after the deadline.

```python
from certhead.monitor20 import commit, poll

windows = [
    dict(name="initial", opens=first_open, deadline=first_due, keys=first_roster),
    dict(name="next", opens=next_open, deadline=next_due, keys=next_roster),
]
manifest, manifest_id = commit(task.plan, windows, expected_plan=plan_id)
```

The lists `first_roster` and `next_roster` identify the records in two batches. Each list must be ordered and independent of protected values. No record may appear in both batches. The first window runs from `first_open` to `first_due` and the next from `next_open` to `next_due`.

The manifest stores a checksum of each ordered list. The lists and manifest must remain confidential. The site stores `manifest_id` separately to detect changes to the schedule.

<a id="poll-for-the-next-batch"></a>

<a id="check-whether-the-next-batch-is-ready"></a>

<a id="how-to-check-whether-the-next-batch-is-ready"></a>

## Checking whether a batch is complete

The application schedules each check by invoking `poll`. CertHead installs no background service. Depending on the time and the state of the run, `poll` may invoke the three functions below. The application supplies these functions. Their argument `name` identifies the scheduled evaluation.

| Function | What the application supplies |
|---|---|
| `ready(name)` | Returns `True` only when trusted delivery records establish that the batch is complete, includes all labels and is fixed. The check must leave the measurements unopened. Otherwise it returns `False`. |
| `keys(name)` | The record identifiers in exactly the order registered for this batch. |
| `rows(name)` | A sequence or iterator of `(key, input, label)` triples in the registered order. Only this function opens the measurements. |

```python
result = poll(
    track, encoder, manifest,
    expected_plan=plan_id,
    expected_manifest=manifest_id,
    expected_tip=trusted_tip,
    ready=delivery_complete,
    keys=ordered_keys,
    rows=open_labeled_batch,
)
```

Here `trusted_tip` is the current history identifier. The application functions `delivery_complete`, `ordered_keys` and `open_labeled_batch` supply readiness, identifiers and data respectively.

The value of `result["status"]` determines the next step. Only `EARLY` and `WAITING` normally permit another check of this batch using the same history identifier.

| Result | Operator response |
|---|---|
| `EARLY` or `WAITING` | The window has yet to open (`EARLY`) or the batch is incomplete (`WAITING`). Check again within the window. Neither result grants permission to predict. |
| `COMMITTED` | The evaluation is recorded. Save `result["tip"]` outside the run files and retire earlier prediction clients. Check the decision (`action`), the number of requirements met (`passed`) and the current permission (`state`). Only an active authorization permits a new client. |
| `COMPLETE` | All planned evaluations have taken place. Authorization still needs checking on each request. Further evaluations require a separate study plan and privacy accounting. |
| `STOPPED` | Screening ended the study before training. Preserve the result and continue human review. |
| `MISSED` or `CLOCK_FAULT` | Notify the operator of the missed deadline or clock error. Preserve the registered window and identifiers. Do not skip the batch. |
| `INTERRUPTED` or an exception | Block predictions in the application. Check whether an evaluation is still running, whether the database recorded a privacy charge and whether the result is complete. Keep the batch closed during the investigation. |

A direct call to `task.observe` or `track.observe` bypasses delivery checks. If the application relies on registered windows, all evaluations must go through `poll`.

<a id="read-the-live-dashboard"></a>

<a id="how-to-check-current-permission-on-the-dashboard"></a>

## Current and historical results on the dashboard

The live dashboard runs on the trusted computer. `TRACK` is the run directory, `LEDGER` is the matching SQLite database path and `PLAN_ID` is the independently retained plan identifier. That identifier contains 64 lowercase hexadecimal characters.

```sh
python -m certhead.live20 TRACK --ledger LEDGER --id PLAN_ID --port 0
```

The command displays a web address for use on the same computer. Port `0` allows the operating system to select an available local port. Press Ctrl+C to stop the dashboard. Keep the address, terminal output and browser history confidential. Disable port forwarding to avoid exposing the interface.

Use [offline verification](verification.md) for historical results and simulated clocks. Opening a simulated run with the current system time can permanently revoke its simulated authorization.

The upper panel checks current authorization every five seconds while the dashboard is visible. The lower panel shows recorded evaluations. Selecting an earlier period changes only the display. Each refresh requires write access to record the observed time in the database. It reads no raw measurements and consumes no privacy budget.

| State | Meaning |
|---|---|
| `PENDING` | Training has finished. The candidate models await their first evaluation. |
| `ACTIVE` | The selected model met all nine requirements and its authorization is current. Check authorization again for each request. |
| `CHECKING` | Evaluation is in progress or was interrupted. Existing prediction clients are blocked. |
| `STOPPED` | Screening stopped the run before training. |
| `SUSPENDED` | A requirement failed or remains unresolved. Wait for the next eligible evaluation. |
| `EXPIRED` | The authorization expired, the clock moved backwards or reliable time records are missing. |
| `STALE` or `UNAVAILABLE` | The dashboard cannot confirm permission to predict. Continue human review and check the authorization database. |

<a id="renew-replace-or-investigate"></a>

<a id="model-selection-renewal-and-recertification"></a>

<a id="when-does-certhead-change-models"></a>

## Evidence required to replace a model

At the first evaluation, CertHead considers only models that meet all nine requirements. It selects the model with the lowest upper bound on expected cost. If several models share this bound, CertHead selects the one with the smallest upper bound on prediction risk. The smaller candidate index resolves any remaining tie.

Replacing a model requires evidence of a sufficient reduction in cost. A **paired evaluation** compares each alternative with the current model on the same records. The expected saving per record equals the expected cost of the current model minus that of the alternative. The lower bound on this saving must exceed `minimum_gain`.

CertHead records the highest-ranked qualifying candidate whose lower bound exceeds the threshold. Replacement requires the same candidate to meet all nine requirements and exceed the threshold again at the next evaluation. The two evaluations must use identical cost weights and fixed candidates. Retraining requires a separate study.

Two decisions retain the current model. `RENEW` indicates that it passed consecutive evaluations, even if permission expired between them. `RECERTIFY` indicates that it qualified again after a recorded suspension. Both decisions require the application to obtain a new prediction client using the latest history identifier.

<a id="restoring-a-run-after-an-upgrade"></a>

<a id="does-restarting-restore-an-expired-authorization"></a>

### Restoring a run after a restart

For a controlled restart, stop all processes that issue predictions and resume the run with the same database and trusted plan identifier. CertHead retains the latest time it has observed (`high_water`) across restarts. Restarting the service cannot restore expired authorization.

| Expiry reason | Meaning |
|---|---|
| `TTL` | The authorization lifetime elapsed. |
| `ROLLBACK` | The system observed the clock moving backwards. |
| `UNTRACKED` | Clock records for the active decision are missing or refer to a different history identifier. This can occur when importing an active v1.9.0 authorization. |

Monitoring can resume once the system clock is reliable and reads at least `high_water`. After expiry, predictions must wait for a new qualifying decision at a later scheduled evaluation. Files from interrupted runs and all recorded privacy charges must be preserved.
