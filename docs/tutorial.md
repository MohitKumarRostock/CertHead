<a id="five-minute-tutorial-when-should-a-bearing-be-reviewed"></a>
<a id="five-minute-tutorial--when-should-a-bearing-be-reviewed"></a>

<a id="train-and-evaluate-a-privacy-preserving-classifier"></a>

<a id="training-and-evaluation-of-a-private-classifier"></a>

<a id="can-a-classifier-find-faults-without-overwhelming-reviewers"></a>

# Balancing fault detection and review workload

A fault detection system assigns each item a score and flags it for inspection when the score reaches a threshold. Lowering that threshold can identify more faults and increase the number of inspections. Evaluating the system therefore requires estimates of both the proportion of faults detected and the share of all items sent for inspection.

**Illustration with synthetic measurements.** A bearing reaches 35 °C in a room at 21 °C. A device encodes the temperature difference in one randomized message to limit what the recipient can infer about the measurement. The recipient uses the message to calculate a score and decide whether the bearing requires inspection. The example illustrates the calculation and provides no evidence about equipment safety.

CertHead checks [nine requirements](certificates.md) covering accuracy, privacy, cost and workload. A classifier that qualifies may receive authorization for **shadow evaluation**. During this trial, the service records predictions while the existing inspection procedure determines which bearings receive attention.

The script uses Python 3.10 or later and [CertHead 2.2.0](https://pypi.org/project/certhead-ai/2.2.0/). The same installation supports a separate [assessment of decisions to obtain evidence from a second source](joint.md).

<a id="1-set-up-a-fresh-environment"></a>

<a id="1-create-a-virtual-environment"></a>

<a id="1-install-certhead-in-a-separate-environment"></a>

## 1. A separate environment for the example

Readers who have already [installed CertHead 2.2.0](quickstart.md#install-certhead) can use that environment for the example in Section 2. The following commands set up a new environment. In Windows PowerShell, the activation command is `.\.venv\Scripts\Activate.ps1` in place of `source .venv/bin/activate`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install certhead-ai==2.2.0
```

**Historical reproduction.** The [original prediction study](evaluation.md) uses version 2.1.0 in a separate environment.

<a id="2-fit-and-assess-a-head"></a>

<a id="2-train-and-evaluate-the-classifier"></a>

<a id="2-compare-a-new-classifier-with-a-reference-model"></a>

## 2. Comparison with a reference model

An **encoder** converts measurements into numerical inputs called features. In this study the encoder returns the room temperature and the rise in bearing temperature above room temperature. The same encoder applies throughout the study.

The **reference model** uses room temperature alone and provides a basis for comparison. Each candidate classifier, called a **prediction head**, uses only the temperature rise. The candidates distinguish rises below 12 °C from those of at least 12 °C.

One in five synthetic bearings has a fault. The temperature rise is 14 °C for a faulty bearing and 10 °C otherwise. The two intervals therefore distinguish the classes perfectly before the device randomizes the message. Because the recipient observes only the message, the classifier may miss a fault or flag a sound bearing. A score of at least 0.5 triggers review.

The plan requires the classifier to flag at least 70% of faulty bearings on average. This fraction is called **recall**. The expected fraction of **all** bearings flagged for inspection must be at most 9/20 (45%). Both averages account for the records in the evaluation and the possible randomized messages. More than 45% of bearings may require inspection in a particular batch. A [separate calculation](assurance.md) examines the probability of exceeding review capacity.

The script defines the task using 500 public records. It reserves three separate sets of 12,000 synthetic records each. **Screening** uses the first set to determine whether the evidence justifies training. If screening permits training, the second set supplies the training data. The third set provides an evaluation of the resulting classifiers against the stated requirements.

The plan assigns 3 cost units to a missed fault, 1 to a false alarm and 0.1 to each review. The synthetic example uses a temporary database to record how much of the privacy budget each operation consumes.

The following program uses the filename `bearing.py`.

```python
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from certhead import CallableEncoder, PrivacyLedger, Task, verify_renewal

N = 12_000
capacity = "9/20"  # At most 45% expected reviews.
encoder = CallableEncoder(lambda x: (x[0], x[1] - x[0]), encoder_id="heat-rise-v1")

def keys(role):
    return [f"{role}-{i}" for i in range(500 if role == "public" else N)]

def reader(role):
    def rows():
        for i, key in enumerate(keys(role)):
            room = 18 + i % 7
            fault = int(i % 5 == 0)
            bearing = room + (14 if fault else 10)
            yield key, (room, bearing), fault
    return rows

policy = dict(miss="3", false_alarm="1", review="1/10", capacity=capacity)
task = Task.design(
    encoder, reader("public"), kind="binary", name="Bearing review",
    ambient=1, score_index=1, cuts=[12], n_screen=N, n_train=N,
    periods=[dict(name="test", n=N, policy=policy)],
)

with TemporaryDirectory() as tmp:  # Synthetic data only.
    root = Path(tmp)
    track = task.start(
        reader("public"), reader("screen"), reader("train"),
        screen_keys=keys("screen"), train_keys=keys("train"), disjoint=True,
        ledger=PrivacyLedger(root / "ledger.db"), cohort="simulation",
        out=root / "trial", expected_id=task.plan_id,
    )
    initial = track.status()
    tip = initial["tip"]
    if initial["state"] == "PENDING":
        event = task.observe(track, reader("test"), name="test",
                             keys=keys("test"), expected_id=tip)
        tip = event["event_id"]

    history = verify_renewal(root / "trial", expected_id=tip)
    print("Screen", history["base"]["gate"]["action"])
    for event in history["events"]:
        print("Decision", event["action"])
        selected = event["focus"]
        if selected is not None:
            report = event["reports"][selected]
            print(f"{report['passed']}/9 checks passed")
            print("Selected candidate", selected)
            for name in ("risk", "central", "local"):
                check = report["certificates"][name]
                value = round(float(Fraction(check["upper"])), 4)
                print(name, check["status"], "upper bound", value)

        for index, report in enumerate(event["reports"]):
            print("Candidate", index)
            for name, side in (("recall", "lower"), ("capacity", "upper")):
                check = report["certificates"][name]
                bound = check[side]
                value = "unavailable" if bound is None else round(float(Fraction(bound)), 4)
                print(name, check["status"], side, "bound", value)

    live = track.status()
    if live["state"] == "ACTIVE" and live["tip"] == tip:
        client = task.inference(track, expected_id=tip)
        symbol = client.message((21, 35), subject="bearing-21-35")
        print("Review requested", client.decode(symbol).flag)
    else:
        print("Prediction withheld", live["state"])
```

The following command runs the script from the directory containing `bearing.py`.

```sh
python bearing.py
```

<a id="3-read-the-decision"></a>

<a id="3-interpret-the-certificates-and-check-authorization"></a>

<a id="3-what-do-the-results-allow"></a>

## 3. Interpreting the decision

The first lines of output can vary across runs. One possible result is shown below.

```text
Screen PROCEED
Decision CERTIFY
9/9 checks passed
```

`PROCEED` means that screening allowed training. `CERTIFY` indicates that the selected classifier met all nine requirements in the evaluation. The script verifies the recorded calculations, compares the decision history with its saved identifier and checks whether the classifier still has permission to issue a prediction.

The program displays the recall and workload results for every evaluated candidate, even if none qualifies. An unavailable bound means that the evaluation did not establish a numerical limit for that quantity. For the selected model, the program also reports prediction risk and the two privacy guarantees.

| Output field | Interpretation |
|---|---|
| `recall` | The lower bound on the expected fraction of faulty bearings flagged for inspection must be at least 0.70. |
| `capacity` | The upper bound on the expected fraction of all bearings sent for inspection must be at most 0.45 in the original plan. |
| `risk` | The upper bound on mean squared error must be at most 0.10. The calculation averages the squared difference between the score and the fault label over evaluation records and random messages. |
| `central` | Central differential privacy limits the effect of replacing one record at a fixed position in the separate screening, training or evaluation sets. The required limits are ε ≤ 1 and δ = 0. |
| `local` | Local differential privacy limits the effect of changing the input to one authorized message. The required limits are ε ≤ 2 and δ = 0. |

For each change of input specified in the two privacy checks, the probability of any observable event may increase by at most a factor of exp(ε). A smaller ε gives a tighter limit. In this example the additive allowance δ is zero.

CertHead compares exact values with the limits before rounding the numbers for display. When a displayed value equals its limit, the recorded status gives the result of the exact comparison.

In the illustration, the temperature rise of 35 − 21 = 14 °C places the bearing in the upper interval. Because the message is randomized, either `True` or `False` can appear after `Review requested`. A bound on average error cannot guarantee a correct decision for this bearing.

<a id="4-change-one-condition"></a>

<a id="4-test-how-the-workload-limit-and-sample-size-affect-the-decision"></a>

<a id="4-what-changes-if-fewer-reviews-or-records-are-available"></a>

## 4. Effects of workload limits and sample size

The following experiments distinguish a limit on inspection capacity from a shortage of evidence. Each experiment changes one setting in the original script.

| Edit near the top of `bearing.py` | What to inspect |
|---|---|
| `capacity = "1/10"` | The review limit falls to 10%. Since 20% of bearings are faulty, detecting at least 70% of the faults requires flagging at least 14% of all bearings on average. No candidate can meet both requirements. The `recall` and `capacity` rows show what the evaluation establishes for each candidate. |
| `N = 50` | Screening, training and evaluation each have 50 records. The `Screen` line shows whether screening permitted training. If screening stops the run, CertHead leaves the training records unread. |

CertHead adds random noise to protect the statistics, so outcomes can differ across runs. A study involving protected records requires a persistent database that retains every charge against the privacy budget. Deleting charges invalidates the accounting. The operator keeps trusted identifiers separately from the evaluation results.

Further examples cover [local data and a fixed encoder](own-data.md#choose-an-encoder), [predicting a numerical value](quickstart.md) and [the mathematics of the nine checks](certificates.md).
