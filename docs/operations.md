<a id="monitoring-and-recovery"></a>

# Monitoring, recertification and recovery

A model can meet all nine requirements on an evaluation set and later lose authorization to issue predictions. The fixed-encoder inference interface checks authorization on each request. Expiry, suspension or an interrupted evaluation can block predictions.

These rules apply to shadow evaluation in versions 2.1.0 and 2.2.0. The separate [joint assessment of intervention](joint.md) in v2.2.0 confers no operating permission.

## What recertification checks

Each scheduled evaluation uses a new, disjoint set of labeled records. The encoder and candidate prediction heads remain fixed. CertHead evaluates all nine requirements for each candidate. It may renew the current authorization, select a qualifying replacement or withhold predictions.

The plan allows one to five evaluations. The application schedules checks for label delivery. If authorization expires before labels arrive, the recorded results remain available for verification.

## Before the first request

1. Confirm that the encoder and task definition match the approved plan. Check that the screening, training and evaluation sets share no protected records. Keep the [privacy ledger](privacy.md) and the registry of record identifiers in trusted local storage.
2. Register the delivery window and ordered list of record identifiers for each evaluation set. Store the identifier for the plan and the identifier for the delivery schedule separately from the files they verify. Start the run and save its initial history identifier (`tip`).
3. Assign one process to write the run history. Keep labels, delivery confirmations and audit records within the trusted environment.
4. Arrange human review for cases in which labels arrive late, authorization expires or the model fails a required check. In shadow mode, the model runs alongside the existing process. Operators retain control of the equipment.

<a id="two-clocks-to-plan-for"></a>

## Label delivery and authorization expiry

The **delivery window** specifies when an evaluation may begin. The **authorization lifetime** specifies how long the model may issue predictions after a qualifying decision. Starting the next evaluation interrupts that authorization, even if its expiry time has not arrived. As soon as the run enters `CHECKING`, the existing inference client can no longer issue predictions.

**Illustration with historical measurements.** In the [wind power simulation](wind.md), an authorization issued at 00:00 UTC on 3 March 2015 lasted 95 days. It expired at 00:00 UTC on 6 June. The next decision occurred on 15 June. During the intervening nine days, the simulated service withheld 36 predictions.

<a id="can-an-operator-require-an-earlier-stop"></a>

## Additional stopping conditions

A site may require the application to withhold predictions after a missed delivery deadline even if the current authorization remains valid. The application must enforce this rule on every request in addition to the authorization check in the inference interface.

The scheduler reports whether all planned evaluations have occurred. The inference API checks whether the current model can issue a prediction. The schedule can be complete even after authorization expires. A monitoring error before an evaluation begins can leave the current authorization active.

A [separate prototype](evidence.md#two-synthetic-tasks) blocked predictions after a monitoring error while authorization remained active. The block persisted when the application reopened the database. A site that needs this additional control must implement it in the application. Operators need evidence that all processes stop issuing predictions when required and that human review remains available.

## Register delivery windows

```text
commit(plan, windows, *, expected_plan)
poll(track, encoder, manifest, *, expected_plan, expected_manifest,
     expected_tip, ready, keys, rows)
```

`commit` returns a **delivery manifest** and its identifier. The manifest specifies one window for each planned evaluation, including the first. Opening times and deadlines are integer Unix timestamps in seconds. Windows must be in chronological order and cannot overlap. An evaluation may start at the opening time and must begin before the deadline. Once admitted, an evaluation may finish after the deadline.

```python
from certhead.monitor20 import commit, poll

windows = [
    dict(name="initial", opens=first_open, deadline=first_due, keys=first_roster),
    dict(name="next", opens=next_open, deadline=next_due, keys=next_roster),
]
manifest, manifest_id = commit(task.plan, windows, expected_plan=plan_id)
```

The ordered lists of record identifiers must be independent of protected values. Here `first_roster` and `next_roster` identify the two batches. The windows open at `first_open` and `next_open` and end at `first_due` and `next_due`, respectively. The manifest stores a digest of each ordered list. Keep the lists and manifest confidential and store `manifest_id` separately.

<a id="poll-for-the-next-batch"></a>

## Check whether the next batch is ready

The application schedules one call to `poll` per check. Installing CertHead starts no background process. During each check, `poll` may call three functions supplied by the application. Each takes the name of the scheduled evaluation as its argument.

| Callback | Return value |
|---|---|
| `ready(name)` | Return `True` only when the labeled batch is complete and fixed. Determine readiness from trusted delivery metadata without reading the measurements. Otherwise return `False`. |
| `keys(name)` | Return the exact sequence of record identifiers registered for the batch. |
| `rows(name)` | Return an iterable of `(key, input, label)` triples in the registered order. Open the measurements only inside this function. |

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

In this call, `trusted_tip` identifies the current run history. `delivery_complete`, `ordered_keys` and `open_labeled_batch` implement the three functions described above. Check `result["status"]` and handle any exception. Only `EARLY` and `WAITING` normally allow another call for the same batch with the same history identifier.

| Result | Operator response |
|---|---|
| `EARLY` or `WAITING` | For `EARLY`, wait until the window opens. For `WAITING`, the batch is incomplete. Check again before the deadline. Neither status authorizes inference. |
| `COMMITTED` | Store `result["tip"]` separately from the run files. Retire the previous inference clients. Inspect the decision (`action`), the number of requirements met (`passed`) and the current authorization state (`state`). Obtain an inference client only if authorization is active. |
| `COMPLETE` | All planned evaluations have occurred. Continue to check authorization on each request. Further evaluations require a separate study plan and privacy accounting. |
| `STOPPED` | Screening ended the study before training. Preserve the result and continue human review. |
| `MISSED` or `CLOCK_FAULT` | Notify the operator of the missed deadline or clock error. Preserve the registered window and identifiers. Do not skip the batch. |
| `INTERRUPTED` or an exception | Block predictions in the application. Check whether an evaluation process is still running, whether the database recorded a privacy charge and whether it saved the complete result. Do not reopen the batch automatically. |

A direct call to `task.observe` or `track.observe` bypasses the delivery checks. Applications that require the registered delivery windows must route all evaluations through `poll`.

## Read the live dashboard

Run the dashboard on the trusted host. Replace `TRACK` with the run directory, `LEDGER` with the path to the corresponding SQLite database and `PLAN_ID` with the trusted plan identifier. The plan identifier consists of 64 lowercase hexadecimal characters.

```sh
python -m certhead.live20 TRACK --ledger LEDGER --id PLAN_ID --port 0
```

The dashboard prints a URL for use on the same computer. Port `0` lets the operating system select an available local port. Ctrl+C stops the dashboard. The URL, terminal output and browser history must remain confidential. Port forwarding would expose the local interface and must remain disabled.

Use [offline verification](verification.md) for historical results or simulated clocks. If the dashboard opens a simulated run using the current system clock, the time check may permanently revoke the simulated authorization.

While the dashboard is visible, the upper panel checks authorization every five seconds. The lower panel displays recorded evaluations. Selecting a different period changes only the display. Each refresh requires write access to the database to record the observed time. It reads no raw measurements and consumes no privacy budget.

| State | Meaning |
|---|---|
| `PENDING` | Training is complete. The fixed candidates await their first evaluation. |
| `ACTIVE` | The selected model met all nine requirements and its authorization is current. Check authorization again for each request. |
| `CHECKING` | An evaluation is in progress or was interrupted. Existing clients are blocked. |
| `STOPPED` | Screening stopped the run before training. |
| `SUSPENDED` | A requirement failed or remains unresolved. Wait for the next eligible evaluation. |
| `EXPIRED` | The authorization expired, the clock moved backwards or reliable time records are missing. |
| `STALE` or `UNAVAILABLE` | The dashboard cannot confirm authorization. Continue human review and check the local authorization database. |

<a id="renew-replace-or-investigate"></a>

## Model selection, renewal and recertification

At the first evaluation, CertHead selects the qualifying model with the lowest upper bound on expected cost. Among tied candidates, CertHead minimizes the upper bound on prediction risk. If candidates still tie, it selects the smallest candidate index.

A paired evaluation compares the candidate with the current model on the same records. The expected saving per record equals the current model’s expected cost minus the candidate’s expected cost. A replacement requires the lower bound on this difference to exceed `minimum_gain` strictly.

If several candidates meet all nine requirements and exceed the savings threshold, CertHead records the highest-ranked one as a possible replacement. At the next evaluation, the same candidate must meet all nine requirements and exceed the savings threshold again. The cost weights must match those in the preceding evaluation. Only then can CertHead replace the current model. Retraining the candidates requires a separate study.

`RENEW` means the same model passed consecutive evaluations. Authorization may have expired between those evaluations. `RECERTIFY` means the same model passed after a recorded suspension. In either case, use the latest history identifier to obtain another inference client.

### Restoring a run after an upgrade

Stop the inference processes that use the earlier software version. Resume the run with its existing database and trusted plan identifier. CertHead retains the greatest observed time (`high_water`) across restarts. Restarting a process cannot restore an expired authorization.

| Expiry reason | Meaning |
|---|---|
| `TTL` | The authorization lifetime elapsed. |
| `ROLLBACK` | The system observed the clock moving backwards. |
| `UNTRACKED` | Clock records for the active decision are missing or refer to a different history identifier. This can occur when importing an active v1.9.0 authorization. |

Before resuming monitoring, restore reliable system time at or above `high_water`. An expired authorization requires a new qualifying decision at a later scheduled evaluation before predictions can resume. Preserve the files from interrupted runs and retain every recorded privacy charge.
