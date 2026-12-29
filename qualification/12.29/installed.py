"""Installed-path equivalent of Phase 12.28 check.py. CertHead project, Apache-2.0."""
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
import argparse, json, sys, unittest, runpy, zipfile

ROOT=Path(sys.argv.pop(1)).resolve()
RC3=ROOT/"reference"/"CertHead-Phase-12.25-RC3.zip"
def require(ok,message):
    if not ok:
        raise ValueError(message)

def inventory():
    records=ROOT/"SHA256SUMS"
    listed=set()
    for line in records.read_text("ascii").splitlines():
        key,name=line.split("  ",1)
        p=ROOT/name
        require(p.resolve().is_relative_to(ROOT) and not p.is_symlink() and p not in listed, name)
        require(sha256(p.read_bytes()).hexdigest()==key, "Content changed in "+name)
        listed.add(p)
    for p in ROOT.rglob("*"):
        if p.is_file() and p.parent!=ROOT and "__pycache__" not in p.relative_to(ROOT).parts:
            require(p in listed, "Unexpected file in a study directory "+p.name)
    return len(listed)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full",action="store_true",help="Also replay earlier reports, compare 87 public cases and run unit tests")
    args=parser.parse_args()
    files=inventory()
    require(sha256(RC3.read_bytes()).hexdigest()=="db73bb4091f3d6dfc5dbb99ff99d3d16e906e48ee54ab6d4eca1298a595c63f6","RC3 pin")
    require((ROOT/"study/frontier.py").read_bytes()==(ROOT/"source/src/certhead_unified/_frontier.py").read_bytes(),"Different operating tests")
    require(runpy.run_path(str(ROOT/"study/build.py"))["build"]()==(ROOT/"CertHead-Phase-12.28-Assessment.html").read_bytes(),"Interface build")
    from contextlib import nullcontext
    require(sys.prefix!=sys.base_prefix, 'Expected fresh virtual environment')
    with nullcontext(sys.prefix) as work:
        import certhead_unified as u
        require(Path(u.__file__).resolve().is_relative_to(Path(work).resolve()),"Unexpected installation")
        pre=u.preflight()
        require(u.__version__=="0.1.0rc4.dev28","Unexpected version")
        answer={}
        for name in ("access","audit","blocks"):
            d=u.aggregate(name)
            d["data"]["delay"]="11/200"
            d["data"]["parameters"]["common_max"]="1/40"
            assessment=u.evaluate(d)
            answer[name]=u.recheck(d,assessment)["completions"]
        require(answer==dict(access="all",audit="some",blocks="none"),"Joint stress result")
        tests=old=published=0
        browser={p.name for p in (ROOT/"examples").glob("*.json")}
        require(len(browser)==11 and browser=={p.name for p in (ROOT/"records").glob("*.json")},"Projection pairs")
        for name in sorted(browser):
            u.recheck(u.load(ROOT/"examples"/name),u.load(ROOT/"records"/name))
        fitted=u.evaluate(u.aggregate("access"))
        supplied=u.load(ROOT/"records"/"access.json")
        fit=fitted["report"]["result"]["decoder"]
        require(fit["ticks"]==[0,2] and fit["origin"]=="certhead-ai 2.1.0","Stable fit")
        require(all(fitted[t]==supplied[t] for t in ("projection","frontier")),"Fitted and supplied comparisons differ")
        compared=0
        if args.full:
            study=runpy.run_path(str(ROOT/"study/regression.py"))["run"](u)
            require(study==u.load(ROOT/"study/regression.json"),"Published comparisons")
            compared=study["matched"]
            result=u.check()
            require(result["examples_checked"]==38 and result["verified"] is True,"Self check")
            with TemporaryDirectory() as folder:
                with zipfile.ZipFile(RC3) as z:
                    z.extractall(folder)
                cases=Path(folder)/RC3.stem/"examples"
                for key in u.EXAMPLES:
                    if key in u.LEGACY:
                        req=u.load(cases/"inputs"/(key+".json"))
                        report=u.load(cases/"reports"/(key+".json"))
                        require(report["versions"]["certhead-unified"]=="0.1.0rc2",key)
                        u.verify(req,report)
                        old+=1
                    else:
                        req,report,receipt=[u.load(cases/key/(k+".json")) for k in ("request","report","receipt")]
                        require(report["versions"]["certhead-unified"]=="0.1.0rc3",key)
                        u.verify(req,report,receipt=receipt)
                        published+=1
                    require(u.canonical(req)==u.canonical(u.example(key)),key)
            suite=unittest.defaultTestLoader.discover(str(ROOT/"source"/"tests"))
            run=unittest.TextTestRunner(verbosity=1).run(suite)
            require(run.wasSuccessful() and run.testsRun==61 and not run.skipped,"Unit tests")
            tests=run.testsRun
        return dict(verified=True,full=args.full,python=sys.version.split()[0],files=files,
                    runtime=pre["packages"],software=u.__version__,stress=answer,tests=tests,
                    fitted_equals_supplied=True,browser_records=len(browser), public_cases=compared,rc2_reports=old,rc3_triples=published,external_replication=False,
                    ran_models=False,field_validation=False,operating_permission=False)

if __name__=="__main__":
    print(json.dumps(main(),indent=2,sort_keys=True))
