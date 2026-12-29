"""Verify the extracted release. No network, installation or fresh model inference."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys

ROOT=Path(__file__).resolve().parent


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def integrity():
    names=set()
    for entry in (ROOT/"SHA256SUMS").read_text(encoding="ascii").splitlines():
        ref,name=entry.split("  ",1)
        f=(ROOT/name).resolve()
        require(name not in names and f.is_relative_to(ROOT) and f.is_file()
                and sha256(f.read_bytes()).hexdigest()==ref,"Different or missing "+name)
        names.add(name)
    require({"requirements.lock","run.py","language/receipt.json","check.py"}<=names,"Incomplete manifest")
    return len(names)


def tool(*args):
    result=subprocess.run([sys.executable,"-ISB",*args],cwd=ROOT,capture_output=True,text=True)
    if result.returncode:
        raise ValueError("Check failed in "+str(args[0])+"\n"+result.stderr[-1000:])
    return result.stdout


def check_records(u):
    from certhead_unified import evidence
    from certhead_unified.pipeline import calculate
    prior=u.load(evidence.DATA/"index.json")
    decisions={}
    for name in u.EXAMPLES:
        req=u.load(ROOT/"examples"/"inputs"/(name+".json"))
        rep=u.load(ROOT/"examples"/"reports"/(name+".json"))
        evidence.same(req,u.example(name),"Changed request "+name)
        require(evidence.release(rep)==u.__version__,"Version mismatch "+name)
        receipt=u.verify(req,rep)
        require(receipt["verified"] and not receipt["operating_permission"],name)
        require(evidence.as_release(rep,evidence.OLD)["report_sha256"]==prior["examples"][name],
                "Earlier example differs "+name)
        decisions[name]=receipt["status"]
    require(set(decisions)==set(prior["examples"]),"Study inventory")
    chain=calculate()
    require(evidence.pipeline_as(chain,evidence.OLD)["report_sha256"]==prior["pipeline"],"Earlier pipeline")
    rec=evidence.compare(evidence.read_records(ROOT/"language"),chain,u.__version__)
    embedded=evidence.compare(evidence.read_records(evidence.DATA/"evidence"),chain,u.__version__)
    evidence.same(rec,embedded,"Evidence differs between the wheel and archive")
    return decisions,rec


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--quick",action="store_true",help="Check every archived example, receipt and linked decision only")
    args=p.parse_args()
    count=integrity()
    activate=runpy.run_path(str(ROOT/"run.py"))["activate"]
    with activate() as workspace:
        import certhead_unified as u
        from certhead_unified import evidence
        decisions,audit=check_records(u)
        out=dict(verified=True,version=u.__version__,manifest_entries=count,
                 decisions=decisions,individual_reports=len(decisions),earlier_reports_matched=len(decisions),
                 evidence_files=audit["records_checked"],pipeline_verified=True,
                 pipeline_sha256=audit["pipeline_sha256"],full_checks=not args.quick,
                 ran_models=False,external_replication=False,field_validation=False,operating_permission=False)
        if not args.quick:
            short=json.loads(tool("proof/short.py"))
            evidence.same(short,u.load(ROOT/"proof/short.json"),"Different arithmetic bound")
            controls=u.load(ROOT/"proof/results.json")
            boundary={}
            for name,item in controls["cases"].items():
                counts=item["input"]
                rep=u.assess(counts)
                v=rep["result"]["verification"]
                diagnosis=u.screen(counts)
                evidence.same(evidence.as_release(rep,evidence.OLD)["report_sha256"],
                              item["report_sha256"],"Prior boundary report")
                require(rep["decision"]["status"]==item["decision"] and v["selected"]==item["margins"]
                        and v["first_failure"]==item["first_failure"],name)
                if diagnosis["status"]=="family_excluded":
                    require(item["decision"]=="family_excluded","Unsupported exclusion")
                boundary[name]=diagnosis["status"]
            module=runpy.run_path(str(ROOT/"qualification/compare_paths.py"))
            actual=module["study"](False)
            expected=u.load(ROOT/"qualification/paths.json")
            evidence.same(actual["studies"],expected["studies"],"Changed comparison")
            tool("qualification/pipeline_test.py")
            refs=runpy.run_path(str(ROOT/"qualification/compare.py"))["compare"]()
            for rel in ("source/tests/test_unified.py","source/tests/test_screen.py",
                        "source/tests/test_evidence.py","stable_study/test_stable.py"):
                env=dict(os.environ,PYTHONPATH=workspace,PYTHONNOUSERSITE="1",PYTHONDONTWRITEBYTECODE="1")
                subprocess.run([sys.executable,"-SB",str(ROOT/rel)],check=True,cwd=workspace,env=env)
            tool("checker/check_policy.py","--all")
            tool("checker/test_policy.py")
            tool("qualification/joint.py")
            page=Path(workspace)/"index.html"
            tool("reader/build.py","--out",str(page))
            require(page.read_bytes()==(ROOT/"reader/index.html").read_bytes(),"Reader differs")
            result=json.loads(tool("run.py","demo","joint","--summary"))
            require(result["status"]=="transcript_limit_failed","Command failed")
            out.update(screen_comparisons=sum(x["cases"] for x in actual["studies"].values()),
                       sharp_limit=short["maximum"],diagnostics=boundary,earlier_comparisons=refs)
    print(json.dumps(out,indent=2,sort_keys=True))


if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,TypeError,KeyError,ArithmeticError,ImportError,RuntimeError,
            RecursionError,subprocess.CalledProcessError) as exc:
        print("Release verification stopped. "+str(exc),file=sys.stderr)
        raise SystemExit(2)
