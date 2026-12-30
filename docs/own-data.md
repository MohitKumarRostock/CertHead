<a id="use-your-own-data-and-frozen-encoder"></a>

<a id="use-a-fixed-encoder-with-your-own-data"></a>

# Fixed encoders and local data

An **encoder** maps an input to a vector of features. A **prediction head** uses one selected feature to predict a target. During training the head changes and the encoder remains fixed. This guide covers the prediction interface in v2.1.0 and v2.2.0. The [joint assessment](joint.md) in v2.2.0 takes a case and an agreement as separate inputs.

**Illustration with sensor readings.** The example estimates power from two readings. A meter supplies the target value later. A shorter example shows how a fitted image classifier can supply a defect score. It makes no claim about the classifier’s accuracy.

## Choose an encoder

Each encoder call processes one record and must return the same number of finite values in the same order. The weights, preprocessing, feature order, selected feature and interval boundaries must be fixed independently of the protected records.

| Input or model | Adapter | Required inputs |
|---|---|---|
| Numeric features | `IdentityEncoder` | The input is an ordered vector, as in the CSV example below. |
| Local feature extraction | `CallableEncoder` | A fixed function computes features locally, as in the [classification tutorial](tutorial.md). |
| Fitted scikit-learn estimator | `SklearnEncoder` | The estimator must implement `transform` or `predict_proba`. |
| Local ONNX model | `ONNXEncoder` | Supply a self-contained graph, its SHA-256 digest and preprocessing for one record. |
| PyTorch model, text transformer or vision transformer | `TorchEncoder` or `TransformerEncoder` | Supply a dedicated local model and its preprocessing. These experimental adapters freeze the parameters of the supplied model in place. |

External models require local weights and the libraries that load them. The [adapter source](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/adapters.py) specifies each interface. In the following example, the application supplies a fitted binary classifier, `fitted_classifier`, and one input, `sample`. The classifier returns one probability per class.

```python
from certhead import SklearnEncoder

encoder = SklearnEncoder(fitted_classifier, method="predict_proba",
                         encoder_id="inspection-probabilities-v1")
probabilities = encoder(sample)
```

Check the order of the class probabilities on public examples. If the second class represents a defect, `score_index=1` selects the probability assigned to that class. CertHead divides the selected feature into two to four intervals. Changing the encoder or class order requires a separate task design. The privacy guarantees for training the prediction head do not extend to the data used to train the encoder.

<a id="define-the-task-before-collecting-private-results"></a>

## Define the task before accessing protected records

The **privacy unit** for central differential privacy is one record. In the power example, a record describes one item. Measured power is clipped to the range from 0 to 1,000 kW. A measurement of at least 500 kW defines a positive case. A prediction of at least 500 kW triggers review.

The power range and review threshold should reflect the intended task. The public reference model represents the alternative against which the study compares candidates. Each item needs a stable identifier that reveals no sensitive information. Different identifiers for the same item can conceal repeated use.

The example uses five disjoint sets of records. Membership in each set must be independent of protected values.

| Dataset | When CertHead reads it | Purpose |
|---|---|---|
| Public reference | During design and again when the run starts | CertHead fits the reference model and computes public statistics for training. |
| Screening | Once after the plan is fixed | CertHead determines whether training may proceed. |
| Training | Only if screening permits training | CertHead fits the candidate heads and fixes their parameters. |
| Evaluation | Once for each scheduled set of labeled records | CertHead checks all nine requirements for each candidate. |
| Inference | Only while predictions are authorized | The device generates at most one authorized randomized message per input. |

Each screening, training and evaluation set requires a separate ordered list of identifiers. If several records refer to one person, machine or production lot, protecting a single record may offer insufficient protection for that group. The [privacy assumptions](privacy.md) specify the scope of the guarantee.

<a id="supply-a-lazy-reader"></a>

## Read each dataset only when needed

The example uses the `csv_rows` reader from `examples/first_task.py` in the [v2.1.0 source archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). The two synthetic rows below show the required CSV header and column order. The public reference set must contain at least 18 records and include both positive and negative cases.

```csv
id,ambient,signal,target
item-a,3,10.4,215.6
item-b,2,13.2,796.2
```

Each row contains an identifier (`id`), a pair of sensor readings (`ambient`, `signal`) and the measured power output (`target`). The encoder receives only the two readings. Exclude the identifier, target and measurements made after the outcome from the input features. Each `.ids` file must list one identifier per line in the same order as the corresponding CSV file, without a header.

The code runs from the source directory on a trusted computer. The directory `private` must remain outside the repository and under the site’s control. The public reference data belong in `reference.csv`. Each of `screen`, `train` and `batch1` requires a `.csv` file and a corresponding `.ids` file. The function `rows` returns a reader that opens the data file only when CertHead calls it. This allows the evaluation labels to arrive after training.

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

The costs are 3 units per missed positive case, 1 unit per false alarm and 0.1 units per review. The plan limits expected demand to 450 reviews per 1,000 items. It schedules one evaluation. Authorization lasts at most 86,400 seconds (24 hours) from the decision. With no further evaluation in this plan, authorization cannot renew. The plan and its cost assumptions must be fixed before access to protected data.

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

An evaluation result remains in the report after authorization expires. The [inference API](api.md#issue-and-decode-one-message) checks whether the model has current authorization before each prediction.

<a id="decide-what-to-do-next"></a>

## When may the model issue a prediction?

- **Active.** Request an inference client with the latest trusted event identifier. The device may send one randomized message for each authorized input. The receiver derives both the score and the review flag from that message.
- **Inconclusive.** Identify the requirement that the evidence could not resolve. If the plan includes another evaluation, wait for the next disjoint dataset. Otherwise, further evaluation requires a separate study using records outside the completed study.
- **Suspended or expired.** Withhold predictions. A historical report cannot restore authorization.
- **Interrupted.** Preserve the privacy database and the run directory. The database may already contain a charge for this operation. Do not reset the database or repeat an evaluation on protected records to obtain a more favorable result.

The [API reference](api.md) describes how to request and decode a prediction. The [verification guide](verification.md) explains how to reconstruct recorded decisions.
