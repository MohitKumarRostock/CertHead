<a id="five-minute-tutorial-when-should-a-bearing-be-reviewed"></a>
<a id="five-minute-tutorial--when-should-a-bearing-be-reviewed"></a>

<a id="train-and-evaluate-a-privacy-preserving-classifier"></a>

<a id="training-and-evaluation-of-a-private-classifier"></a>

<a id="can-a-classifier-find-faults-without-overwhelming-reviewers"></a>

# Balancing fault detection and review workload

A classifier assigns a score to each item. A high score sends the item for inspection. Reviewing more items can help find faults, but review teams have limited time. A useful test must ask both how many faults the model finds and how many inspections it requests.

**Illustration with synthetic measurements.** A bearing reaches 35 °C in a room at 21 °C. A device uses the temperature difference to generate one randomized message. This limits what the recipient can infer about the input. The recipient uses the message to compute a score and decide whether to request inspection. The exercise provides no basis for an equipment safety policy.

CertHead checks [nine requirements](certificates.md) covering accuracy, privacy, cost and workload. If a classifier qualifies, the software may authorize **shadow evaluation**. The service can then record its predictions while the existing process remains responsible for decisions.

The script uses Python 3.10 or later and [CertHead v2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) to reproduce the original example. Version 2.2.0 also supports these commands and adds a [way to assess a request for help](joint.md).

<a id="1-set-up-a-fresh-environment"></a>

<a id="1-create-a-virtual-environment"></a>

<a id="1-install-certhead-in-a-separate-environment"></a>

## 1. A separate environment for the example

A virtual environment keeps the example’s packages separate from other Python projects. In Windows PowerShell, `.venv\Scripts\Activate.ps1` replaces the `source` command.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install certhead-ai==2.1.0
```

<a id="2-fit-and-assess-a-head"></a>

<a id="2-train-and-evaluate-the-classifier"></a>

<a id="2-compare-a-new-classifier-with-a-reference-model"></a>

## 2. Comparison with a reference model

An **encoder** turns measurements into the numbers a model uses, called features. This encoder returns the room temperature and the rise in temperature above the room reading. It stays fixed throughout the study.

The **reference model** gives a point of comparison. It uses room temperature alone. Each candidate classifier, called a **prediction head**, uses the temperature rise alone. The rise falls into one of two intervals, below 12 °C or at least 12 °C.

One in five synthetic bearings has a fault. The rise is 14 °C for a faulty bearing and 10 °C otherwise. The two intervals therefore separate the classes perfectly. A device sends a randomized message to limit what it reveals about the bearing. As a result, the recipient can still miss a fault or request an unnecessary inspection. A score of at least 0.5 triggers review.

The plan limits the expected fraction of bearings flagged to 9/20 (45%). The calculation averages over both the records and the possible messages. A particular batch can exceed 45%. A [separate calculation](assurance.md) examines the probability of exceeding review capacity.

The script defines the task with 500 public records. It then uses three separate sets of 12,000 synthetic records each. **Screening** checks whether the evidence justifies training. If it does, the second set supplies training data. The third tests the resulting classifiers against the same requirements.

The plan assigns 3 cost units to a missed fault, 1 to a false alarm and 0.1 to each review. A temporary database records privacy use in this synthetic example.

The complete program below runs as `bearing.py`.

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
        if event["focus"] is None:
            statuses = {
                r["certificates"]["capacity"]["status"]
                for r in event["reports"]
            }
            print("Capacity results across candidates", sorted(statuses))
        else:
            report = event["reports"][event["focus"]]
            print(f"{report['passed']}/9 checks passed")
            for name in ("risk", "capacity", "central", "local"):
                check = report["certificates"][name]
                value = round(float(Fraction(check["upper"])), 4)
                print(name, check["status"], "upper bound", value)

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

One possible run begins with these lines.

```text
Screen PROCEED
Decision CERTIFY
9/9 checks passed
```

`PROCEED` means screening allowed training. `CERTIFY` means the selected classifier met all nine requirements in the evaluation. The script verifies the recorded calculations and checks that the history matches the identifier saved for that sequence of decisions. It then checks whether the classifier still has permission to issue a prediction.

The program prints four of the nine checks. The first two concern errors and review demand. The other two describe privacy. For each protected change in the table, the probability of any observable event can increase by at most a factor of exp(ε). A smaller ε gives a tighter limit. In this example the additive allowance δ is zero.

| Output field | Interpretation |
|---|---|
| `risk` | The mean squared difference between the score and the fault label must have an upper bound of at most 0.10. The mean averages over the evaluation records and the random messages. |
| `capacity` | The upper bound on the expected fraction sent for inspection must be at most 0.45. |
| `central` | Replacing one record at a fixed position in the separate screening, training or evaluation sets is the protected change. Central differential privacy requires ε ≤ 1 and δ = 0 here. |
| `local` | The protected change replaces the input that generates one authorized message. Local differential privacy requires ε ≤ 2 and δ = 0 here. |

CertHead makes each decision using exact values. The display rounds the numbers. If a displayed value equals its limit, the recorded status gives the result of the exact comparison.

In the illustration, 35 − 21 = 14 °C puts the bearing in the upper interval. Either `True` or `False` can appear after `Review requested`. A bound on average error cannot guarantee a correct decision for this bearing.

<a id="4-change-one-condition"></a>

<a id="4-test-how-the-workload-limit-and-sample-size-affect-the-decision"></a>

<a id="4-what-changes-if-fewer-reviews-or-records-are-available"></a>

## 4. Effects of workload limits and sample size

A team with less time for inspections faces a different problem from a team with too few examples to evaluate the model. Each of the following experiments starts from the original script and changes one setting on synthetic data.

| Edit near the top of `bearing.py` | What to inspect |
|---|---|
| Set `capacity = "1/10"`. | The limit falls to 10%. Finding at least 70% of the faulty bearings already requires flagging at least 14% of all bearings on average, because 20% are faulty. No candidate can meet both requirements. Which checks explain the result? |
| Set `N = 50`. | Each stage now has only 50 records. Does the evidence still justify training? If screening stops the run, CertHead leaves the training records unread. |

The software adds random noise to protect the statistics, so different runs can produce different results. With protected data, each use of the privacy budget must remain in a persistent database. Deleting earlier charges invalidates the accounting. The evaluation results and their trusted identifiers also need separate storage.

Further examples cover [local data and a fixed encoder](own-data.md#choose-an-encoder), [predicting a numerical value](quickstart.md) and [the mathematics of the nine checks](certificates.md).
