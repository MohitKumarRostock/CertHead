<a id="python-api"></a>

<a id="how-to-use-certhead-from-python"></a>

# Privacy and risk assessment in Python

The choice of Python interface depends on the decision and the records to which it applies. A study can compare predictors on a fixed dataset, estimate risk in a population or assess a rule for obtaining evidence. A separate procedure governs scheduled prediction.

| Decision | Python interface | Scope |
| --- | --- | --- |
| Would a rule for retrieving evidence meet the operating requirements? | `certhead.joint` | An offline assessment of a specified rule. The result grants no permission to operate. |
| How much could a predictor improve? | [Four fitting functions](#population-and-fixed-pool-comparisons) | Risk and improvement in a population, a fixed sample, a fixed test set or an entire pool. |
| May the service issue a trial prediction? | `Task`, `Renewal` and `Inference` | Scheduled training, evaluation and authorization. In a **shadow evaluation**, the application records trial predictions while the existing procedure determines actual decisions. |

<a id="joint-assessment-of-an-intervention"></a>

<a id="does-the-rule-for-requesting-help-meet-the-requirements"></a>

<a id="assessment-of-a-rule-for-requesting-help"></a>

## Privacy and risk when obtaining evidence from a second source

A document review service judges whether a passage supports a claim. It returns the judgment with the original passage so that readers can check it. Two sites store the same judgment. If the first site lacks the passage, a timely response from the second may restore access to it. Contacting the second site incurs a charge and can reveal that the passage was missing.

In v2.2.0, the `certhead.joint` module assesses the rule that determines when to contact the second source. The calculation requires two inputs.

- The **case** describes the population of requests, how often errors and missing answers can coincide, how the service selects a request for consultation and how often the second source may respond late.

- The **agreement** specifies what the recipient observes and how much a change in one protected input may increase the probability of an observation. It also specifies additional charges per request and per contact with the second source.

**Illustration with synthetic evidence.** In each batch of five requests, the rule can select at most one for consultation. The function `joint.issue` produces a decision and a record of the calculation. The function `joint.verify` checks that record against the original case and agreement.

```python
from certhead import joint

case = joint.example("tighter")
terms = joint.example("terms")
record = joint.issue(case, terms)
receipt = joint.verify(case, terms, record)
print(receipt["verified"], receipt["status"], receipt["factor"])
```

The program prints `True supported 17/8`. The three entries report the verification result, the decision and the privacy factor.

- `True` means the verifier confirmed that the recorded result agrees with the case and agreement.

- `supported` means the proposed rule meets the stated requirements for every distribution consistent with the evidence.

- `17/8` is the largest factor by which the probability of any instruction can increase when the primary answer to one request changes from available to missing or from missing to available.

In this example, the recipient observes only an instruction identifying the selected request or indicating that the service selected none. The bound excludes prompt text, answer text and repeated disclosures.

<a id="which-functions-read-and-check-the-evidence"></a>

### Evidence, assumptions and verification functions

| Function | Inputs and result |
|---|---|
| `joint.example(name)` | Returns a new copy of a synthetic example. The cases `tighter` and `separate` differ in how often both sources may lack an answer. The agreements `terms` and `supplier` differ in what the recipient sees. |
| `joint.load(path)` | Reads a UTF-8 JSON file of at most 1 MiB. Probabilities and charges use strings for fractions in lowest terms, such as `"1/8"`. Duplicate fields and floating-point literals are invalid. |
| `joint.issue(case, terms)` | Creates and checks a record containing the decision, the privacy calculation and evidence that the reported limits follow from the inputs. |
| `joint.verify(case, terms, record)` | Checks the record against the case and agreement. A mismatch raises `ValueError`. The returned receipt gives the decision in `status` and the privacy result in `privacy_met`. |
| `joint.from_census(req, mode, cap=None)` | Converts public counts for a whole population into a case. The choice of `joint`, `separate`, `marginal` or `bounded` specifies how errors can coincide with missing answers. Only `bounded` takes `cap`, a limit on absolute covariance. |
| `joint.dependence_limit(case, terms)` | Finds the largest common bound on absolute covariance for which the rule retains support, or the limiting value if the boundary itself does not qualify. The case must permit zero covariance between the error indicator and each indicator of absence in both groups. The field `inclusive` indicates whether a finite boundary qualifies. The selected conditions require a new verified record. |
| `joint.verify_prior(request, term, record)` | Checks a previous comparison of aggregate data under its original assumptions. This requires the original request, agreement and record. |

**Interpretation of covariance.** If an error and a missing answer occur independently, the probability of observing both equals the product of their individual probabilities. The covariance of the two event indicators is their joint probability minus that product. Bounding the absolute covariance limits departures from independence in either direction.

<a id="what-does-a-verified-decision-mean"></a>

### Interpretation of a verified decision

Verification establishes that the record agrees with the supplied evidence and assumptions. The result may support the rule, leave its status unresolved or exclude it. The `status` field reports the outcome.

A distribution here consists of two group tables satisfying all evidence constraints. It qualifies only if the same tables pass all risk and cost requirements throughout the permitted operating range. The field `qualifying` reports `all`, `some` or `none` before the privacy test determines the final status.

- **Supported** means the privacy condition holds and every distribution consistent with the evidence meets the risk and cost requirements.
- **Unresolved** means the privacy condition holds and only some distributions consistent with the evidence meet the risk and cost requirements.
- **Excluded** means the privacy condition fails or no distribution consistent with the evidence meets the risk and cost requirements.

Invalid inputs yield no decision. The [guide to joint assessment](joint.md) gives numerical examples and the conditions behind them.

The reviewer must obtain the case and agreement from a trusted source and establish what the recipient can actually observe. The verifier cannot establish the authenticity of the inputs or detect disclosures omitted from the agreement.

<a id="prediction-with-a-fixed-encoder"></a>

<a id="how-to-train-and-evaluate-a-prediction-model"></a>

## Training and evaluation of a prediction model

A fixed **encoder** converts an input into numerical features. A **prediction head** uses those features to estimate an outcome. The same head can have different risks on a fixed test set and in the population from which those records were drawn.

<a id="population-and-fixed-pool-comparisons"></a>

### Population, fixed samples, holdouts and pools

The four fitting functions share three named arguments. The `encoder` extracts features. The public partition tree `tree` (`PublicTree`) groups inputs by feature values. The specification `contract` (`Contract`) defines the comparison family, privacy budgets, confidence level and acceptable risk. The study fixes all three independently of the protected records. Each record has the form `(stable_id, input, target)`. Identifiers are unique nonempty strings. For a fixed pool, the reader supplies these records one at a time by index.

| Function and extra arguments | Study design | Scope of the risk bounds |
|---|---|---|
| [`certhead.fit_and_certify`](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/core.py#L239) with `train` and `assessment` | Independent samples from the same population. Fitting ends before assessment begins. | Population risk. The bounds account for sampling and release noise. |
| [`certhead.fit_sample`](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/sample.py#L23) with `records` | One noisy count table supports both fitting and assessment. Simultaneous bounds cover every permitted head. | The supplied sample. Only the assessment budget is used. |
| [`certhead.fit_fixed_holdout`](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/holdout.py#L55) with `train` and `assessment` | The two sets are fixed and disjoint. The head is fitted before the software reads the test records. | The fixed test set. Coverage concerns noise in the test counts. |
| [`certhead.fit_pool`](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/pool.py#L48) with `pool_size`, `assessment_size`, `read_record` and `public` | A uniform sample without replacement supplies assessment counts. The remaining records form a training reserve. | The fixed pool. Coverage concerns the random partition and the assessment noise. |

The last three functions require binary targets, `layout="leaves"` and either `mode="probability"` or `mode="classification"`. The first mode evaluates squared error for a probability score. The second evaluates the frequency of incorrect labels. The population function also supports regression with targets in [0, 1].

**Interpreting the result.** Each function returns a `Bundle`. For a returned object named `bundle`, `bundle.certificate["scope"]` identifies the design. The `risk` entry reports whether the fitted head meets the risk limit. The `optimality` entry bounds the possible improvement from replacing that head. For example, an upper bound of 0.006 excludes a requested reduction of 0.01 within the specified family. The risk interval may still straddle the threshold for acceptable performance.

**Access to the reserve.** For `fit_pool`, `read_record(i)` retrieves only the indexed record. The public predictor (`public`) and positive requested gain (`Contract.gain`) are specified before sampling. Rule 0 uses the public predictor. Rule 2, the default, also considers a head fitted to the noisy assessment counts. It chooses the smaller upper bound on further improvement and breaks ties in favor of the public predictor. A bound strictly below the requested gain leaves the reserve unread.

The default comparison (`benchmark="finite"`) uses the specified finite family. The broader comparison (`benchmark="summaries"`) includes all private predictors on the permitted tree prunings. It requires a sufficiently complete decoder catalog and includes an allowance for rounding decoder scores. The [mathematical foundations](foundations.md#population-and-fixed-pool-guarantees) explain Theorem 5.1, Theorem 6.1 and Proposition 6.2. The [Covertype study](foundations.md#covertype-example) illustrates the training decision.

### Release mechanism and numerical precision

The [contract](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/contract.py) defaults to geometric noise on integer statistics. The [Laplace option](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/statistics.py#L52) rounds each noisy sum down to an integer in the units of the release. Both choices protect study records. The randomized message for a new input uses a separate privacy budget.

For population regression with geometric noise, `target_grid` defaults to 32. Rounding targets to the nearest multiple of 1/32 changes each target by at most 1/64. The [population bounds](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/population.py#L45) account for this rounding. The decoder grid controls the available prediction scores independently.

### Scheduled prediction

In versions 2.1.0 and 2.2.0, the scheduled procedure fits candidate heads to one selected feature. A candidate qualifies only if it meets [all nine requirements](certificates.md) in the same evaluation. The [worked example](quickstart.md) covers classification into two categories and estimation of a numerical value within a specified range.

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

CertHead uses three identifiers to distinguish the approved study design, the results available at a particular time and the records due for evaluation. The **plan** defines the task and schedule. The **history** records each decision, so its identifier changes after every evaluation. The **delivery manifest** identifies the records in each batch and the time window for starting its evaluation.

| Identifier | Source | Use |
|---|---|---|
| Plan ID | `task.plan_id` | Identifies the approved plan when restoring a task, starting or resuming a run, or opening the dashboard. |
| Current history ID (`tip`) | `track.status()["tip"]` at startup and `event["event_id"]` after each evaluation | Identifies the decision history when evaluating the next dataset, requesting a prediction, exporting results or verifying that history. |
| Delivery manifest ID | Second return value of `commit` | Allows `poll` to verify the delivery schedule. |

The application needs trusted copies of the identifiers stored separately from the files they verify. After each evaluation, subsequent requests use the new history ID. An earlier ID remains valid for verifying its corresponding export.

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
| `name` | A nonempty task name that contains no sensitive information. |
| `ambient` | The reference model uses the first `ambient` features. This integer can range from 1 to the total number of features. |
| `score_index`, `cuts` | `score_index` selects the candidate models’ feature, counting from zero. The list `cuts` gives one to three finite thresholds in increasing order, with no ties. A value equal to a threshold belongs to the interval above it. |
| `n_screen`, `n_train` | The screening and training sets each require an integer count of at least 2 records. Small samples may leave the evidence inconclusive. |
| `periods` | The schedule contains one to five evaluations. Each requires a distinct `name`, a `policy` and an integer sample size `n` of at least 2. |
| `ttl_seconds` | Permission to predict lasts at most this many seconds after the recorded decision. The value must be an integer from 1 to 31,536,000. |
| `minimum_gain` | This nonnegative threshold controls model replacement. The candidate and the current model are compared on the same records. The lower bound on expected saving per record must exceed the threshold in two consecutive evaluations with identical cost weights. |

The `policy` assigns costs to a missed positive case (`miss`), a false alarm (`false_alarm`) and a review (`review`). All costs must use the same unit and be nonnegative. At least one must be positive. The parameter `capacity` ranges from 0 to 1 inclusive and limits the expected fraction of cases flagged for review. An individual batch can exceed that fraction.

In this example, the two evaluations use separate sets of 12,000 records each. Both apply the same costs and a limit of 9/20 (45%) on the expected fraction sent for review. Representing fractions as strings preserves their exact values.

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

**Screening** is an initial assessment of whether the evidence of potential improvement justifies training. If screening ends the study, CertHead leaves the training records unread.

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

Starting a run requires the trusted plan ID, a new output directory and a `PrivacyLedger` database that tracks consumption of the privacy budget. The account identifier (`cohort`) must be unused. The argument `prior_keys` excludes records from earlier studies. The setting `disjoint=True` requires confirmation that the protected datasets have no records in common.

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

The privacy analysis covers one randomized message per authorized input. The receiver derives both the score and the review decision from that message because a second message could reveal additional information. The application supplies one input (`local_input`) and a stable identifier (`stable_input_token`).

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

Each invocation of `api.decode` checks current authorization. A saved copy of `api.decoder` can still convert a message into a score after permission expires. The application must prevent use of saved decoders after revocation and associate each message with the model that generated it. The [privacy and transport guide](privacy.md) describes the optional local HTTP interface.

<a id="handling-errors"></a>

<a id="what-to-check-after-an-error"></a>

## Recovery after an error

| Exception | Response |
|---|---|
| `BudgetExceeded` or `LimitMismatch` | The operation stops. The requested charge may exceed the budget or use a different limit for the same identifier. Exception handlers for these cases precede the one for their parent class, `ValueError`. |
| `ValueError` or `TypeError` | The application checks the plan, identifiers, input format, record order and encoder against the task definition. |
| `PermissionError` | The application withholds the prediction pending a check of the expiry time, current history ID and evaluation status. |
| `LedgerError`, file errors or an interrupted read | The recovery procedure preserves the database and run directory. The operator checks recorded charges and completed operations before resuming. |

A timeout can occur after the database records a charge. One charged message consumes the entire allowance for that input. An automatic retry could therefore exceed the [single-message privacy budget](privacy.md). The site’s alternative procedure applies while the operator checks the charge.

The [monitoring and recovery guide](operations.md) explains delivery schedules, dashboard commands and the conditions for resuming predictions.
