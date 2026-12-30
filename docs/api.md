<a id="python-api"></a>

<a id="how-to-use-certhead-from-python"></a>

# Privacy and risk assessment in Python

CertHead supports two decisions. A team evaluating a service can test whether a rule for seeking assistance meets its privacy, risk and cost limits. A team evaluating a model can check whether it qualifies to make predictions on a trial basis.

| Decision | Python interface | Scope |
| --- | --- | --- |
| When to ask for assistance | `certhead.joint` | An offline assessment of a specified rule. The calculation grants no permission to operate a service. |
| Whether a model may predict | `Task`, `Renewal` and `Inference` | Training, evaluation and checks of current authorization. During this **shadow evaluation**, trial predictions cannot influence the existing decision process. |

<a id="joint-assessment-of-an-intervention"></a>

<a id="does-the-rule-for-requesting-help-meet-the-requirements"></a>

## Assessment of a rule for requesting help

Two sources may each have a low failure rate and still fail on exactly the same requests. A call helps only when the alternative can supply a useful answer in time. Even when the request text stays local, the call can reveal that evidence was missing.

The `certhead.joint` module in v2.2.0 separates evidence about the service from the requirements it must meet.

- The **case** describes the population, how often errors and missing answers can coincide, how the service selects a request for assistance and how often assistance can arrive late.

- The **agreement** specifies what the recipient observes, the largest permitted ratio between observation probabilities, and additional charges per request and per call.

**Illustration with synthetic evidence.** In a batch of five requests, the rule can call for help with at most one. The example uses `joint.issue` to produce a decision and a record of the calculation. The function `joint.verify` checks that record against both original inputs.

```python
from certhead import joint

case = joint.example("tighter")
terms = joint.example("terms")
record = joint.issue(case, terms)
receipt = joint.verify(case, terms, record)
print(receipt["verified"], receipt["status"], receipt["factor"])
```

The program prints `True supported 17/8`. These three values describe verification, the decision and the calculated privacy factor respectively.

- `True` means the verifier reproduced the calculation from these inputs.

- `supported` means the proposed rule meets the stated requirements for every distribution consistent with the evidence.

- `17/8` is the largest factor by which an instruction can become more likely when the primary answer to one request changes from available to missing, or vice versa.

The recipient sees only which request is selected or that the service makes no call. The bound does not cover prompt text, answer text or repeated disclosures.

<a id="which-functions-read-and-check-the-evidence"></a>

### Evidence, assumptions and verification functions

| Function | Inputs and result |
|---|---|
| `joint.example(name)` | Returns a new copy of a synthetic example. The cases `tighter` and `separate` differ in how often both sources may lack an answer. The agreements `terms` and `supplier` differ in what the recipient sees. |
| `joint.load(path)` | Reads a UTF-8 JSON file of at most 1 MiB. Probabilities and charges use strings for fractions in lowest terms, such as `"1/8"`. Duplicate fields and floating-point literals are invalid. |
| `joint.issue(case, terms)` | Creates and checks a record containing the decision, the privacy calculation and evidence that the reported limits follow from the inputs. |
| `joint.verify(case, terms, record)` | Checks the record against the case and agreement. A mismatch raises `ValueError`. The returned receipt gives the decision in `status` and the privacy result in `privacy_met`. |
| `joint.from_census(req, mode, cap=None)` | Converts public counts for a whole population into a case. The choice of `joint`, `separate`, `marginal` or `bounded` specifies how errors can coincide with missing answers. Only `bounded` takes `cap`, a limit on absolute covariance. |
| `joint.dependence_limit(case, terms)` | Finds how far a common limit on absolute covariance can increase while the evidence still supports the rule. The case must allow zero covariance between the error and each absence indicator in both groups. The field `inclusive` tells whether a finite boundary qualifies. The chosen conditions need a new verified record. |
| `joint.verify_prior(request, term, record)` | Checks a previous comparison of aggregate data under its original assumptions. This requires the original request, agreement and record. |

**Interpreting covariance.** If errors and missing answers were independent, their joint probability would equal the product of their individual probabilities. Covariance is the actual joint probability minus that product. A bound on absolute covariance limits deviations in either direction.

<a id="what-does-a-verified-decision-mean"></a>

### Interpretation of a verified decision

A record can verify even when it rules out the proposed intervention. The `status` field distinguishes three outcomes.

- **Supported** means the privacy condition holds and every distribution consistent with the evidence meets the risk and cost requirements.
- **Unresolved** means privacy holds, but some distributions meet the other requirements and some do not.
- **Excluded** means the privacy condition fails or no distribution consistent with the evidence meets the risk and cost requirements.

Invalid inputs yield no decision. The [guide to joint assessment](joint.md) gives numerical examples and the conditions behind them.

Verification checks consistency. It cannot establish that the inputs are genuine or that the proposed recipient sees only the events in the agreement. A reviewer needs the case and agreement from a trusted source and a complete account of what the recipient can observe.

<a id="prediction-with-a-fixed-encoder"></a>

<a id="how-to-train-and-evaluate-a-prediction-model"></a>

## Training and evaluation of a prediction model

In versions 2.1.0 and 2.2.0, a fixed **encoder** converts an input into numbers called features. A **prediction head** is a model trained to predict an outcome using one selected feature. The [worked example](quickstart.md) predicts either a category or a numerical value within a specified range.

- `Task` defines the problem, trains candidate models and evaluates them.

- `Renewal` keeps the evaluation history and controls authorization.

- `Inference` checks authorization each time the application generates a randomized message or converts a message into a prediction.

In these examples, `task` is a `Task` object and `track` is the `Renewal` object that manages its run. Parameters after `*` in a function signature require named arguments.

```python
from certhead import Task, Renewal, Inference, PrivacyLedger, loopback, verify_renewal
from certhead.monitor20 import commit, poll
```

<a id="which-identifier-goes-where"></a>

<a id="which-identifier-does-each-function-require"></a>

## Identifiers for plans, results and data deliveries

A reviewer needs to know which plan governed the run, which results were current and which records belonged to each evaluation. The **plan** defines the task and schedule. The **history** records each decision, so its identifier changes after every evaluation. The **delivery manifest** identifies the records in each batch and the time window for starting its evaluation.

| Identifier | Source | Use |
|---|---|---|
| Plan ID | `task.plan_id` | Supply this ID to restore a task, start or resume a run, or open the dashboard. |
| Current history ID (`tip`) | `track.status()["tip"]` at startup and `event["event_id"]` after each evaluation | Supply this ID to evaluate the next dataset, request a prediction, export results or verify the corresponding history. |
| Delivery manifest ID | Second return value of `commit` | Supply this ID to `poll` to verify the delivery schedule. |

The application needs trusted copies of the identifiers outside the files they verify. After each evaluation, the returned history ID replaces the previous one for new requests. An earlier ID still verifies its matching export.

<a id="design-and-restore"></a>

<a id="define-or-restore-a-prediction-task"></a>

<a id="how-to-define-a-task-or-restore-a-saved-plan"></a>

## Defining and restoring a prediction task

The task design sets the reference model, the features available to each candidate and the conditions for evaluation. These choices must precede access to protected records.

```text
Task.design(encoder, reference, *, kind, name, ambient, score_index, cuts,
            n_screen, n_train, periods, lower=None, upper=None, unit=None,
            ttl_seconds=86400, minimum_gain='1/1000')
Task(encoder, plan, *, expected_id)
```

`Task.design` reads the public reference data and returns a `Task`. The `task.plan` property gives a copy of the plan suitable for saving as JSON. The second signature restores the task from the same encoder, the saved plan and the trusted plan ID. It checks both the plan ID and the encoder’s recorded identifier.

| Parameter | Meaning and requirements |
|---|---|
| `encoder` | A function converts one input into a list of finite numbers. Its `encoder_id`, feature count and feature order must stay fixed. |
| `reference` | A function with no arguments supplies at least 18 records in the form `(key, input, target)`. Keys must be distinct. Positive and negative cases must both occur. The reader must supply the same records in the same order when the run starts. |
| `kind` | For `"binary"`, labels must equal 0 or 1. Exact numeric strings are valid. Boolean labels require conversion to integers. The arguments `lower`, `upper` and `unit` are omitted. For `"regression"`, the two bounds must be finite with `lower < upper` and `unit` must be nonempty. A target at or above the midpoint counts as positive. A prediction at or above it triggers review. |
| `name` | Supply a nonempty task name that contains no sensitive information. |
| `ambient` | The reference model uses the first `ambient` features. This integer can range from 1 to the total number of features. |
| `score_index`, `cuts` | `score_index` selects the candidate models’ feature, counting from zero. The list `cuts` gives one to three finite thresholds in increasing order, with no ties. A value equal to a threshold belongs to the interval above it. |
| `n_screen`, `n_train` | The screening and training sets each require an integer count of at least 2 records. Small samples may leave the evidence inconclusive. |
| `periods` | Provide one to five scheduled evaluations. Each requires a distinct `name`, a `policy` and an integer sample size `n` of at least 2. |
| `ttl_seconds` | Permission to predict lasts at most this many seconds after the recorded decision. The value must be an integer from 1 to 31,536,000. |
| `minimum_gain` | This nonnegative threshold controls model replacement. The candidate and the current model are compared on the same records. The lower bound on expected saving per record must exceed the threshold in two consecutive evaluations with identical cost weights. |

The `policy` assigns costs to a missed positive case (`miss`), a false alarm (`false_alarm`) and a review (`review`). All costs use the same unit. They must be nonnegative and at least one must be positive. The parameter `capacity` lies between 0 and 1 inclusive. It limits the fraction of cases flagged for review on average. An individual batch can exceed that fraction.

Here the two evaluations use separate sets of 12,000 records each. Both apply the same costs and a review limit of 9/20 (45%) on average. The strings keep the fractions exact.

```python
policy = dict(miss="5", false_alarm="1", review="1/10", capacity="9/20")
periods = [dict(name="initial", n=12000, policy=policy),
           dict(name="next", n=12000, policy=policy)]
```

<a id="start-and-assess"></a>

<a id="train-and-evaluate"></a>

<a id="screening-training-and-evaluation"></a>

<a id="when-does-the-software-read-the-data"></a>

## Access to training and evaluation records

The initial check, called **screening**, asks whether the potential gain justifies training. CertHead leaves the training records unread if the evidence does not justify proceeding.

```text
task.start(reference, screen, training, *, screen_keys, train_keys, ledger,
           cohort, out, expected_id, disjoint=False, prior_keys=())
task.observe(track, rows, *, name, keys, expected_id)
task.inference(track, *, expected_id)
```

Each data reader takes no arguments. Its records must have exactly the supplied identifiers in the same order. The [data guide](own-data.md) shows the file layout and how to defer access until the data are needed.

- `start` reads the public reference data and screens for potential improvement. A result of `RETAIN` or `INCONCLUSIVE` ends the run before the training data are opened. The returned object manages the run.
- `observe` evaluates the next scheduled set of records with known outcomes. It requires the current history ID. The returned event contains the decision (`action`), the new ID (`event_id`) and all candidate results (`reports`).
- `inference` returns a client for predictions only while authorization is active and the history ID is current. An outdated ID or expired authorization raises `PermissionError`.

Starting a run requires the trusted plan ID, a new output directory and a `PrivacyLedger` database that records how much privacy budget has been used. The account identifier (`cohort`) must be unused. The argument `prior_keys` excludes records from earlier studies. Setting `disjoint=True` requires prior confirmation that the protected datasets have no records in common.

In an evaluation event, `focus` is either a candidate index or `None`. With an index, `event["reports"][event["focus"]]` gives the number of requirements met (`passed`) and the nine individual results (`certificates`). A candidate in this report can still lack permission to predict.

<a id="restore-and-verify"></a>

<a id="resume-a-run-and-verify-its-recorded-decisions"></a>

<a id="how-to-resume-a-run-and-check-its-history"></a>

## Restoring a run and checking its history

A saved history allows a reviewer to reconstruct earlier decisions. Resuming a run also requires the database that records privacy use and current authorization.

```text
Renewal.resume(*, out, ledger, plan_id)
track.status()
track.history()
track.export(path, *, expected_id)
verify_renewal(path, *, expected_id)
```

Here `ledger_path` points to the existing privacy database and `track_path` to the run directory. The values `plan_id` and `trusted_tip` come from separately stored copies of the plan and history identifiers. The example checks the current history before saving it to a new file, `export_path`.

```python
ledger = PrivacyLedger(ledger_path, create=False)
track = Renewal.resume(out=track_path, ledger=ledger, plan_id=plan_id)
if track.status()["tip"] != trusted_tip:
    raise RuntimeError("Review the authority and retained tip before continuing")
track.export(export_path, expected_id=trusted_tip)
verified = verify_renewal(export_path, expected_id=trusted_tip)
```

`status()` reads the current permission to predict and records the observed time. It can revoke authorization if the clock moves backwards or the authorization expires.

`history()` checks saved results against the authorization database. During `CHECKING`, an evaluation is in progress or was interrupted, so access is blocked. The `export` method writes the history to JSON and refuses to overwrite an existing file.

`verify_renewal` repeats the recorded decisions from an export or run directory. Even a verified history has `deployable=False`. Only the active service can check current authorization. The [verification guide](verification.md) describes the calculations.

<a id="when-the-application-manages-its-own-data-checks"></a>

### Data checks performed by the application

The lower-level methods below require the application to validate readers and enforce binary labels of 0 or 1. `Task` checks those labels automatically. Neither `track.observe` nor `task.observe` checks when a batch arrived. The `poll` function handles that check.

```text
Renewal.start(encoder, plan, screen, training, *, reference_keys, screen_keys,
              train_keys, ledger, cohort, out, expected_id, disjoint=False,
              prior_keys=())
track.observe(encoder, rows, *, name, keys)
track.client(encoder, *, expected_id)
```

<a id="issue-and-decode-one-message"></a>

<a id="generate-and-decode-one-randomized-message"></a>

<a id="how-one-message-produces-a-score-and-a-review-decision"></a>

## One message for both prediction and review

A second randomized message could disclose more about the same input. Instead, the receiver obtains both the score and the decision to request review from a single message. The application supplies one input (`local_input`) and a stable identifier for it (`stable_input_token`).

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

Before encoding, `api.message` records the privacy charge for `stable_input_token`. The token must consistently identify the same input within the local database.

The integer `symbol` selects a possible score, counting from zero. The receiver returns an exact fraction (`decision.score`) and a Boolean indicating whether to request review (`decision.flag`). A classification score lies between 0 and 1. A regression score uses the target units.

`api.decode` checks authorization on every call. A saved copy of `api.decoder` can still turn a message into a score after permission expires. The application must prevent use of such copies after revocation and pair each message with the model that generated it. The [privacy and transport guide](privacy.md) describes the optional local HTTP interface.

<a id="handling-errors"></a>

<a id="what-to-check-after-an-error"></a>

## Recovery after an error

| Exception | Response |
|---|---|
| `BudgetExceeded` or `LimitMismatch` | Stop the operation. The database operator should check whether the requested charge exceeds the budget or uses a different limit for the same identifier. Catch these exceptions before their parent class, `ValueError`. |
| `ValueError` or `TypeError` | Check the plan, identifiers, input format, record order and encoder against the task definition. |
| `PermissionError` | Withhold the prediction. Check the expiry time, current history ID and evaluation status. |
| `LedgerError`, file errors or an interrupted read | Preserve the database and run directory. Check the recorded charges and determine which operations completed before proceeding. |

A timeout can occur after the database has charged the privacy budget. The application should follow the site’s alternative procedure while the operator checks the charge. An automatic retry could exceed the [single-message privacy budget](privacy.md). One charged message uses the input’s full allowance.

The [monitoring and recovery guide](operations.md) explains delivery schedules, dashboard commands and the conditions for resuming predictions.
