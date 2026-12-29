"""Run the unified command from a trusted kit without changing the installation."""
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent

@contextmanager
def activate():
    if sys.version_info < (3,12):
        raise SystemExit("Use Python 3.12 or newer. Qualification covered 3.12 and 3.13.")
    with tempfile.TemporaryDirectory() as work:
        entries = (ROOT/"requirements.lock").read_text(encoding="ascii").splitlines()
        if len(entries)!=3:
            raise ValueError("Expected three wheel records")
        for line in entries:
            project, pin = line.split(" --hash=sha256:")
            name, ver = project.split("==")
            path = ROOT/"dist"/(name.replace("-","_")+"-"+ver+"-py3-none-any.whl")
            if sha256(path.read_bytes()).hexdigest()!=pin:
                raise ValueError("Distribution mismatch for "+name)
            with zipfile.ZipFile(path) as dist:
                dist.extractall(work)
        sys.path.insert(0,work)
        try:
            yield work
        finally:
            sys.path.remove(work)


if __name__=="__main__":
    with activate():
        from certhead_unified.__main__ import main
        raise SystemExit(main())
