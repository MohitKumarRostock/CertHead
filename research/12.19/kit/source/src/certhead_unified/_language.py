"""Paired local scoring and exact replay of the same bounded-response registers."""
from pathlib import Path
import json
from . import _scoring as adapter
from ._margins import check, digest

PINS = {
    "orders":"4d6eb9ff22f6f84f975b2255d74eea204a73db28d0546d68e79f477614720195",
    "orders_swap":"e214eea59f500b5fb6faeeb7e8a1cd4b12bb77aa8f6b99217441dedb5065e7e2"
}


def calculate(name, cache):
    plan,spec = adapter.experiment()
    check(name in PINS, "Unrecognized language study")
    if cache is None:
        registers = [json.loads((adapter.ROOT/(key+"_scores.json")).read_bytes()) for key in PINS]
        environment = None
    else:
        computed,registers = adapter.calculate(Path(cache))
        check(computed["run"]["controls_match"],"Control cases differ")
        environment = {k:computed["run"][k] for k in ("python","machine","system","packages")}
    cases = {}
    entries = 0
    for (key,pin),register in zip(PINS.items(),registers,strict=True):
        check(digest(register)==pin,"Score register differs for "+key)
        answers = []
        texts = adapter.inputs(spec,key=="orders_swap")
        for row,source,text in zip(register["cases"],spec["cases"],texts,strict=True):
            check(row["prompt"]==text and all(row[f]==source[f] for f in ("id","code","reference")),
                  "Changed prompt or reference")
            for role in ("primary","alternative"):
                item = row[role]
                scores = list(map(sum,item["logp_nano"]))
                entries += sum(map(len,item["logp_nano"]))
                chosen = scores.index(max(scores))
                check(chosen==item["answer"] and spec["responses"][chosen]==item["text"],
                      "Reply differs from scores")
            answers.append([row["id"],row["primary"]["answer"],row["alternative"]["answer"]])
        cases[key] = adapter.aggregate(key,plan,register)
        if cache is not None:
            check(cases[key]==computed[key],"Different aggregate")
    check(entries==2160,"Incomplete score evidence")
    return cases[name],dict(variant=name, register_sha256=dict(PINS), paired=adapter.compare(*registers),
                            score_entries=entries,checked_answers=120,reran_models=cache is not None,
                            environment=environment,paired_inputs=cases,plan_sha256=adapter.PLAN,
                            operating_permission=False)
