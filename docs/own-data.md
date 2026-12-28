<a id="use-your-own-data-and-frozen-encoder"></a>

# Use a fixed encoder with your own data

An **encoder** maps an input to a vector of features. A **prediction head** uses one selected feature to make a task-specific prediction. CertHead fits the prediction head while the encoder remains fixed.

The worked example estimates power output from two sensor readings. A meter supplies the target value after the readings become available. A separate code example illustrates how a fitted image classifier can supply a defect score as a feature. The page reports no performance results for image classification.

## Choose an encoder

CertHead accepts different encoder architectures. Each call to an encoder must process one record and return the same number of finite numeric values in the same order. Choose the encoder weights, preprocessing steps, feature order, feature used for prediction and interval boundaries independently of the protected records.

| Input or model | Adapter | Required inputs |
|---|---|---|
| Numeric features | `IdentityEncoder` | The input is an ordered vector, as in the CSV example below. |
| Local feature extraction | `CallableEncoder` | A fixed function computes features locally, as in the [classification tutorial](tutorial.md). |
| Fitted scikit-learn estimator | `SklearnEncoder` | The estimator must implement `transform` or `predict_proba`. |
| Local ONNX model | `ONNXEncoder` | Supply a self-contained graph, its SHA-256 digest and preprocessing for one record. |
| PyTorch model, text transformer or vision transformer | `TorchEncoder` or `TransformerEncoder` | Supply a dedicated local model and its preprocessing. These experimental adapters freeze the parameters of the supplied model in place. |

For an external model, install its libraries and store the model weights locally. The [adapter source](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/adapters.py) specifies the interface for each encoder. In the example below, `fitted_classifier` is a binary classifier that returns one probability for each class. The application supplies the classifier and an input named `sample`.

```python
from certhead import SklearnEncoder

# fitted_classifier and sample are supplied by the local application.
encoder = SklearnEncoder(fitted_classifier, method="predict_proba",
                         encoder_id="inspection-probabilities-v1")
probabilities = encoder(sample)
```

Check the order of the class probabilities on public examples. If the second class represents a defect, `score_index=1` selects the probability assigned to that class. CertHead divides the selected feature into two to four intervals. Changing the encoder or class order requires a separate task design. The privacy guarantees for training the prediction head do not extend to the data used to train the encoder.

<a id="define-the-task-before-collecting-private-results"></a>

## Define the task before accessing protected records

The **privacy unit** for central differential privacy is one record. In the power example, each record describes one item. The target is measured power output clipped to the range from 0 to 1,000 kW. A measured output of at least 500 kW defines a positive case. A predicted output of at least 500 kW triggers review. The two thresholds equal the midpoint of the specified range.

Before adopting this example, check that the power range and the threshold of 500 kW represent the intended prediction task. Select a public reference model that represents the alternative against which to compare the candidate models. Assign each item a stable identifier that reveals no sensitive information. Use the same identifier wherever the item appears. Changing filenames or adding different prefixes can conceal repeated use of the same item.

The example uses five disjoint sets of records. Membership in each set must be independent of protected values.

| Dataset | When CertHead reads it | Purpose |
|---|---|---|
| Public reference | During design and again when the run starts | CertHead fits the reference model and computes public statistics for training. |
| Screening | Once after the plan is fixed | CertHead determines whether training may proceed. |
| Training | Only if screening permits training | CertHead fits the candidate heads and fixes their parameters. |
| Evaluation | Once for each scheduled set of labeled records | CertHead checks all nine requirements for each candidate. |
| Inference | Only while predictions are authorized | The device generates at most one authorized randomized message per input. |

Prepare separate ordered lists of identifiers for screening, training and each evaluation. If several records refer to one person, machine or production lot, protecting a single record may provide insufficient protection for the group of records. The [privacy assumptions](privacy.md) describe the scope of the record-level guarantee.

<a id="supply-a-lazy-reader"></a>

## Read each dataset only when needed

The function `csv_rows` in `examples/first_task.py` reads a CSV file with the header and column order shown below. The two synthetic rows illustrate the format. The public reference dataset must contain at least 18 records.

```csv
id,ambient,signal,target
item-a,3,10.4,215.6
item-b,2,13.2,796.2
```

Each row contains an identifier (`id`), a pair of sensor readings (`ambient`, `signal`) and the measured power output (`target`). The encoder receives only the two readings. Exclude the identifier, target and measurements made after the outcome from the input features. Each `.ids` file must list one identifier per line in the same order as the corresponding CSV file, without a header.

Run the code from the source directory on a trusted computer. Set `private` to a directory outside the repository and under the site’s control. Store the public data in `reference.csv`. For each of `screen`, `train` and `batch1`, prepare an identifier list with the `.ids` extension. The function `rows` returns a reader that opens the corresponding `.csv` file only when CertHead calls it. This allows the evaluation labels to arrive after training.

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

The public reference model uses the first feature (`ambient`). Each candidate uses the second feature (`signal`). The setting `score_index=1` selects that feature because indexing starts at zero. The value 12 divides the signal into two intervals. Values below 12 belong to the lower interval, and values of 12 or more belong to the upper interval.

The cost of a missed positive case is 3 units. A false alarm costs 1 unit, and each review costs 0.1 units. The expected number of reviews must be at most 450 per 1,000 items. This plan schedules one evaluation. Authorization can last up to 86,400 seconds (24 hours) after the decision, and the plan provides no further evaluation for renewal. Choose the parameters and cost assumptions before accessing protected data.

For binary classification, set `kind="binary"`, omit `lower`, `upper` and `unit`, and supply labels equal to 0 or 1.

For embeddings, use a fixed local encoder that returns an ordered vector of finite values. Assign an `encoder_id` to the combination of model weights, preprocessing and feature order. Check the stored weights independently. Equal identifiers alone cannot establish that two models use the same weights.

<a id="start-once-and-assess-only-when-labels-are-ready"></a>

## Start the run and wait for labels

Before reading protected records, save `task.plan` and store `task.plan_id` separately. In the code below, `approved_id` is the trusted plan identifier and `cohort_id` is an unused account identifier for the study. The example assumes that a trusted administrator has created the privacy database `authority.sqlite` and that the directory `trial` does not yet exist.

Authorized staff must compare the identifiers across the datasets and with those used in earlier trials. Set `disjoint=True` only after confirming that no protected record occurs in more than one set. CertHead can detect matching registered keys. It cannot infer that two different keys identify the same record.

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

Store `initial["tip"]` separately from the run directory. This value identifies the run history after screening and, if permitted, training. If screening stopped the run, leave the remaining data unread. Otherwise, wait until the labels for `batch1` are complete and the data are fixed. Supply the saved identifier as `saved_tip`.

```python
if initial["state"] == "PENDING":
    event = task.observe(
        track, rows("batch1"), name="batch1",
        keys=batch_ids, expected_id=saved_tip,
    )
    current_tip = event["event_id"]
    track.export(private / "batch1-evidence.json", expected_id=current_tip)
```

Store `current_tip` separately from the exported results. A direct call to `task.observe` assumes the full evaluation set is ready. For applications with delayed labels, the [monitoring guide](operations.md) explains how to register delivery windows and check that a batch is ready.

<a id="inspect-the-assessment"></a>

## Interpret the evaluation results

Run the following code only if `task.observe` returned an event. CertHead can evaluate the candidates without selecting a model. If `focus` equals `None`, the event identifies no model for use. Otherwise `focus` is the index of the candidate whose results appear below. Retain the exact lower and upper bounds for verification.

```python
if event["focus"] is None:
    print("Withhold predictions", event["action"])
else:
    report = event["reports"][event["focus"]]
    for name, check in report["certificates"].items():
        print(name, check["status"], check["lower"], check["upper"])
```

An evaluation result remains in the report after authorization expires. The [inference API](api.md) checks whether the model has current authorization before each prediction.

<a id="decide-what-to-do-next"></a>

## When may the model issue a prediction?

- **Active.** Request an inference client with the latest trusted event identifier. The device may send one randomized message for each authorized input. The receiver derives both the score and the review flag from that message.
- **Inconclusive.** Identify the requirement that the evidence could not resolve. If the plan includes another evaluation, wait for the next disjoint dataset. Otherwise, further evaluation requires a separate study using records outside the completed study.
- **Suspended or expired.** Withhold predictions. A historical report cannot restore authorization.
- **Interrupted.** Preserve the privacy database and the run directory. The database may already contain a charge for this operation. Do not reset the database or repeat an evaluation on protected records to obtain a more favorable result.

The [API reference](api.md) describes how to request and decode a prediction. The [verification guide](verification.md) explains how to reconstruct recorded decisions.
