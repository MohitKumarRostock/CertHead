# Python API

This reference covers two CertHead interfaces. The first checks a fixed intervention against stated assumptions about privacy, risk and cost. The second trains and evaluates prediction heads with a fixed encoder and checks authorization during shadow evaluation.

## Joint assessment of an intervention

Version 2.2.0 provides `certhead.joint` for offline calculations. The **case** describes the population, bounds on how errors and absences coincide, the call rule and timing assumptions. The **agreement** specifies the recipient’s observation, the maximum probability ratio and the additional charges per request and per call.

The following example uses synthetic evidence. The program first issues a record and then verifies it against the case and agreement.

```python
from certhead import joint

case = joint.example("tighter")
terms = joint.example("terms")
record = joint.issue(case, terms)
receipt = joint.verify(case, terms, record)
print(receipt["verified"], receipt["status"], receipt["factor"])
```

The result is `True supported 17/8`. In this example the recipient observes only the instruction to call a position or skip the call. Across inputs that differ in one primary absence indicator, the largest probability ratio for an instruction is 17/8. The calculation does not cover prompt text, answer text or repeated disclosures.

| Function | Inputs and result |
|---|---|
| `joint.example(name)` | Returns a fresh synthetic example. The cases `tighter` and `separate` differ in the limit on simultaneous absence. The agreements `terms` and `supplier` differ in what the recipient observes. |
| `joint.load(path)` | Reads a UTF-8 JSON document of at most 1 MiB. Duplicate fields and floating-point literals are invalid. The specification uses reduced rational strings for probabilities and charges. |
| `joint.issue(case, terms)` | Computes and checks a record that includes the decision, the privacy calculation and evidence for each optimization result. |
| `joint.verify(case, terms, record)` | Checks the supplied evidence against both inputs. A mismatch raises `ValueError`. A valid receipt gives the decision in `status` and the privacy comparison in `privacy_met`. |
| `joint.from_census(req, mode, cap=None)` | Converts a public aggregate census into a case under a chosen dependence assumption. Modes are `joint`, `separate`, `marginal` and `bounded`. Only `bounded` requires an absolute covariance limit in `cap`. |
| `joint.dependence_limit(case, terms)` | Examines how a common bound on absolute covariance affects support. The case must admit zero covariance between the error and each absence indicator in both groups. Check `inclusive` at a finite boundary. A decision at the selected limit requires a new record and verification. |
| `joint.verify_prior(request, term, record)` | Verifies an earlier aggregate comparison under its original assumptions. Retain the original request, agreement and record together. |

A verified record has one of three outcomes.

- **Supported** means the privacy condition holds and every compatible distribution meets the risk and cost requirements.
- **Unresolved** means privacy holds and both passing and failing distributions exist.
- **Excluded** means privacy fails or no compatible distribution meets the risk and cost requirements.

Invalid inputs yield no decision. The [joint assessment guide](joint.md) gives the numerical examples and precise scope.

Verification cannot authenticate the inputs or authorize an intervention. Retain the independently obtained case and agreement alongside the record. Review the entire observation available to the recipient before interpreting a privacy result.

## Prediction with a fixed encoder

Versions 2.1.0 and 2.2.0 provide the following interfaces. `Task` defines the prediction problem, trains candidate models and evaluates them. `Renewal` records the scheduled evaluations and controls authorization. `Inference` checks authorization before generating a randomized message or decoding a prediction. The [worked example](quickstart.md) covers binary classification and bounded regression.

In the examples, `task` denotes a `Task` instance and `track` the `Renewal` instance for that run. Parameters after `*` in a function signature require named arguments.

```python
from certhead import Task, Renewal, Inference, PrivacyLedger, loopback, verify_renewal
from certhead.monitor20 import commit, poll
```

<a id="which-identifier-goes-where"></a>

## Which identifier does each function require?

The plan defines the task and its evaluation schedule. The history records screening, training and evaluation results. The delivery manifest identifies the records in each batch and the time window in which its evaluation may start.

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

The policy assigns costs to a missed positive case (`miss`), a false alarm (`false_alarm`) and a review (`review`). These costs must be nonnegative, use the same units and have a positive sum. The parameter `capacity` lies between 0 and 1 inclusive. It bounds the expected fraction of cases flagged for review. The realized number of reviews can exceed that expectation.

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
- `observe` takes the current history ID and the next scheduled set of labeled records. The returned event contains the decision (`action`), new history identifier (`event_id`) and results for all candidates (`reports`). The field `focus` is a candidate index or `None`. For an index, `event["reports"][event["focus"]]` gives the number of requirements met (`passed`) and all nine results (`certificates`).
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

The [monitoring and recovery guide](operations.md) explains delivery schedules, dashboard commands and the conditions for resuming predictions.
