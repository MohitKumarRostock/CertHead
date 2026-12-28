# Python API

`Task` defines the prediction problem, trains candidate models and evaluates them. `Renewal` records the history of scheduled evaluations and controls authorization. `Inference` checks that a model has current authorization before generating a randomized message or decoding a prediction. The [quickstart](quickstart.md) provides a runnable example.

The following examples use `task` for a `Task` instance and `track` for the `Renewal` instance that manages the run. Arguments that follow `*` in a function signature must be passed by name.

```python
from certhead import Task, Renewal, Inference, PrivacyLedger, loopback, verify_renewal
from certhead.monitor20 import commit, poll
```

<a id="which-identifier-goes-where"></a>

## Which identifier does each function require?

The plan defines the prediction task and evaluation schedule. The run history records the results of screening, training and evaluation. The delivery manifest specifies when each evaluation can begin and identifies the records expected in each batch.

| Identifier | Source | Use |
|---|---|---|
| Plan ID | `task.plan_id` | Supply this ID to restore a task, start or resume a run, or open the dashboard. |
| Current history ID (`tip`) | `track.status()["tip"]` at startup and `event["event_id"]` after each evaluation | Supply this ID to evaluate the next dataset, request a prediction, export results or verify the corresponding history. |
| Delivery manifest ID | Second return value of `commit` | Supply this ID to `poll` to verify the delivery schedule. |

Store the identifiers separately from the files they verify. After each evaluation, save the history ID returned by that evaluation. An earlier ID can verify the corresponding export. A prediction request requires the current ID.

<a id="design-and-restore"></a>

## Define or restore a prediction task

```text
Task.design(encoder, reference, *, kind, name, ambient, score_index, cuts,
            n_screen, n_train, periods, lower=None, upper=None, unit=None,
            ttl_seconds=86400, minimum_gain='1/1000')
Task(encoder, plan, *, expected_id)
```

`Task.design` reads the public reference data and returns a `Task`. The property `task.plan` returns a copy of the plan that can be saved as JSON. To restore the design, pass the fixed encoder, the saved plan and the trusted plan ID to the `Task` constructor. The constructor verifies the plan ID and checks that the encoder identifier matches the one recorded in the plan.

| Parameter | Meaning and requirements |
|---|---|
| `encoder` | A fixed callable maps one input to a vector of finite features. The number and order of the features and the value of `encoder_id` must remain fixed. |
| `reference` | A callable that takes no arguments must yield at least 18 ordered `(key, input, target)` triples with distinct keys. The data must include both positive and negative cases. At startup, the reader must return the same records in the same order. |
| `kind` | For `"binary"`, supply labels equal to 0 or 1. Exact numeric strings are accepted. Convert Boolean values to integers and omit `lower`, `upper` and `unit`. For `"regression"`, supply finite bounds with `lower < upper` and a nonempty `unit`. A target at or above the midpoint counts as positive. A prediction at or above the midpoint triggers review. |
| `name` | Supply a nonempty task name that contains no sensitive information. |
| `ambient` | The public reference model uses the first `ambient` features. The integer `ambient` must be between 1 and the number of encoder features, inclusive. |
| `score_index`, `cuts` | `score_index` selects the feature for the candidate models. Indexing starts at zero. Supply one to three strictly increasing finite thresholds in `cuts`. A value equal to a threshold belongs to the interval above it. |
| `n_screen`, `n_train` | Specify the numbers of records for screening and training. Each must be an integer of at least 2. The minimum accepted sample size does not ensure a conclusive result. |
| `periods` | Provide one to five scheduled evaluations. Each requires a distinct `name`, a `policy` and an integer sample size `n` of at least 2. |
| `ttl_seconds` | The authorization lifetime begins when the decision is recorded. Specify an integer from 1 to 31,536,000 seconds. |
| `minimum_gain` | Specify a nonnegative threshold for replacing the current model. The lower bound on the candidate’s expected cost saving per record relative to the current model must exceed this threshold in two consecutive paired evaluations with identical cost weights. |

For each evaluation, specify the costs of missing a positive case (`miss`), raising a false alarm (`false_alarm`) and reviewing a case (`review`). The costs must use the same units, be nonnegative and have a positive sum. The value of `capacity` must be between 0 and 1, inclusive. It limits the expected fraction of all cases flagged for review.

The example uses two disjoint evaluation sets of 12,000 records each. Both have the same cost weights and a limit of 9/20 (45%) on the expected fraction flagged. Exact numeric strings preserve the stated fractions.

```python
policy = dict(miss="5", false_alarm="1", review="1/10", capacity="9/20")
periods = [dict(name="initial", n=12000, policy=policy),
           dict(name="next", n=12000, policy=policy)]
```

<a id="start-and-assess"></a>

<a id="train-and-evaluate"></a>

## Screening, training and evaluation

```text
task.start(reference, screen, training, *, screen_keys, train_keys, ledger,
           cohort, out, expected_id, disjoint=False, prior_keys=())
task.observe(track, rows, *, name, keys, expected_id)
task.inference(track, *, expected_id)
```

Each data reader is a callable that takes no arguments. The keys returned by the reader must match the supplied list of record identifiers in number, value and order. The [data guide](own-data.md) describes the input format.

- `start` returns the object that manages the run. Supply the trusted plan ID, an output directory that does not yet exist, a `PrivacyLedger` database and an unused account identifier (`cohort`). Use `prior_keys` to exclude records from earlier studies. Set `disjoint=True` only after confirming that no protected record occurs in multiple datasets. If screening returns `RETAIN` or `INCONCLUSIVE`, the run stops before the training reader opens.
- `observe` requires the current history ID and the next scheduled set of labeled records. The returned event gives the decision (`action`), the history identifier (`event_id`) and the results for all candidates (`reports`). The field `focus` contains the index of the model under consideration, or `None` if there is no such model. When the index is present, `passed` counts the requirements that model met. Its nine results appear in `event["reports"][event["focus"]]["certificates"]`.
- `inference` returns a client only if the supplied history ID matches the current history and authorization is active. If the ID has been superseded or authorization has lapsed, the call raises `PermissionError`.

<a id="restore-and-verify"></a>

## Resume a run and verify its recorded decisions

```text
Renewal.resume(*, out, ledger, plan_id)
track.status()
track.history()
track.export(path, *, expected_id)
verify_renewal(path, *, expected_id)
```

In this example, `ledger_path` identifies the existing privacy database and `track_path` identifies the run directory. Supply the trusted plan and history identifiers as `plan_id` and `trusted_tip`. Choose an unused filename for `export_path`. The example checks the history ID before exporting and verifying the run.

```python
ledger = PrivacyLedger(ledger_path, create=False)
track = Renewal.resume(out=track_path, ledger=ledger, plan_id=plan_id)
if track.status()["tip"] != trusted_tip:
    raise RuntimeError("Review the authority and retained tip before continuing")
track.export(export_path, expected_id=trusted_tip)
verified = verify_renewal(export_path, expected_id=trusted_tip)
```

`status()` reads the current authorization state and records the observed time. It can revoke authorization if the clock moves backwards or the authorization expires. `history()` checks the saved results against the authorization database and refuses access while the state is `CHECKING`. The `export` method writes the history to JSON and refuses to overwrite an existing file.

`verify_renewal` reconstructs the recorded decisions from an export or run directory. A verified history has `deployable=False` because verification cannot authorize predictions. The [verification guide](verification.md) describes which calculations the verifier checks.

When using the lower-level methods below, the application must validate the data readers and enforce binary labels of 0 or 1. `Task` performs the label check automatically. Both `track.observe` and `task.observe` bypass the time and delivery checks performed by `poll`.

```text
Renewal.start(encoder, plan, screen, training, *, reference_keys, screen_keys,
              train_keys, ledger, cohort, out, expected_id, disjoint=False,
              prior_keys=())
track.observe(encoder, rows, *, name, keys)
track.client(encoder, *, expected_id)
```

<a id="issue-and-decode-one-message"></a>

## Generate and decode one randomized message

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

Here, `local_input` contains the measurements for one prediction. The value of `stable_input_token` must identify that input consistently within the local privacy database. Before encoding the input, `api.message` records the privacy charge for this token.

The device sends a single randomized integer, `symbol`, which indexes the possible scores starting at zero. The receiver maps the integer to an exact fractional score and a Boolean review flag. Both outputs use the same draw. A classification score lies between 0 and 1. A regression score uses the specified target units.

`api.decode` checks current authorization. A saved copy of `api.decoder` can map a message to a score even after authorization lapses. The application must prevent use of such copies after revocation. Decode each message with the model that generated it. See [privacy and transport](privacy.md) for the optional local HTTP interface.

## Handling errors

| Exception | Response |
|---|---|
| `BudgetExceeded` or `LimitMismatch` | Stop the operation. The database operator should check whether the requested charge exceeds the budget or uses a different limit for the same identifier. Catch these exceptions before their parent class, `ValueError`. |
| `ValueError` or `TypeError` | Check the plan, identifiers, input format, record order and encoder against the task definition. |
| `PermissionError` | Withhold the prediction. Check the expiry time, current history ID and evaluation status. |
| `LedgerError`, file errors or an interrupted read | Preserve the database and run directory. Check the recorded charges and determine which operations completed before proceeding. |

CertHead can record a privacy charge even if the application receives no response. If a prediction request times out, the application should follow the site’s alternative procedure and avoid an automatic retry. The operator should check whether the privacy ledger already records a charge for that input. Under the [single-message privacy budget](privacy.md), a charge for the authorized message exhausts the input’s allowance.

The [monitoring and recovery guide](operations.md) explains delivery schedules, dashboard commands and when to continue human review.
