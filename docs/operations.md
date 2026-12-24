# Monitoring and recovery

**The live authority decides whether a shadow prediction can be issued.** A successful assessment describes a completed cohort. A later expiry, suspension or interrupted review can block service while that historical result still shows nine passes.

## What recertification checks

Each planned assessment uses a new, disjoint labeled cohort and the locked candidate list. The current head needs fresh evidence for all nine requirements. CertHead can renew it, select a qualifying replacement under the switching rule, or withhold authorization. A renewal does not retrain the encoder. The scheduled workflow supports up to five assessments.

The sender checks authorization at request time, including between assessment dates. When labels are delayed, the previous evidence remains available for audit even if permission to send has ended.

## Before the first request

1. Verify the frozen task, encoder and disjoint rosters. Keep the [privacy ledger](privacy.md) and identity registry on trusted local storage.
2. Commit the expected delivery windows and rosters. Retain the plan and manifest IDs independently. Start the track and record the initial tip.
3. Assign one writer to advance the track. Keep labels, delivery receipts and audit data inside the trusted environment.
4. Establish a human fallback for late data, lost authorization or any failed authority check. Keep equipment control independent of CertHead.

## Two clocks to plan for

The **delivery window** controls when a labeled batch may enter assessment. The **authorization lifetime** controls when a qualifying head may issue a prediction. Assessments can end an authorization before its scheduled expiry. Each new assessment blocks the previous client as soon as the authority enters `CHECKING`.

For example, an approval at 00:00 UTC on 3 March 2015 with a 95-day lifetime expired at 00:00 on 6 June. A new decision on 15 June left a nine-day gap. The wind simulation withheld 36 requests in that gap.

A missed delivery alone does not revoke an unexpired grant. If site policy requires a stop at the delivery deadline, the application must also close its own request path at that time. All requests still need the guarded API.

## Can an operator require an earlier stop?

Yes. Treat the monitor’s delivery result, the live grant and any site hold as three separate decisions. A completed delivery schedule can coexist with an expired grant. A monitor failure before assessment starts can leave the earlier grant active. Check the current authorization and permit a request only if the local operating policy also allows it.

In a [separate prototype](evidence.md#two-synthetic-tasks), a monitoring exception stopped the next request even though the original grant was still active. The local hold survived reopening the store. CertHead v2.1.0 does not install this extra control. An operator must verify the stop across every worker and keep human review available.

## Register delivery windows

```text
commit(plan, windows, *, expected_plan)
poll(track, encoder, manifest, *, expected_plan, expected_manifest,
     expected_tip, ready, keys, rows)
```

The scheduling helper uses integer Unix seconds. Windows must be ordered, nonoverlapping and match every planned period, including the first. A window admits a batch at its opening second and excludes its deadline second. An admitted assessment may finish later.

```python
from certhead.monitor20 import commit, poll

windows = [
    dict(name="initial", opens=first_open, deadline=first_due, keys=first_roster),
    dict(name="next", opens=next_open, deadline=next_due, keys=next_roster),
]
manifest, manifest_id = commit(task.plan, windows, expected_plan=plan_id)
```

Use rosters fixed before viewing protected values. The private manifest holds ordered roster digests. Retain it separately from public evidence.

## Poll for the next batch

A trusted scheduler invokes `poll` once per check. Installing the package starts no worker. Pass three callbacks, each taking the registered period name.

| Callback | Return value |
|---|---|
| `ready(name)` | A Boolean from a trusted delivery receipt. Mark ready only after the labeled batch is immutable and complete. Read metadata alone. |
| `keys(name)` | The ordered identities for the exact committed roster. |
| `rows(name)` | An iterable of `(key, input, label)` triples in roster order. Open measurements inside this callback. |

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

The caller must handle both the returned `status` and any raised exception. Only `EARLY` and `WAITING` are ordinary reasons to repeat a poll with the same tip.

| Poll result | Operator response |
|---|---|
| `EARLY` or `WAITING` | Poll again when due. Neither outcome authorizes inference. |
| `COMMITTED` | Save `result["tip"]` independently, retire prior clients and inspect `action`, `passed` and `state`. Only an active authority can issue a new client. |
| `COMPLETE` | The registered assessment horizon is exhausted. Follow the current expiry policy. A further study needs a fresh design and privacy accounting. |
| `STOPPED` | The screen closed the study. Keep the result and use human fallback. |
| `MISSED` or `CLOCK_FAULT` | Escalate to the operator. Preserve the original window and identities. Never skip ahead. |
| `INTERRUPTED` or an exception | Withhold predictions through the application. Check for an active writer, committed claims and incomplete evidence. Do not automatically reopen the batch. |

The scheduler is optional. Calling `task.observe` directly bypasses delivery checks. Keep direct advancement inaccessible to workers that are required to use the manifest.

## Read the live dashboard

After installation, run this on the trusted host with an existing track directory, its private SQLite authority and the retained 64-character lowercase hexadecimal **plan ID**.

```sh
python -m certhead.live20 TRACK --ledger LEDGER --id PLAN_ID --port 0
```

Open the URL printed by the terminal in a browser on the same machine. Port zero selects a free loopback port. Stop with Ctrl+C. Keep the terminal, browser history and URL private. Never forward the monitor port. For historical evidence or simulated clocks, use [offline verification](verification.md) instead. Opening a simulation against a real clock can permanently expire its grant.

The upper panel checks the authority every five seconds while visible. The lower panel shows recorded periods. Changing the displayed period never changes authorization. Each status check requires ledger write access for time accounting. Refreshing spends no privacy budget and reads no raw measurements.

| Authority or display state | Meaning |
|---|---|
| `PENDING` | The family is locked. Wait for initial assessment. |
| `ACTIVE` | The current tip passed all nine requirements and is within its lifetime. Check it again on every request. |
| `CHECKING` | Assessment is underway or an operation was interrupted. Existing clients are blocked. |
| `STOPPED` | Screening closed the trial before fitting. |
| `SUSPENDED` | Evidence rejected a requirement or left one unresolved. Wait for the next eligible assessment. |
| `EXPIRED` | The lifetime elapsed, time moved backwards or reliable time history is missing. |
| `STALE` or `UNAVAILABLE` | The display cannot establish permission. Use fallback and inspect the local authority. |

## Renew, replace or investigate

The first eligible model is selected by upper expected cost, then upper risk, then index. A challenger must qualify and show a paired lower saving strictly above `minimum_gain` twice in succession under the same cost weights. Assessment decisions draw on the locked family. Retraining is a separate operation.

An event may record `RENEW` after a gap in live access. That action compares two historical successes. A prior `SUSPENDED` result followed by a new pass on the same head yields `RECERTIFY`. Always use the new tip to obtain a fresh sender.

For upgrades, stop all older serving processes first. Resume the existing track with the same ledger and trusted plan ID. The patched authority persists the latest observed time. An expired tip remains revoked across restarts. `TTL` means the deadline passed, `ROLLBACK` indicates an observed backwards step, and `UNTRACKED` indicates missing matching clock history, including an active v1.9.0 grant on first migration. Restore reliable time at or above `high_water` and require a fresh qualifying assessment on the next scheduled cohort. Preserve interrupted runs and all existing charges.
