"""Offline qualification of two supplied wheels. Uses only new, disposable environments."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import argparse, json, os, platform, sys, subprocess

ROOT = Path(__file__).resolve().parent
PINS = {"2.1.0":"f6603785354450a4e7bf313f1a5f2f3f836e662ce86c1ccfa8549db9f7b86d90",
        "2.2.0":"34b877b0195fbff6ab6b25bb210a21af5b30a1d0162ea59bc5a801474e7446e3"}
BASE, RC = PINS
WIN = os.name == 'nt'

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def wheel(version):
    p = ROOT / "dist" / ("certhead_ai-"+version+"-py3-none-any.whl")
    require(sha256(p.read_bytes()).hexdigest() == PINS[version], "Different wheel")
    return p

def payload(ver):
    with ZipFile(wheel(ver)) as archive:
        return {n:sha256(archive.read(n)).hexdigest() for n in archive.namelist()
                if n.startswith("certhead/") and not n.endswith("/")}

def run(out, *cmd):
    env = dict(os.environ, PIP_CONFIG_FILE=os.devnull, PIP_DISABLE_PIP_VERSION_CHECK="1",
               PIP_NO_INDEX="1", PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run(cmd,cwd=out,env=env,capture_output=True)
    if r.returncode:
        raise RuntimeError((r.stdout+r.stderr)[-3000:].decode("utf8","replace"))
    return r

def launch(home, name):
    return home / ("Scripts" if WIN else "bin") / (name + (".exe" if WIN else ""))

def install(out,home,version):
    py = launch(home,"python")
    run(out,sys.executable,"-IB","-m","pip","--python",py,"install","--no-index","--no-deps",
        "--no-compile","--disable-pip-version-check",wheel(version))
    return py

def check(out,home,ver):
    py=launch(home,"python")
    s=run(out,py,"-IB","-c","import certhead;print(certhead.__file__)").stdout
    root=Path(os.fsdecode(s.strip())).parent
    require(root.is_relative_to(home),"Imported a foreign installation")
    found={p.relative_to(root.parent).as_posix():sha256(p.read_bytes()).hexdigest()
           for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    require(found == payload(ver),"Installed package payload differs")
    require(run(out,launch(home,"certhead"),"--version").stdout.strip()==("CertHead "+ver).encode(),"CLI version")
    require(launch(home,"certhead-monitor").is_file(),"Missing monitor")
    link=launch(home,"certhead-joint")
    require(link.is_file()==(ver==RC),"Stale or absent joint command")
    if ver==RC:
        require(json.loads(run(out,link,"example","terms").stdout)["max_factor"]=="17/8","New launcher")
    return len(found)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--target",default=sys.executable,help="Target Python, default host Python")
    args=parser.parse_args()
    out=args.directory.resolve()
    out.mkdir()
    a,b=payload(BASE),payload(RC)
    changed=sorted(k for k in a if b.get(k)!=a[k])
    require(changed==["certhead/__init__.py","certhead/__main__.py","certhead/review20.py"]
            and set(a)<=set(b),"Legacy payload changed")
    reference,trial=out/"base",out/"trial"
    for q in [reference,trial]:
        run(out,args.target,"-IB","-m","venv","--without-pip",q)
        install(out,q,BASE)
        check(out,q,BASE)
    p=install(out,trial,RC)
    check(out,trial,RC)
    version=run(out,p,"-IB","-c","import platform;print(platform.python_version())").stdout.decode().strip()
    print("Installed and checked both wheels on",version,flush=True)
    suite=run(out,p,"-IB","-m","unittest","discover","-s",ROOT/"tests")
    require(b"Ran 48 tests" in suite.stderr and suite.stderr.strip().endswith(b"OK"),"Incomplete suite")
    print("48 tests passed",flush=True)
    run(out,sys.executable,"-IB",ROOT/"compat.py",launch(reference,"python"),p,out/"comparison")
    compat=json.loads((out/"comparison"/"result.json").read_bytes())
    require(compat["matched"] and len(compat["cross_read"])==8,"Compatibility comparison")
    transfer=json.loads(run(out,p,"-IB",ROOT/"check_transfer.py").stdout)
    require(transfer["counts"]=={"all-all":5,"none-none":54,"none-some":1},"Decision comparison")
    digest=sha256(json.dumps(transfer,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    print("Legacy replay and 60 synthetic decision comparisons passed",flush=True)
    install(out,trial,BASE)
    check(out,trial,BASE)
    require(json.loads(run(out,p,"-IB","-m","certhead","verify").stdout)["evidence_id"]
            ==compat["historical_id"],"Rollback evidence")
    check(out,reference,BASE)
    result=dict(qualification="12.42",python=version,system=platform.system(),machine=platform.machine(),
                wheels=PINS,legacy_files=len(a),candidate_files=len(b),changed=changed,
                tests=48,compatibility=compat,transfer=transfer["counts"],transfer_digest=digest,
                rollback_checked=True,reference_checked=True,stable_promotion=False)
    with (out/"qualification.json").open("x",encoding="utf8") as f:
        json.dump(result,f,indent=2,sort_keys=True)
    print("Rollback and original installation verified",flush=True)

if __name__=="__main__":
    main()
