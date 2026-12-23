# Python API

Use `Task` for design, fitting and assessment, `Renewal` to resume a live trial, and `Inference` to obtain one randomized message. For a runnable example, start with the [quickstart](quickstart.md). The signatures below use `*` to mark keyword-only arguments.

```python
from certhead import Task, Renewal, Inference, PrivacyLedger, loopback, verify_renewal
from certhead.monitor20 import commit, poll
```

## Which identifier goes where?

| Identifier | Source | Use |
|---|---|---|
| Plan ID | `task.plan_id` | Restore a task, start a run, resume it or open the dashboard. |
| History tip | `track.status()["tip"]` at start, then each `event["event_id"]` | Assess, issue predictions, export or verify that point in history. |
| Delivery manifest ID | Second return value of `commit` | Check the schedule before each poll. |

Retain each identifier through a trusted channel independent of the files being checked. Keep the current tip until the authority commits another event. A historical tip can verify an older export but cannot authorize another request after the authority advances.

## Design and restore

```text
Task.design(encoder, reference, *, kind, name, ambient, score_index, cuts,
            n_screen, n_train, periods, lower=None, upper=None, unit=None,
            ttl_seconds=86400, minimum_gain='1/1000')
Task(encoder, plan, *, expected_id)
```

`design` reads a public reference and returns a `Task`. The constructor restores a saved plan using its independently retained ID. `task.plan` returns a copy suitable for JSON serialization. Keep the plan and its encoder stable for the whole trial.

| Parameter | Contract |
|---|---|
| `encoder` | A fixed callable with a stable `encoder_id`. Each input maps to a finite vector of constant width. |
| `reference` | A zero-argument callable yielding at least 18 ordered `(key, input, target)` triples with distinct keys and both event states. It must give the same records again at start. |
| `kind` | `"binary"` accepts exactly 0 or 1, including exact numeric strings. Convert booleans to integers. Omit range and unit. For `"regression"` provide finite `lower < upper` and a nonempty `unit`. The midpoint is the event and review threshold. |
| `ambient` | Number of leading features available to the comparator, from 1 through the encoder width. |
| `score_index`, `cuts` | Zero-based feature index and one to three strictly increasing finite numeric cuts. |
| `n_screen`, `n_train` | Fixed integer cohort sizes, each at least 2. A valid size may still yield inconclusive evidence. |
| `periods` | One to five uniquely named assessments in order. Each needs a fixed integer `n` of at least 2 and a policy. |
| `ttl_seconds` | Integer lifetime from 1 to 31,536,000 seconds, measured from a completed decision. |
| `minimum_gain` | Nonnegative per-record threshold for a paired expected cost advantage. A switch requires a strictly larger lower bound twice in succession. |

Use non-sensitive names. Supply exact strings for the policy. The three costs must be nonnegative with a positive total. Capacity is a fraction from zero to one.

```python
policy = dict(miss="5", false_alarm="1", review="1/10", capacity="9/20")
periods = [dict(name="initial", n=12000, policy=policy),
           dict(name="next", n=12000, policy=policy)]
```

## Start and assess

```text
task.start(reference, screen, training, *, screen_keys, train_keys, ledger,
           cohort, out, expected_id, disjoint=False, prior_keys=())
task.observe(track, rows, *, name, keys, expected_id)
task.inference(track, *, expected_id)
```

Pass each reader as a zero-argument callable. Each ordered roster must exactly match its reader's keys, including order and length. The [data guide](own-data.md) explains how to prepare inputs.

- `start` needs a new output directory path, a provisioned `PrivacyLedger`, a fresh cohort alias and the plan ID. Pass `disjoint=True` only after verifying the privacy units. Use `prior_keys` to register earlier identities that must be excluded from protected releases. A negative or inconclusive screen returns a stopped track without reading training measurements.
- `observe` needs the current tip and the next registered period. Its event contains `action`, `event_id`, `focus`, `passed` and `reports`. If `focus` is `None`, no head has been selected. Otherwise `event["reports"][event["focus"]]["certificates"]` gives its nine results. Check current authorization separately.
- `inference` creates a guarded sender only for the current active tip. It raises `PermissionError` on an inactive or outdated authorization.

## Restore and verify

```text
Renewal.resume(*, out, ledger, plan_id)
track.status()
track.history()
track.export(path, *, expected_id)
verify_renewal(path, *, expected_id)
```

```python
ledger = PrivacyLedger(ledger_path, create=False)
track = Renewal.resume(out=track_path, ledger=ledger, plan_id=plan_id)
if track.status()["tip"] != trusted_tip:
    raise RuntimeError("Review the authority and retained tip before continuing")
track.export(new_export_path, expected_id=trusted_tip)
verified = verify_renewal(new_export_path, expected_id=trusted_tip)
```

`status()` records clock observations and can revoke access. `history()` checks evidence against the authority and refuses a run in `CHECKING`. `export` writes a new JSON file and refuses overwrite. `verify_renewal` accepts an export or a track directory and returns the reconstructed history. A verified record has `deployable=False`. See [verification](verification.md).

The lower-level entry points below are for integrations that perform their own reader validation. They omit the `Task` wrapper's binary-label checks. Direct observations bypass the delivery manifest.

```text
Renewal.start(encoder, plan, screen, training, *, reference_keys, screen_keys,
              train_keys, ledger, cohort, out, expected_id, disjoint=False,
              prior_keys=())
track.observe(encoder, rows, *, name, keys)
track.client(encoder, *, expected_id)
```

## Issue and decode one message

```text
Inference(track, encoder, *, expected_id)
api.message(raw, *, subject)
api.decode(symbol)
loopback(inference, *, token, port=0)
```

```python
api = task.inference(track, expected_id=trusted_tip)
symbol = api.message(local_input, subject=stable_input_token)
decision = api.decode(symbol)
score, review = decision.score, decision.flag
```

`symbol` is an integer starting at zero. A single draw supplies both the exact fractional score and the Boolean flag. `api.decode` checks current permission. A detached `api.decoder` contains a public score map and has no connection to revocation state. Match the symbol to the correct model version. See [privacy and transport](privacy.md) for the optional HTTP interface.

## Handling errors

| Signal | Response |
|---|---|
| `BudgetExceeded` or `LimitMismatch` | Stop. Resolve the identity or cap with the ledger operator. Both derive from `ValueError`, so catch them first. |
| `ValueError` or `TypeError` | Check the frozen plan, IDs, input schema, roster and encoder. |
| `PermissionError` | Withhold output. Inspect expiry, tip and assessment state. |
| `LedgerError`, file errors or reader interruption | Preserve the authority and evidence. Investigate before any further operation. |

An exception can follow a committed reservation. Never infer a refund from an absent response. See [monitoring and recovery](operations.md) for scheduled delivery, dashboard commands and fallback decisions.
