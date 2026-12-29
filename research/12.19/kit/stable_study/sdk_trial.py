"""Exercise CertHead v2.1.0 on newly generated artificial records only."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from certhead import IdentityEncoder, PrivacyLedger, Task, __version__, verify_renewal


def require(condition, label):
    if not condition:
        raise ValueError(label)


def experiment():
    require(__version__ == "2.1.0", "Expected the unchanged stable library")
    n = 12000
    periods = [dict(name=name, n=n, policy=dict(miss="3", false_alarm="1", review="1/10",
                                               capacity=capacity))
               for name, capacity in (("ordinary", "9/20"), ("restricted", "1/20"))]

    def ids(role):
        count = 1000 if role == "reference" else n
        return [f"artificial17-{role}-{i}" for i in range(count)]

    def reader(role):
        def generate():
            for i, key in enumerate(ids(role)):
                y = int(i % 5 == 0)
                yield key, [i % 7, 10 + 4*y], y
        return generate

    task = Task.design(
        IdentityEncoder("certhead-artificial-two-bins17"),
        reader("reference"), kind="binary", name="Artificial binary score",
        ambient=1, score_index=1, cuts=[12], n_screen=n, n_train=n, periods=periods,
    )
    return task, reader, ids


def report(trace, task):
    require(trace["complete"] and trace["deployable"] is False and
            trace["plan"] == task.plan, "Plan or historical scope differs")
    periods = []
    for event in trace["events"]:
        i = event["focus"]
        checks = event["reports"][i]["certificates"] if i is not None else {}
        require(event["deployable"] is False, "Historical decision only")
        periods.append(dict(name=event["name"], n=event["n"], head=i,
                            action=event["action"], passed=event["passed"],
                            certificates=checks, candidates=len(event["reports"])))
    return dict(format="certhead.artificial.history/1", stable=__version__,
                plan_id=task.plan_id, history_id=trace["tip"], periods=periods,
                screen=trace["base"]["gate"]["action"], artificial=True,
                field_validation=False, operating_permission=False)


def run(out):
    task, reader, ids = experiment()
    out.mkdir(mode=0o700, exist_ok=False)
    with TemporaryDirectory() as folder:
        local = Path(folder)
        ledger = PrivacyLedger(local/"synthetic.sqlite")
        track = task.start(reader("reference"), reader("screen"), reader("fit"),
                           screen_keys=ids("screen"), train_keys=ids("fit"),
                           ledger=ledger, cohort="artificial17", out=local/"track",
                           expected_id=task.plan_id, disjoint=True)
        initial = track.status()
        tip = initial["tip"]
        if initial["state"] == "PENDING":
            for period in task.plan["periods"]:
                name = period["name"]
                event = task.observe(track, reader(name), name=name, keys=ids(name), expected_id=tip)
                tip = event["event_id"]
        else:
            require(initial["state"] == "STOPPED", "Unexpected screen state")
        history = out/"history.json"
        track.export(history, expected_id=tip)
        result = report(verify_renewal(history, expected_id=tip), task)
        (out/"summary.json").write_text(json.dumps(result, indent=2, sort_keys=True)+"\n",
                                       encoding="utf8")
        return result


def replay(path, tip):
    task, _, _ = experiment()
    trace = verify_renewal(path, expected_id=tip)
    return report(trace, task)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="mode", required=True)
    cmd.add_parser("run").add_argument("out", type=Path)
    replay_cmd = cmd.add_parser("replay")
    replay_cmd.add_argument("history", type=Path)
    replay_cmd.add_argument("tip")
    opt = parser.parse_args()
    result = run(opt.out) if opt.mode == "run" else replay(opt.history, opt.tip)
    print(json.dumps(result, sort_keys=True, indent=2))
