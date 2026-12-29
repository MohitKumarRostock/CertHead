"""Native qualification of the unmodified RC5 archive. No model files, remote services or user records."""
import argparse, hashlib, json, os, platform, shutil, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from time import monotonic

HERE=Path(__file__).resolve().parent
ARCHIVE=HERE/"CertHead-0.1.0rc5.zip"
PIN="456e249e750193247fefa75873bc1f43c57c7aa5bfd433c9c3ebc0db3930590a"
WHEEL="92d8a26df815c27d3346ee42dfdeb6fda7964bff535e4ed1755c8aa9c81806fc"
FLAGS=dict(external_replication=False,field_validation=False,operating_permission=False,ran_models=False)

def check(ok,why):
    if not ok:
        raise ValueError(why)

def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def key(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode("ascii")).hexdigest()

def scope(report):
    check(all(report.get(k) is False for k in ("external_replication","field_validation","operating_permission")),"Scope differs")

def scientific(x):
    # Only runtime identity and platform fields differ across the declared targets.
    return {k:{a:b for a,b in x[k].items() if a not in ("architecture","system","python")}
            for k in ("core","comparison","language","cost","enumeration")}

def qualify(archive,target,output):
    check(file_hash(archive)==PIN,"Wrong candidate archive")
    check(not output.exists(),"Choose a new evidence path")
    env=dict(os.environ,PIP_NO_INDEX="1",PIP_CONFIG_FILE=os.devnull,PIP_DISABLE_PIP_VERSION_CHECK="1",
             PYTHONDONTWRITEBYTECODE="1",PYTHONNOUSERSITE="1")
    with tempfile.TemporaryDirectory(prefix="ch31-") as work:
        temp=Path(work).resolve()
        with zipfile.ZipFile(archive) as z:
            check(z.testzip() is None and len(z.namelist())==176,"Archive inventory")
            z.extractall(temp)
        root=temp/ARCHIVE.stem
        facts=json.loads(subprocess.check_output([target,"-ISB","-c",
            "import platform,json; print(json.dumps([platform.system(),platform.machine(),platform.python_implementation(),platform.python_version()]))"],env=env,cwd=temp))
        osname,cpu,impl,version=facts
        check(osname==platform.system() and impl=="CPython" and version.startswith(("3.12.","3.13.")),"Target interpreter")
        check(file_hash(next((root/"dist").glob("certhead_unified*.whl")))==WHEEL,"Candidate wheel")
        result=dict(format="certhead.qualification/12.32",archive=PIN,wheel=WHEEL,
           script=file_hash(Path(__file__)),python=version,installer_host=platform.python_version(),
           system=osname,machine=cpu,platform=platform.platform(),ci={k:os.getenv(k) for k in
           ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","RUNNER_OS","RUNNER_ARCH","ImageOS","ImageVersion")},
           stages={},**FLAGS)
        commands={"calculation":[target,"-ISB","check.py","--full"],
                  "installation":[sys.executable,"-IB","qualification/test_installer.py",".","--python",target],
                  "transition":[sys.executable,"-IB","qualification/transition.py","--python",target]}
        def execute(label):
            print("Starting "+label,flush=True)
            start=monotonic()
            try:
                p=subprocess.run(commands[label],capture_output=True,cwd=root,env=env,timeout=1300)
                if p.returncode:
                    return dict(status="failed",code=p.returncode,detail=p.stderr.decode("utf-8","replace")[-3000:])
                data=json.loads(p.stdout)
                scope(data)
                if label=="calculation":
                    check(data["all_requested_checks_passed"] is True and data["full"] is True and data["ran_models"] is False,"Incomplete calculation")
                    check((data["python"],data["architecture"])==(version,cpu),"Target identity")
                    check(data["inventory"]["files"]==175,"Inventory")
                    check(data["core"]["tests"]==72 and data["core"]["registered"]==38,"Software tests")
                    check(data["language"]["verified"] is True,"Score replay")
                elif label=="installation":
                    check(data["target"]==version and data["wheels"]["certhead-unified"]==WHEEL,"Installed version")
                    if data["skipped"]:
                        return dict(status="incomplete",data=data)
                    baseline=json.loads((root/"validation/install-312.json").read_bytes())
                    check(len(data["passed"])==14 and data["passed"]==baseline["passed"],"Installer results")
                else:
                    check(data["interpreter"]==version and data["candidate_wheel"]==WHEEL,"Transition identity")
                    check([s["stage"] for s in data["states"]]==["published","trial","rollback","restored"],"Transition stages")
                    check(all(s["original_verified"] and s["stable_files"]==109 for s in data["states"]),"Stable verification")
                    check(data["installed_workbench_matches"] and data["installed_review_matches"],"Installed interface")
                    check(len(data["duplicate_provider"]["rejected"])==9 and data["restored_cost"]["verified"],"Restored evidence")
                return dict(status="passed",seconds=round(monotonic()-start,2),data=data)
            except Exception as exc:
                return dict(status="failed",detail=str(exc)[-1200:])
        with ThreadPoolExecutor(max_workers=3) as pool:
            jobs={pool.submit(execute,k):k for k in commands}
            for job in as_completed(jobs):
                label=jobs[job]
                stage=result["stages"][label]=job.result()
                print(label,stage["status"],stage.get("detail",""),flush=True)
        calc=result["stages"]["calculation"]
        if calc["status"]=="passed":
            result["scientific_sha256"]=key(scientific(calc["data"]))
        result["passed"]=all(s["status"]=="passed" for s in result["stages"].values())
        check(file_hash(archive)==PIN,"Source archive changed")
    with output.open("xb") as out:
        out.write((json.dumps(result,indent=2,sort_keys=True,ensure_ascii=True)+"\n").encode("ascii"))
    print("Report",file_hash(output),"Calculation",result.get("scientific_sha256","not completed"),flush=True)
    return 0 if result["passed"] else 2

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apple",action="store_true",help="Require native Apple silicon before running")
    parser.add_argument("--python",default=sys.executable)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    target=shutil.which(args.python)
    check(target is not None,"Target Python not found")
    if args.apple:
        check(platform.system()=="Darwin" and platform.machine()=="arm64","Native Apple silicon required")
        check(subprocess.check_output([target,"-ISB","-c",
              "import platform; print(platform.system(),platform.machine())"],text=True).strip()=="Darwin arm64",
              "Target CPython is not native Apple silicon")
    raise SystemExit(qualify(ARCHIVE,target,args.out))
