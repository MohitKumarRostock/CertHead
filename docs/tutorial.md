<a id="five-minute-tutorial-when-should-a-bearing-be-reviewed"></a>
<a id="five-minute-tutorial--when-should-a-bearing-be-reviewed"></a>

# Train and evaluate a privacy-preserving classifier

Can a binary classifier meet all nine requirements, including the limit on the expected fraction of cases flagged for human review? This tutorial shows how to train the classifier with a fixed encoder, evaluate it and check whether it may issue a prediction.

The example uses synthetic temperature measurements to identify bearings that may need inspection. If a bearing reaches 35 °C in a room at 21 °C, will the classifier flag it for review? The example cannot establish a safe inspection policy for equipment in service.

The script runs locally with Python 3.10 or later and the [published package](https://pypi.org/project/certhead-ai/2.1.0/).

<a id="1-set-up-a-fresh-environment"></a>

## 1. Create a virtual environment

In Windows PowerShell, use `.venv\Scripts\Activate.ps1` in place of the `source` command.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install certhead-ai==2.1.0
```

<a id="2-fit-and-assess-a-head"></a>

## 2. Train and evaluate the classifier

The **encoder** computes two features from the temperature readings. The first is room temperature. The second is the difference between the bearing temperature and room temperature. The encoder remains fixed during training.

The public reference model uses only room temperature. The task-specific classifier, called the **prediction head**, uses the temperature difference. The threshold of 12 °C divides this feature into two intervals. A difference of exactly 12 °C belongs to the upper interval.

In the synthetic data, one bearing in five has a fault. The temperature difference is 14 °C for a faulty bearing and 10 °C for every other bearing. The two intervals therefore separate the classes exactly. At inference, the device sends a randomized message. The recipient derives both the prediction score and the review decision from this message. A score of at least 0.5 triggers review.

The evaluation plan limits the expected fraction of bearings flagged for review to 9/20 (45%). The script uses 500 public records to define the task. Screening, training and evaluation each use a separate set of 12,000 synthetic records. The script stores the privacy charges in a temporary database because the data are synthetic.

Save the following code as `bearing.py`.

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

Run the script from the directory containing `bearing.py`.

```sh
python bearing.py
```

<a id="3-read-the-decision"></a>

## 3. Interpret the certificates and check authorization

A successful run may begin with the following output.

```text
Screen PROCEED
Decision CERTIFY
9/9 checks passed
```

`PROCEED` means that screening allowed training to begin. `CERTIFY` means that a single classifier met all nine requirements in the evaluation. The script verifies the recorded calculations against the saved identifier for the run history. It then checks whether the classifier still has authorization to issue a prediction.

| Output field | Interpretation |
|---|---|
| `risk` | The upper bound on mean squared error, averaged over the evaluation records and the randomization at inference, must be at most 0.10. |
| `capacity` | The upper bound on the expected fraction of evaluation records flagged for review must be at most 0.45. |
| `central` | Central differential privacy applies to the replacement of one record at a fixed position in the disjoint screening, training and evaluation sets. The limit is ε ≤ 1 with δ = 0. |
| `local` | Local differential privacy applies to one authorized randomized message for an input at inference. The limit is ε ≤ 2 with δ = 0. |

CertHead uses exact values to decide whether each bound meets its limit. The script rounds the displayed numbers. When a displayed bound equals its limit, use the recorded status to determine the outcome.

For the bearing in the opening example, the temperature difference is 35 − 21 = 14 °C. The bearing belongs to the upper interval. The classifier can still return either `True` or `False` for `Review requested` because it randomizes the message. The bound on average error does not guarantee a correct decision for this bearing.

<a id="4-change-one-condition"></a>

## 4. Test how the workload limit and sample size affect the decision

Run each experiment separately on the synthetic data. Change only the indicated value and leave the other settings at their initial values.

| Edit near the top of `bearing.py` | What to inspect |
|---|---|
| Set `capacity = "1/10"`. | The limit on the expected fraction flagged falls from 45% to 10%. Inspect the capacity status of each candidate and check whether any classifier qualifies. |
| Set `N = 50`. | Screening, training and evaluation each have only 50 records. Check whether screening permits training. If screening stops the run, CertHead leaves the training records unread. |

CertHead adds random noise to the statistics used for screening, training and evaluation. Results can therefore differ across runs. For a study with protected records, keep the database of privacy charges and the evaluation results after the study ends. Deleting the charges before repeating the study would invalidate the privacy accounting. Store the identifiers used to verify the results separately from the result files.

Continue with [your own fixed encoder](own-data.md#choose-an-encoder), [the regression example](quickstart.md) or [the mathematics of the nine checks](certificates.md).
