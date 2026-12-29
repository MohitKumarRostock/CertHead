"""Repeat the Phase 12.18 packaging discrepancy on a private copy of this candidate."""
from pathlib import Path
from hashlib import sha256
import json
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]


def execute(root,args,code):
    p=subprocess.run([sys.executable,"-ISB",*args],cwd=root,capture_output=True,text=True)
    if p.returncode!=code:
        raise RuntimeError("Unexpected exit from "+args[0]+" "+p.stderr[-800:])
    if code and ("receipt.json" not in p.stderr or p.stdout.strip()):
        raise RuntimeError("Receipt error was not identified")
    return p


def main():
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)/"review"
        root.mkdir()
        for name in ("check.py","run.py","requirements.lock","dist","examples","language"):
            f=ROOT/name
            (shutil.copytree if f.is_dir() else shutil.copyfile)(f,root/name)
        def update():
            lines=[sha256(p.read_bytes()).hexdigest()+"  "+p.relative_to(root).as_posix()
                   for p in sorted(root.rglob("*")) if p.is_file() and p.name!="SHA256SUMS"]
            (root/"SHA256SUMS").write_text("\n".join(lines)+"\n",encoding="ascii")
        update()
        valid=json.loads(execute(root,["check.py","--quick"],0).stdout)
        receipt=root/"language/receipt.json"
        claim=json.loads(receipt.read_bytes())
        if claim["verified"] is not True or not valid["verified"]:
            raise ValueError("Missing original receipt")
        claim["verified"]=False
        receipt.write_text(json.dumps(claim,sort_keys=True,indent=2)+"\n",encoding="ascii")
        update()
        rejected=execute(root,["check.py","--quick"],2)
        audit=execute(root,["run.py","audit","language"],2)
        if not all("Inconsistent language record" in p.stderr for p in (rejected,audit)):
            raise ValueError("Rejected for unrelated reason")
        print(json.dumps(dict(original_passed=True,changed_receipt_verified=False,manifest_refreshed=True,
                              same_report_sha256=claim["report_sha256"],archive_exit=rejected.returncode,
                              audit_exit=audit.returncode,operating_permission=False,external_replication=False),
                         sort_keys=True,indent=2))


if __name__=="__main__":
    main()
