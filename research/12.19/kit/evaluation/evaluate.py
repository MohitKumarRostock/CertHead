"""Portable, offline evaluation of CertHead research candidate 0.1.0rc2."""
import argparse
from copy import deepcopy
from fractions import Fraction as Q
from hashlib import sha256
import json
import platform
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter

ROOT=Path(__file__).resolve().parents[1]
VERSION="0.1.0rc2"
WHEEL="certhead_unified-"+VERSION+"-py3-none-any.whl"
PIN="c6bf5396f611565c5de82237e1cab99556222d7d84091a8266053b4f8b42dd57"
LOCK="99034393166678db95cd0e211ae6ee4c1409ab141cc80b1969429c191b90fc97"
FLAGS=dict(external_replication=False,operating_permission=False,field_validation=False)
STATUSES=("all_original_optima","some_original_optima","revision_required","family_excluded")
PLAN="certhead.evaluation.plan/2"
RETURN="certhead.evaluation.observations/2"


def require(condition,message):
    if not condition:
        raise ValueError(message)


def encoded(data):
    return json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def digest(data):
    return sha256(encoded(data)).hexdigest()


def read(path):
    def unique(items):
        obj=dict(items)
        require(len(obj)==len(items),"Duplicate key")
        return obj
    def nonfinite(_):
        raise ValueError("Nonfinite number")
    with Path(path).open("rb") as f:
        raw=f.read(2097153)
    require(len(raw)<=2097152,"Record exceeds 2 MiB")
    return json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=nonfinite)


def save(path,data):
    text=json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+"\n"
    with Path(path).open("x",encoding="utf-8",newline="\n") as f:
        f.write(text)


def validate(p):
    require(type(p) is dict and set(p)=={"role","prior_access","digest_source","candidate_sha256",
             "table","prediction","reasoning","predicted_margin"},"Unexpected plan fields")
    require(p["role"] in ("project_rehearsal","outside_reviewer"),"State role")
    require(p["candidate_sha256"]==PIN,"Candidate reference does not match")
    for key in ("prior_access","digest_source","reasoning"):
        require(type(p[key]) is str and 1<=len(p[key].strip())<=4000,"Complete "+key)
    require(p["prediction"] in STATUSES,"Unknown decision prediction")
    value=p["predicted_margin"]
    if value is not None:
        require(type(value) is str and len(value)<80 and str(Q(value))==value,
                "Use a reduced rational string or null")
        require((Q(value)>0)==(p["prediction"]!="family_excluded"),"Inconsistent prediction")
    table=p["table"]
    require(type(table) is dict and set(table)=={"responses","allowance","counts"},"Table fields")
    q=table["responses"]
    require(type(q) is int and 2<=q<=32,"Catalogue size")
    rows=table["counts"]
    require(type(rows) is list and len(rows)==2,"Two rows needed")
    for row in rows:
        require(type(row) is list and len(row)==5 and
                all(type(i) is int and 0<=i<=5000 for i in row),"Five nonnegative integer counts")
        require(q!=2 or row[-1]==0,"Two different errors require three answers")
    n=sum(map(sum,rows))
    require(1<=n<=5000 and type(table["allowance"]) is int and
            0<=table["allowance"]<=n,"Number of cases or allowance")
    return p


def seal(plan):
    return dict(format=PLAN,plan=validate(plan),plan_sha256=digest(plan),lock_sha256=LOCK)


def planned(record):
    require(type(record) is dict and "plan" in record and
            encoded(record)==encoded(seal(record["plan"])),"Plan record differs")
    return record["plan"]


def distribution():
    """Check the lock and all wheels before invoking the software."""
    raw=(ROOT/"requirements.lock").read_bytes()
    require(sha256(raw).hexdigest()==LOCK,"Different requirements.lock")
    wheels={}
    for entry in raw.decode("ascii").splitlines():
        package,reference=entry.split(" --hash=sha256:")
        name,version=package.split("==")
        wheel=name.replace("-","_")+"-"+version+"-py3-none-any.whl"
        actual=sha256((ROOT/"dist"/wheel).read_bytes()).hexdigest()
        require(actual==reference,"Wheel does not match the lock: "+wheel)
        wheels[wheel]=actual
    require(wheels.get(WHEEL)==PIN and len(wheels)==3,"Candidate identity differs")
    return dict(lock_sha256=LOCK,wheels=wheels)


def command(work,script,*args,reject=None):
    got=subprocess.run([sys.executable,"-ISB",ROOT/script,*args],cwd=work,
                       capture_output=True,text=True)
    if reject:
        require(got.returncode==2 and not got.stdout and reject in got.stderr,
                "Expected rejection did not occur")
        return True
    if got.returncode!=0:
        print(got.stderr[-1600:],file=sys.stderr)
        raise ValueError("Calculation stopped in "+script)
    return json.loads(got.stdout)


def additional(work,plan):
    raw=dict(format="certhead.counts.review/1",name="reviewer_case",**plan["table"])
    save(work/"given.json",raw)
    screen=command(work,"run.py","screen","given.json")
    report=command(work,"run.py","assess","given.json")
    save(work/"full.json",report)
    receipt=command(work,"run.py","verify","given.json","full.json")
    save(work/"receipt.json",receipt)
    check=command(work,"run.py","verify","given.json","full.json","--receipt","receipt.json")
    finite=command(work,"checker/check_policy.py","given.json","full.json")
    v=report["result"]["verification"]
    status=report["decision"]["status"]
    require(receipt["verified"] is True and receipt["status"]==status==finite["finite_status"]
            and encoded(receipt)==encoded(check) and finite["margins"]==v["selected"]
            and screen["input_sha256"]==report["input_sha256"]==digest(raw)
            and screen["status"] in ("family_excluded","unresolved")
            and (screen["status"]=="unresolved" or status=="family_excluded")
            and all(x[k] is False for x in (screen,receipt,report) for k in FLAGS)
            and finite["operating_permission"] is False,"Decision or scope differs")
    altered=deepcopy(report)
    altered["decision"]["status"]=STATUSES[0] if status==STATUSES[-1] else STATUSES[-1]
    del altered["report_sha256"]
    altered["report_sha256"]=digest(altered)
    save(work/"altered.json",altered)
    rejected=command(work,"run.py","verify","given.json","altered.json",reject="Replay differs")
    save(work/"incorrect.json",dict(receipt,verified=False))
    invalid=command(work,"run.py","verify","given.json","full.json","--receipt","incorrect.json",
                    reject="Receipt differs")
    agrees=status==plan["prediction"] and plan["predicted_margin"] in (None,v["selected"][2])
    return dict(decision=status,margins=v["selected"],first_failure=v["first_failure"],
                agreement=agrees,modified_decision_rejected=rejected,modified_receipt_rejected=invalid,
                screen=screen,report=report,receipt=receipt,finite_receipt=finite)


def observe(lock):
    plan=planned(lock)
    identity=distribution()
    with tempfile.TemporaryDirectory() as temp:
        work=Path(temp)
        custom=additional(work,plan)
        print("Checking registered studies and archived evidence.",file=sys.stderr,flush=True)
        studies=command(work,"run.py","check")
        audit=command(work,"run.py","audit",ROOT/"language")
        linked=command(work,"run.py","pipeline","--verify",ROOT/"language/pipeline.json")
        require(studies["examples_checked"]==len(studies["decisions"])==16
                and studies["pipeline_verified"] is True and audit["version"]==VERSION
                and all(x["verified_by"]==VERSION and x["ran_models"] is False
                        and x["records_checked"]==7 and all(x[k] is False for k in FLAGS)
                        for x in (studies,audit))
                and all(x["verified"] is True for x in (studies,audit,linked))
                and linked["mode"]=="score_replay" and linked["operating_permission"] is False
                and linked["report_sha256"]==studies["pipeline_sha256"]==audit["pipeline_sha256"],
                "Linked calculation or verification scope differs")
        return dict(distribution=identity,individual=studies,pipeline=linked,reviewer_case=custom,
                    evidence_audit=audit,**FLAGS)


def evaluate(lock):
    start=perf_counter()
    evidence=observe(lock)
    host=dict(python=platform.python_version(),system=platform.system(),machine=platform.machine(),
              elapsed_seconds=round(perf_counter()-start,3))
    return dict(format=RETURN,registration=lock,evidence=evidence,local_observation=host,
                external_status="requires_human_review",**FLAGS)


def check_return(lock,result):
    planned(lock)
    require(type(result) is dict and set(result)=={"format","registration","evidence",
            "local_observation","external_status",*FLAGS},"Unexpected return fields")
    require(result["format"]==RETURN and all(result[k] is False for k in FLAGS) and
            result["external_status"]=="requires_human_review","Invalid claims")
    require(encoded(result["registration"])==encoded(lock),"Registration mismatch")
    host=result["local_observation"]
    require(type(host) is dict and set(host)=={"python","system","machine","elapsed_seconds"} and
            all(type(host[k]) is str for k in ("python","system","machine")) and
            type(host["elapsed_seconds"]) in (int,float) and 0<=host["elapsed_seconds"]<float("inf"),
            "Malformed local observations")
    return result["evidence"]


def summary(record):
    case=record["evidence"]["reviewer_case"]
    return dict(archived_decisions=len(record["evidence"]["individual"]["decisions"]),
                pipeline_verified=record["evidence"]["pipeline"]["verified"],
                proposed=record["registration"]["plan"]["prediction"],decision=case["decision"],
                margins=case["margins"],agreement=case["agreement"],
                screen=case["screen"]["status"],modified_receipt_rejected=case["modified_receipt_rejected"],
                modified_decision_rejected=case["modified_decision_rejected"],
                external_status=record["external_status"],**FLAGS)


def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    sub=p.add_subparsers(dest="mode",required=True)
    for mode,helptext in (("freeze","Record a plan before assessing a new case"),
                          ("run","Replay and evaluate a previously registered case"),
                          ("compare","Recompute using a separately retained registration")):
        s=sub.add_parser(mode,help=helptext,allow_abbrev=False)
        s.add_argument("input",type=Path)
        if mode=="compare":
            s.add_argument("returned",type=Path)
        else:
            s.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    try:
        data=read(a.input)
        if a.mode=="freeze":
            lock=seal(data)
            distribution()
            save(a.out,lock)
            out=dict(plan_sha256=lock["plan_sha256"],candidate_sha256=PIN,lock_sha256=LOCK,ran_candidate=False)
        else:
            if a.mode=="compare":
                record=read(a.returned)
                original=check_return(data,record)
                require(encoded(original)==encoded(observe(data)),"Returned calculation differs")
                out=dict(summary(record),matched_recalculation=True,host_and_time_authenticated=False)
            else:
                require(not a.out.exists(),"Output path already exists")
                record=evaluate(data)
                save(a.out,record)
                out=summary(record)
        print(json.dumps(out,sort_keys=True,indent=2))
        return 1 if out.get("agreement") is False else 0
    except (ValueError,TypeError,ArithmeticError,LookupError,OSError,RecursionError,RuntimeError) as exc:
        print("Evaluation stopped. "+str(exc),file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
