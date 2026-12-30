"""Rebuild the reviewed pair from the prepared project checkout. No upload or in-place edits."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import os,subprocess,sys,json,tarfile,gzip,io,shutil
HERE=Path(__file__).resolve().parent
INVENTORY=json.loads((HERE/'source.json').read_bytes())
def make(root,target):
    env=dict(os.environ,SOURCE_DATE_EPOCH="1798588800",PYTHONHASHSEED="0")
    subprocess.run([sys.executable,"-I","-c",
        "import sys; from setuptools.build_meta import build_wheel, build_sdist; d=sys.argv[1]; build_sdist(d); build_wheel(d)",
        str(target)],env=env,cwd=root,check=True,stdout=subprocess.DEVNULL)
    archive=next(target.glob("certhead_ai-*.tar.gz"))
    payload=io.BytesIO()
    with tarfile.open(archive) as original, gzip.GzipFile(filename="", mode="wb",fileobj=payload,mtime=1798588800) as gz, tarfile.open(fileobj=gz,mode="w|") as out:
        for entry in sorted(original.getmembers(),key=lambda item:item.name):
            if not (entry.isdir() or entry.isfile()):
                raise ValueError("Unexpected archive member")
            stream=original.extractfile(entry) if entry.isfile() else None
            entry.uid=entry.gid=0
            entry.uname=entry.gname=""
            entry.mtime=1798588800
            entry.mode=0o755 if entry.isdir() else 0o644
            entry.pax_headers={}
            out.addfile(entry,stream)
    archive.write_bytes(payload.getvalue())
    return next(target.glob("certhead_ai-*.whl"))


def project(repo,target):
    target.mkdir()
    for name,digest in INVENTORY.items():
        if '..' in Path(name).parts or Path(name).is_absolute():
            raise ValueError(name)
        raw=(repo/('PACKAGE.md' if name=='README.md' else name)).read_bytes()
        if name=='pyproject.toml':
            raw=raw.replace(b'readme = "PACKAGE.md"',b'readme = "README.md"')
        elif name=='THIRD_PARTY.md':
            # The full notice stays in the checkout. The omitted directory is absent from the distribution.
            raw=raw[:raw.index(b'## Research on language-model services')]+raw[raw.index(b'## Historical studies omitted from this release'):]
        elif name=='MANIFEST.in':
            raw=b'include LEGACY.md\n'
        if sha256(raw).hexdigest()!=digest:
            raise ValueError('Source differs '+name)
        out=target/name
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(raw)
if __name__=='__main__':
    repo=Path(sys.argv[1]).resolve()
    dest=Path(sys.argv[2]).resolve()
    expected={'certhead_ai-2.2.0-py3-none-any.whl':'b28d55fb3e0a864bc277df3992f6e2a32ae112d9941d16e3ffb922172f7414e9','certhead_ai-2.2.0.tar.gz':'b51c7b6de2acad0acd07c30e55ce88fa30002411fd0aff91b4ff21ca709c32dc'}
    with TemporaryDirectory() as temp:
        src=Path(temp)/'source'
        out=Path(temp)/'build'
        out.mkdir()
        project(repo,src)
        make(src,out)
        got={p.name:sha256(p.read_bytes()).hexdigest() for p in out.iterdir()}
        if got!=expected:
            raise ValueError('Different build '+repr(got))
        dest.mkdir()
        for name in got:
            shutil.copyfile(out/name,dest/name)
        print('Exact rebuild',len(INVENTORY),json.dumps(got,sort_keys=True))
