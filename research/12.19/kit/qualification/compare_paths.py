"""Assess only existence via two computational paths. No model inference or installation."""
from hashlib import sha256
import argparse
import json
from pathlib import Path
import platform
from random import Random
import runpy
from statistics import median
from time import perf_counter_ns

ROOT=Path(__file__).resolve().parents[1]


def table(rows,r=0,q=2):
    return dict(name="trial",format="certhead.counts.review/1",counts=rows,allowance=r,responses=q)


def groups():
    rand=Random(1219)
    seeded=[]
    for i in range(84):
        q=2+i%3
        n=rand.randrange(80,241)
        a,b,h=rand.randrange(17),rand.randrange(1,36),rand.randrange(45)
        k=rand.randrange(8) if q>2 else 0
        seeded.append(table([[n,a,i%4,h,k],[i%6,i%5,b,i%3,k]],i%7,q))
    near=[table([[1757-h-(d-15),d-15,0,h,0],[0,15,29,0,0]],r)
          for d in range(339,346) for h in (0,60) for r in (0,1)]
    feasible=[table([[90-k,0,0,10,0],[0,0,k,0,0]]) for k in range(5,13)]
    return dict(seeded=seeded,near_boundary=near,small=feasible)


def summarize(data):
    from certhead_unified import screen,assess
    rows=[]
    for x in data:
        s=screen(x)
        full=assess(x)
        yes=full["result"]["finding"]["family_support"]
        excluded=s["status"]=="family_excluded"
        if excluded and yes:
            raise ValueError("False exclusion "+s["input_sha256"])
        rows.append(dict(input=x,screen=s["status"],screen_sha256=digest(s),
                         report_sha256=full["report_sha256"],feasible=yes,
                         margin=full["result"]["verification"]["selected"][2]))
    return rows


def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def trial(data,staged):
    import certhead_unified as u
    answers=[]
    start=perf_counter_ns()
    for x in data:
        if staged and u.screen(x)["status"]=="family_excluded":
            answers.append(False)
        else:
            answers.append(u.assess(x)["result"]["finding"]["family_support"])
    duration=perf_counter_ns()-start
    return answers,duration


def study(measure):
    out={}
    times={}
    for label,data in groups().items():
        rows=summarize(data)
        expected=[x["feasible"] for x in rows]
        n=len(rows)
        excluded=sum(r["screen"]=="family_excluded" for r in rows)
        out[label]=dict(cases=n,feasible=sum(expected),excluded=excluded,
                        unresolved_infeasible=n-sum(expected)-excluded,
                        false_exclusions=0,records=rows)
        if measure:
            dur={"direct":[],"staged":[]}
            for pair in range(4):
                for staged in (False,True) if pair%2==0 else (True,False):
                    answers,ns=trial(data,staged)
                    if answers!=expected:
                        raise ValueError("Decision differs")
                    dur["staged" if staged else "direct"].append(ns)
            times[label]={k:dict(nanoseconds=v,median_seconds=median(v)/1e9) for k,v in dur.items()}
    result=dict(studies=out,decision="existence",external_replication=False,operating_permission=False)
    if measure:
        result.update(elapsed=times,system=platform.system(),machine=platform.machine(),python=platform.python_version())
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measure",action="store_true")
    args=parser.parse_args()
    with runpy.run_path(str(ROOT/"run.py"))["activate"]():
        print(json.dumps(study(args.measure),sort_keys=True,indent=2))
