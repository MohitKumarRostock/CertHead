# Use your own data and frozen encoder

Start with a prediction task, a fixed local encoder and one score. For example, a frozen image classifier might give a defect probability for inspection. A fitted tabular model might give a score for a bounded measurement. Both need a predefined target, a public comparison rule and disjoint records for fitting and assessment.

The worked CSV recipe below uses two features per item and a delayed meter reading. The image example illustrates an adapter choice and has no evaluation result here.

## Choose an encoder

**Model-agnostic** means that the head can work with features from different encoder architectures. Each call must operate on one record and return a fixed number of finite values in a stable order. Fix the representation, weights, preprocessing, feature selection and cutpoints independently of the protected records.

| Starting point | Adapter | What to supply |
|---|---|---|
| Numeric features | `IdentityEncoder` | An ordered vector, as in the CSV recipe below |
| Local feature function | `CallableEncoder` | A fixed function, as in the [bearing tutorial](tutorial.md) |
| Prefit scikit-learn estimator | `SklearnEncoder` | A fitted transformer or classifier with `transform` or `predict_proba` |
| Local ONNX model | `ONNXEncoder` | A self-contained graph, its SHA-256 digest and preprocessing for one record |
| PyTorch or a text or vision transformer | `TorchEncoder` or `TransformerEncoder` | A dedicated local model and its preprocessing. These experimental adapters freeze the supplied model in place. |

External models require their respective libraries and locally available weights. The [adapter source](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/adapters.py) gives the exact interfaces. For instance, a prefit classifier that lists the event class second can supply two probabilities.

```python
from certhead import SklearnEncoder

# fitted_classifier and sample are supplied by the local application.
encoder = SklearnEncoder(fitted_classifier, method="predict_proba",
                         encoder_id="inspection-probabilities-v1")
probabilities = encoder(sample)
```

Check the class order on public examples. In this illustration `score_index=1` selects the second probability. The scheduled nine-check profile splits one chosen score into two to four intervals. A change to the encoder or class ordering requires a new design. A certificate for the adapted head gives no assurance about how the encoder itself was trained.

<a id="define-the-task-before-collecting-private-results"></a>

## Define the task before accessing protected records

Choose a stable privacy unit, a target and a review decision. For the example below the unit is one item, the target is output clipped to 0–1,000 kW and predictions of at least 500 kW request review. The current profile uses the midpoint of the declared range. Establish that the event, the clipping rule and the comparison method make sense at your site.

Prepare five disjoint groups. Use the same opaque item identity everywhere. Changing a prefix or renaming a file cannot make a repeated item independent.

| Group | When it is read | Purpose |
|---|---|---|
| Public reference | During design and again at startup | Define the benchmark and the public part of the fit |
| Screen | Once after committing the plan | Assess whether fitting may proceed |
| Training | Only after a positive screen | Fit and lock the candidate heads |
| Assessment | Once per scheduled labeled batch | Determine which certificates hold |
| Service | After live approval | Send at most one randomized message per new input |

Keep cohort membership fixed independently of protected values. Prepare separate ordered rosters of stable IDs for screen, training and each assessment. A repeated person, machine or production lot may require a stronger privacy definition than one row. Review [privacy assumptions](privacy.md) before committing.

## Supply a lazy reader

The function `csv_rows` in `examples/first_task.py` accepts this exact header and column order. These two invented rows illustrate the format only.

```csv
id,ambient,signal,target
item-a,3,10.4,215.6
item-b,2,13.2,796.2
```

Each row yields a triple of stable ID, input and target. The encoder receives only the two input values. Keep targets, post-outcome measurements and identifiers out of its input. Each roster has one ID per line, no header, in the same order as its CSV.

Run the snippets from the source directory in a trusted local application. Store the data outside the repository. Use a site-controlled location for `private` and replace the illustrative parameters with a design justified by public data.

```python
from pathlib import Path
from certhead import IdentityEncoder, PrivacyLedger, Task
from examples.first_task import csv_rows

private = Path.home() / "certhead-site"

def rows(role):
    return lambda: csv_rows(private / (role + ".csv"))

def roster(role):
    return (private / (role + ".ids")).read_text(encoding="utf-8").splitlines()

encoder = IdentityEncoder("site-v1-ambient-then-signal")
screen_ids = roster("screen")
train_ids = roster("train")
batch_ids = roster("batch1")
policy = dict(miss="3", false_alarm="1", review="1/10", capacity="9/20")
task = Task.design(
    encoder, rows("reference"), kind="regression", name="Output estimate",
    lower=0, upper=1000, unit="kW", ambient=1, score_index=1, cuts=[12],
    n_screen=len(screen_ids), n_train=len(train_ids),
    periods=[dict(name="batch1", n=len(batch_ids), policy=policy)],
    ttl_seconds=86400,
)
```

The benchmark uses the first feature. The challenger uses the second feature, indexed from zero. The illustrative costs charge 3 units per miss, 1 per false alarm and 0.1 per review. The limit is 450 expected reviews per 1,000 items. A single batch gives one assessment and no renewal opportunity.

For a binary task, set `kind="binary"`, omit `lower`, `upper` and `unit`, and supply labels equal to 0 or 1. For embeddings, use a frozen local encoder returning an ordered vector of finite numbers. Bind its weights, preprocessing and feature order to a versioned `encoder_id`. A matching ID alone cannot verify the weights. Keep the same encoder through design, training, assessment and service.

## Start once and assess only when labels are ready

Save `task.plan` and record `task.plan_id` independently before protected access. The application must supply the trusted plan ID as `approved_id`, a stable unused cohort account as `cohort_id` and an existing trusted ledger. The following assumes that authorized staff have verified the rosters against current and earlier trials. The `disjoint=True` declaration records that decision. The software catches identical registered keys but cannot deduplicate aliases.

```python
ledger = PrivacyLedger(private / "authority.sqlite", create=False)
track = task.start(
    rows("reference"), rows("screen"), rows("train"),
    screen_keys=screen_ids, train_keys=train_ids,
    ledger=ledger, cohort=cohort_id, out=private / "trial",
    expected_id=approved_id, disjoint=True,
)
initial = track.status()
```

Retain `initial["tip"]` through a trusted channel. If the screen stopped the run, leave the other data closed. Only enter the following step when the expected tip is available as `saved_tip` and the scheduled delivery is complete.

```python
if initial["state"] == "PENDING":
    event = task.observe(
        track, rows("batch1"), name="batch1",
        keys=batch_ids, expected_id=saved_tip,
    )
    new_tip = event["event_id"]
    track.export(private / "batch1-evidence.json", expected_id=new_tip)
```

Save the new tip independently. This code illustrates one completed delivery. For delayed labels, use the [operational guide](operations.md) to register windows and poll readiness.

## Inspect the assessment

After a completed assessment, check the result for the selected head. An assessment can return reports without selecting any head. Preserve the exact endpoints for later review.

```python
if event["focus"] is None:
    print("Withhold predictions", event["action"])
else:
    report = event["reports"][event["focus"]]
    for name, check in report["certificates"].items():
        print(name, check["status"], check["lower"], check["upper"])
```

A selected head may have become unavailable since the assessment. Obtain permission for each request through the guarded sender in the [API reference](api.md). Do not use a report as a substitute for that check.

## Decide what to do next

- **Active.** Request a client for the current trusted event ID. Only the randomized symbol may cross the prediction boundary. Use the same symbol for both score and flag.
- **Inconclusive.** Inspect which bounds straddle a requirement. Use the next predeclared disjoint batch if one remains. Otherwise design a new study with fresh data.
- **Suspended or expired.** Block serving. Historical evidence cannot restore permission.
- **Interrupted.** Protect the ledger and trial directory. A reservation may already be spent. Never reset the ledger or replay a protected batch to obtain a more favorable result.

The [API reference](api.md) describes client calls and the [verification guide](verification.md) explains independent replay.
