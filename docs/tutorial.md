# Five-minute tutorial · When should a bearing be reviewed?

A bearing is running 14 °C above room temperature. Should the operator review it? Build a small binary classifier, inspect its certificates and see how a tighter workload limit can prevent it from sending a prediction.

This exercise runs locally with Python 3.10+ and synthetic data. The sensor rule is deliberately simple. It has no industrial safety significance. You need only the [published package](https://pypi.org/project/certhead-ai/2.1.0/).

## 1. Set up a fresh environment

On Windows PowerShell, use `.venv\Scripts\Activate.ps1` in place of the `source` command.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install certhead-ai==2.1.0
```

## 2. Fit and assess a head

Save the following block as `bearing.py`. The fixed encoder returns room temperature and bearing temperature rise. The public benchmark sees only the first feature. The head splits the second at 12 °C. Every fifth artificial unit is a fault by construction, so this comparison illustrates the value of an informative feature.

The design sets the maximum expected review fraction to 9/20 (45%). Screening, training and assessment each use 12,000 distinct synthetic units. The temporary ledger is appropriate only for this demonstration.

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
        symbol = client.message((21, 35), subject="new-bearing")
        print("Review requested", client.decode(symbol).flag)
    else:
        print("Prediction withheld", live["state"])
```

```sh
python bearing.py
```

## 3. Read the decision

Here is the beginning of one possible output.

```text
Screen PROCEED
Decision CERTIFY
9/9 checks passed
```

The screen decides whether fitting may proceed. The separate test cohort determines whether a candidate qualifies. The script replays the released evidence against its expected identifier and then checks the live state before sending a single randomized symbol. The decoder uses that symbol to decide whether to request review.

- **Risk** is an upper bound on expected squared error for the normalized test labels. The cap is 0.10.
- **Capacity** bounds the expected fraction of inputs flagged for review. The cap is 0.45.
- **Central** and **local** give the privacy limits for disjoint records and one fresh input, respectively.

Displayed endpoints are rounded. Use the recorded check statuses. Privacy noise changes the bounds, and the randomized message can produce either flag even for the same temperature rise. A passing result does not guarantee the correct decision on one bearing.

## 4. Change one condition

Run each variation as a fresh **synthetic** exercise. Restore the original values before trying the next row.

| Edit near the top of `bearing.py` | What to inspect |
|---|---|
| Set `capacity = "1/10"` | Review capacity falls to 10%. Look for a rejected capacity check, a suspended decision and a withheld prediction. |
| Set `N = 50` | The screen may become inconclusive. A stopped screen leaves the training records unopened. |

The exact outcomes vary. Keep the original evidence and ledger for any real trial. Repeatedly resetting a trial on protected records would invalidate the privacy accounting. A real operator also needs to store trusted identifiers independently of the evidence.

Continue with [your own fixed encoder](own-data.md#choose-an-encoder), [the regression example](quickstart.md) or [the mathematics of the nine checks](certificates.md).
