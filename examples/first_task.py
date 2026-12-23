"""Train on artificial records, inspect all nine checks and replay the release.

Install the package first. Run 'python examples/first_task.py --help' for options.
The temporary ledger is appropriate only for the artificial data generated here.
"""
import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from certhead import IdentityEncoder, PrivacyLedger, Task, verify_renewal


def csv_rows(path):
    """Example site adapter. Open only when the caller starts consuming rows."""
    with Path(path).open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != ["id", "ambient", "signal", "target"]:
            raise ValueError("Expected id,ambient,signal,target in order")
        for key, ambient, signal, target in reader:
            yield key, [float(ambient), float(signal)], target


def replay(path, tip):
    """This function has no ledger, encoder, raw data or inference access."""
    history = verify_renewal(path, expected_id=tip)
    print("Verified history", history["tip"])
    print("Screen", history["base"]["gate"]["action"])
    for event in history["events"]:
        index = event["focus"]
        print(event["name"], event["action"], "selected head", index)
        if index is None:
            print("No head qualified. See reports for each candidate.")
            continue
        selected = event["reports"][index]
        print(f"{selected['passed']}/9 checks passed")
        for name, check in selected["certificates"].items():
            print(f"  {name:<14} {check['status']}")
    return history


def trial(kind, root, ledger, *, capacity="9/20"):
    """Run one synthetic example. No user-supplied CSV files are read."""
    start = perf_counter()
    n = 12000

    def ids(role):
        size = 1000 if role == "reference" else n
        return [f"{kind}-{role}-{i}" for i in range(size)]

    def reader(role):
        def stream():
            # A strong signal and a weak ambient feature. Each fifth unit is high.
            for i, key in enumerate(ids(role)):
                high = int(i % 5 == 0)
                features = [i % 7, 10 + 4 * high]
                label = high if kind == "binary" else 200 + 600 * high
                yield key, features, label
        return stream

    policy = dict(miss="3", false_alarm="1", review="1/10", capacity=capacity)
    scale = {} if kind == "binary" else dict(lower=0, upper=1000, unit="kW")
    task = Task.design(
        IdentityEncoder("synthetic-ambient-signal-v1"), reader("reference"),
        kind=kind, name="Artificial " + kind, ambient=1, score_index=1,
        cuts=[12], n_screen=n, n_train=n,
        periods=[dict(name="batch1", n=n, policy=policy)], **scale,
    )
    # Keep the expected identifiers independently of the exported evidence.
    plan_id = task.plan_id
    print(kind, "plan", plan_id, flush=True)
    track = task.start(
        reader("reference"), reader("screen"), reader("train"),
        screen_keys=ids("screen"), train_keys=ids("train"),
        ledger=ledger, cohort="synthetic-" + kind, out=root / (kind + "-track"),
        expected_id=plan_id, disjoint=True,
    )
    initial = track.status()
    tip = initial["tip"]
    print("Initial tip", tip, flush=True)
    if initial["state"] == "PENDING":
        event = task.observe(
            track, reader("batch1"), name="batch1", keys=ids("batch1"),
            expected_id=tip,
        )
        tip = event["event_id"]
    elif initial["state"] != "STOPPED":
        raise RuntimeError("Unexpected state. Stop and inspect the ledger.")
    print("Trusted tip", tip, flush=True)
    print(f"Design through decision {(perf_counter() - start):.3f} s")

    evidence = root / (kind + ".json")
    track.export(evidence, expected_id=tip)
    replay(evidence, tip)
    # The recorded decision and the current authorization can differ.
    status = track.status()
    print("Live authority", status["state"])
    if status["state"] == "ACTIVE" and status["tip"] == tip:
        api = task.inference(track, expected_id=tip)
        start = perf_counter()
        symbol = api.message([3, 14], subject="synthetic-" + kind + "-input")
        result = api.decode(symbol)
        elapsed = (perf_counter() - start) * 1000
        print("One symbol", symbol, "score", str(result.score),
              scale.get("unit", ""), "review", result.flag)
        print(f"One local message and decode {elapsed:.2f} ms")
    else:
        print("Withheld prediction. Keep human review in place.")
    return tip


def run(root, kind):
    ledger = PrivacyLedger(root / "synthetic.sqlite")
    for entry in ("regression", "binary") if kind == "both" else (kind,):
        trial(entry, root, ledger)
    print("Synthetic ledger", ledger.status())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("regression", "binary", "both"))
    parser.add_argument("--out", type=Path, help="New directory for artificial run files")
    parser.add_argument("--verify", type=Path, help="Replay a saved trial JSON")
    parser.add_argument("--tip", help="Independently retained history identifier")
    args = parser.parse_args()
    if args.verify is not None:
        if not args.tip or args.kind or args.out:
            parser.error("Use --verify FILE --tip ID alone")
        replay(args.verify, args.tip)
    elif args.tip is not None:
        parser.error("--tip requires --verify")
    elif args.out is not None:
        args.out.mkdir(mode=0o700, exist_ok=False)
        run(args.out, args.kind or "both")
    else:
        with TemporaryDirectory() as work:
            run(Path(work), args.kind or "both")


if __name__ == "__main__":
    main()
