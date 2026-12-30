<a id="five-minute-tutorial-when-should-a-bearing-be-reviewed"></a>
<a id="five-minute-tutorial--when-should-a-bearing-be-reviewed"></a>

<a id="train-and-evaluate-a-privacy-preserving-classifier"></a>

# Training and evaluation of a private classifier

A classifier may have a low average error and still refer too many cases for review. This tutorial examines both quantities. A model qualifies for shadow evaluation only if it meets [all nine requirements](certificates.md). The software also checks its current authorization before issuing a prediction.

**Illustration with synthetic measurements.** A bearing reaches 35 °C in a room at 21 °C. The classifier uses the temperature difference to decide whether to request inspection. The example illustrates a randomized decision and provides no basis for an equipment safety policy.

The script uses Python 3.10 or later and [CertHead v2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) to reproduce the fixed-encoder example. Version 2.2.0 retains these interfaces and provides a separate [joint assessment of intervention](joint.md).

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

One in five synthetic bearings has a fault. The temperature difference is 14 °C for a faulty bearing and 10 °C otherwise. These values separate the classes exactly. At prediction time the device sends a randomized message. The recipient derives a score and a review decision from that message. A score of at least 0.5 triggers review.

The plan limits the expected fraction of bearings flagged for review to 9/20 (45%). This limit concerns average demand. An individual batch can exceed it. The [review capacity calculation](assurance.md) addresses the probability of excess demand separately.

The script uses 500 public records to define the task and three disjoint sets of 12,000 synthetic records for screening, training and evaluation. A temporary database suffices for this synthetic example.

The following Python program is the complete example. Save it as `bearing.py`.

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

`PROCEED` allows training to start. `CERTIFY` indicates that the selected classifier met all nine requirements in this evaluation. The script verifies the recorded calculations against the saved history identifier and checks current authorization.

The privacy parameters are ε and δ. Under each permitted change, the probability of any observable event can increase by at most a factor exp(ε). The additive allowance δ is zero.

| Output field | Interpretation |
|---|---|
| `risk` | The upper bound on mean squared error, averaged over the evaluation records and the randomization at inference, must be at most 0.10. |
| `capacity` | The upper bound on the expected fraction of evaluation records flagged for review must be at most 0.45. |
| `central` | Central differential privacy applies to the replacement of one record at a fixed position in the disjoint screening, training and evaluation sets. The limit is ε ≤ 1 with δ = 0. |
| `local` | Local differential privacy applies to one authorized randomized message for an input at inference. The limit is ε ≤ 2 with δ = 0. |

CertHead uses exact values to decide whether each bound meets its limit. The script rounds the displayed numbers. When a displayed bound equals its limit, use the recorded status to determine the outcome.

The temperature difference in the illustration is 35 − 21 = 14 °C, so the bearing lies in the upper interval. The randomized message can lead to either `True` or `False` for `Review requested`. The bound on average error gives no guarantee of a correct individual decision.

<a id="4-change-one-condition"></a>

## 4. Test how the workload limit and sample size affect the decision

Run each experiment separately on the synthetic data. Change only the indicated value and leave the other settings at their initial values.

| Edit near the top of `bearing.py` | What to inspect |
|---|---|
| Set `capacity = "1/10"`. | The limit on the expected fraction flagged falls from 45% to 10%. Inspect the capacity status of each candidate and check whether any classifier qualifies. |
| Set `N = 50`. | Screening, training and evaluation each have only 50 records. Check whether screening permits training. If screening stops the run, CertHead leaves the training records unread. |

Privacy noise can change the screening, training and evaluation results across runs. A study with protected records requires a persistent database of privacy charges. Deleting past charges would invalidate privacy accounting. Retain the evaluation results and keep their trusted identifiers separately.

Continue with [your own fixed encoder](own-data.md#choose-an-encoder), [the regression example](quickstart.md) or [the mathematics of the nine checks](certificates.md).
