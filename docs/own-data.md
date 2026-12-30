<a id="use-your-own-data-and-frozen-encoder"></a>

<a id="use-a-fixed-encoder-with-your-own-data"></a>

<a id="fixed-encoders-and-local-data"></a>

<a id="how-to-prepare-your-data-for-prediction"></a>

# Preparing local data for a prediction study

A valid evaluation uses only the information that would be available at the time of prediction. For example, a later inspection can establish whether a part was defective. Including that inspection result among the model’s inputs would make the test misleading.

An **encoder** converts an input into a list of numbers, called features. A **prediction head** uses one of these features to estimate the outcome. Training changes the head while the encoder stays fixed. Versions 2.1.0 and 2.2.0 support this approach. The [assessment of a decision to seek assistance](joint.md) in v2.2.0 uses a different interface for the evidence and the conditions of use.

**Illustration with sensor readings.** Two readings are available when a machine’s power output must be estimated. A meter later supplies the measured power, called the **target**. The example uses these readings to distinguish the information available at prediction time from the evidence needed to judge accuracy.

<a id="choose-an-encoder"></a>

## Choosing a function to extract features

The right adapter depends on how the application obtains features. An **adapter** connects an existing function or model to CertHead. For each record, the encoder must return the same number of finite values in the same order. The weights, preprocessing, order, selected feature and interval boundaries must be chosen independently of protected records.

| Input or model | Adapter | Required inputs |
|---|---|---|
| Numeric features | `IdentityEncoder` | The input already contains the features in order, as in the CSV example below. |
| Local feature extraction | `CallableEncoder` | A fixed function computes features on site, as in the [classification tutorial](tutorial.md). |
| Fitted scikit-learn estimator | `SklearnEncoder` | The model must provide `transform` or `predict_proba`. |
| Local ONNX model | `ONNXEncoder` | The adapter needs the complete model graph, its SHA-256 checksum and a function to prepare one record at a time. |
| PyTorch model, text transformer or vision transformer | `TorchEncoder` or `TransformerEncoder` | These experimental adapters freeze the supplied model’s parameters in place. They require a dedicated local model and its preprocessing. |

External models need local copies of their weights and the libraries that read them. The [adapter source](https://github.com/MohitKumarRostock/CertHead/blob/v2.1.0/src/certhead/adapters.py) defines each interface.

**Illustration with image classification.** The application supplies a trained two-class model, `fitted_classifier`, and one input, `sample`. The model returns a probability for each class. The example shows how to obtain a feature from the classifier. It makes no claim about its accuracy.

```python
from certhead import SklearnEncoder

encoder = SklearnEncoder(fitted_classifier, method="predict_proba",
                         encoder_id="inspection-probabilities-v1")
probabilities = encoder(sample)
```

If the second class denotes a defect, `score_index=1` selects its probability. The first entry has index zero. Public examples can confirm the class order. CertHead divides the selected feature into two to four intervals. A different encoder or class order requires a new task design. The privacy guarantee for training the prediction head does not cover the earlier training of the encoder.

<a id="define-the-task-before-collecting-private-results"></a>

<a id="define-the-task-before-accessing-protected-records"></a>

<a id="which-decisions-must-precede-access-to-protected-records"></a>

## Defining the study before access to protected records

The power example treats one record about one item as the **privacy unit**. Central differential privacy limits how much replacing that record can change the distribution of the released results.

The example limits measured power to the range from 0 to 1,000 kW. Values outside this range move to the nearer endpoint. A measured value of at least 500 kW defines a positive case. A prediction of at least 500 kW triggers review.

The range and review threshold should reflect the intended use. The public reference model provides a point of comparison for the new models. Each item needs a stable identifier that reveals no sensitive information. Giving one item two identifiers can hide repeated use.

Which records enter each set must be independent of protected values. In the power example, five sets serve different purposes and have no records in common.

| Dataset | When CertHead reads it | Purpose |
|---|---|---|
| Public reference | During design and again at the start of the run | Fit the model used for comparison and compute public statistics for training. |
| Screening | Once after the plan is fixed | Check whether the evidence justifies training. |
| Training | Only if screening permits training | Fit the candidate models and then keep them fixed. |
| Evaluation | Once for each scheduled set with known outcomes | Test all nine requirements on the same records for every candidate. |
| Inference (prediction) | Only during active authorization | Generate at most one authorized randomized message per input. |

Each screening, training and evaluation set needs its own ordered list of identifiers. If several records describe one person, machine or production lot, protection for one record may be insufficient for the whole group. The [privacy assumptions](privacy.md) explain this distinction.

<a id="supply-a-lazy-reader"></a>

<a id="read-each-dataset-only-when-needed"></a>

<a id="how-to-arrange-the-files-and-read-them-only-when-needed"></a>

## File layout and the timing of data access

The script needs a list of cases before it reads their measurements. It uses `csv_rows` from `examples/first_task.py` in the [v2.1.0 source archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). The two synthetic rows below illustrate the required header and column order. The public reference set needs at least 18 records, including both positive and negative cases.

```csv
id,ambient,signal,target
item-a,3,10.4,215.6
item-b,2,13.2,796.2
```

The encoder receives the readings `ambient` and `signal`. It must never receive the identifier `id`, the measured outcome `target` or information that became available only after the outcome.

The code runs from the source directory on a trusted computer. The variable `private` points to `certhead-site` in the user’s home directory. The site must control this folder and keep it outside the repository.

The public records belong in `reference.csv`. Each remaining role (`screen`, `train` and `batch1`) needs two files. For example, `screen.csv` holds the records and `screen.ids` lists the matching identifiers in the same order, one per line without a header.

The function `rows` prepares a reader. It opens the file only when CertHead requests its contents. This lets the measured outcomes for `batch1` arrive after training.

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

The public reference uses the first feature (`ambient`). Each candidate uses the second (`signal`), selected by `score_index=1`. The threshold of 12 places values below 12 in one interval and values of 12 or more in the other.

A missed positive case costs 3 units, a false alarm costs 1 unit and a review costs 0.1 units. The expected workload cannot exceed 450 reviews per 1,000 items. An individual batch can exceed this average.

This plan schedules one evaluation. Authorization lasts at most 86,400 seconds (24 hours) from the decision. Renewal needs a further evaluation, so this plan cannot renew authorization. The plan and the assumed costs must be fixed before anyone accesses protected data.

For a two-class problem, `kind="binary"` takes labels of 0 or 1. The arguments `lower`, `upper` and `unit` are omitted.

If the input is an embedding, a fixed local encoder must return its numerical features in order. The `encoder_id` identifies the combination of model weights, preprocessing and feature order. An independent check of the stored weights is still necessary. Two models can carry the same identifier but contain different weights.

<a id="start-once-and-assess-only-when-labels-are-ready"></a>

<a id="start-the-run-and-wait-for-labels"></a>

<a id="when-can-evaluation-begin"></a>

## Starting the study and waiting for measured outcomes

Before access to protected records, the site saves `task.plan` and keeps `task.plan_id` separately as `approved_id`. The example assumes that a trusted administrator has created the privacy database `authority.sqlite`. The study needs an unused account identifier (`cohort_id`) and a new directory (`trial`).

Authorized staff must check for overlapping records across the datasets and earlier trials. The setting `disjoint=True` confirms that no protected record occurs in more than one set. CertHead detects matching registered keys. It cannot tell whether two different keys refer to the same record.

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

The value `initial["tip"]` identifies the history after screening and any permitted training. A trusted copy kept outside the run directory supplies `saved_tip` below. If screening stops the run, the remaining files stay unread. If the run is `PENDING`, evaluation must wait until all outcomes for `batch1` are available and the data are fixed.

```python
if initial["state"] == "PENDING":
    event = task.observe(
        track, rows("batch1"), name="batch1",
        keys=batch_ids, expected_id=saved_tip,
    )
    current_tip = event["event_id"]
    track.export(private / "batch1-evidence.json", expected_id=current_tip)
```

The new identifier `current_tip` needs its own trusted copy outside the export. A direct call to `task.observe` assumes the full set is ready. The [monitoring guide](operations.md) explains how to register delivery times and check readiness when outcomes arrive late.

<a id="inspect-the-assessment"></a>

<a id="interpret-the-evaluation-results"></a>

<a id="which-model-does-the-report-describe"></a>

## Identifying the model in an evaluation report

The next code block applies only if `task.observe` returned an event. An evaluation can finish without selecting a model. In that case `focus` equals `None`. Otherwise `focus` identifies the candidate whose checks appear below. Verification requires the exact lower and upper bounds.

```python
if event["focus"] is None:
    print("Withhold predictions", event["action"])
else:
    report = event["reports"][event["focus"]]
    for name, check in report["certificates"].items():
        print(name, check["status"], check["lower"], check["upper"])
```

A saved result can outlive the permission it records. The [prediction interface](api.md#issue-and-decode-one-message) checks current authorization before each prediction.

<a id="decide-what-to-do-next"></a>

<a id="when-may-the-model-issue-a-prediction"></a>

## Conditions for issuing a prediction

- **Active.** The application can obtain a prediction client using the latest trusted event identifier. The device may send one randomized message per authorized input. The receiver derives the score and review decision from that message.
- **Inconclusive.** The report identifies a requirement that the evidence could not resolve. The next evaluation must use fresh records. If the plan has no remaining evaluation, a new study is necessary.
- **Suspended or expired.** The service must withhold predictions. A historical report cannot restore authorization.
- **Interrupted.** The privacy database may already contain a charge. The database and run directory must remain intact. Resetting the database or repeating an evaluation on protected records to seek a better result can invalidate the guarantees.

The [API reference](api.md) describes how to request and decode a prediction. The [verification guide](verification.md) explains how to reconstruct recorded decisions.
