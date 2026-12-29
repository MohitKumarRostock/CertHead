"""Build in two temporary source trees and compare the wheel built from the sdist."""
import argparse
import gzip
import hashlib
from importlib.metadata import version
from io import BytesIO
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
STEM = "certhead_unified-0.1.0rc2"
SDIST = STEM + ".tar.gz"
WHEEL = STEM + "-py3-none-any.whl"
EPOCH = 1798502400


def check(ok, why):
    if not ok:
        raise ValueError(why)


def inputs():
    return (["pyproject.toml","LICENSE","NOTICE","CC-BY-4.0.txt","ORIGIN.txt",
             "README.md","tests/test_unified.py","tests/test_evidence.py","tests/test_screen.py"]+
            ["src/certhead_unified/"+name+".py" for name in
             ("__init__","__main__","_joint","_language","_margins","_policy","_scoring","stable","pipeline","evidence","screen")]+
            ["src/certhead_unified/data/"+name+".json" for name in
             ("history","orders_scores","orders_swap_scores","prompts","plan","index","evidence/request","evidence/report","evidence/receipt","evidence/pipeline","evidence/pipeline-local","evidence/summary","evidence/verified-local")])


def clean_sdist(raw):
    """Normalize transport fields only. Keep backend-generated contents including metadata."""
    data = BytesIO()
    with tarfile.open(raw, "r:gz") as source, gzip.GzipFile(fileobj=data, mode="wb", mtime=EPOCH) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as target:
            for member in sorted(source, key=lambda x: x.name):
                check(member.isdir() or member.isfile(), "Unexpected member type")
                f = tarfile.TarInfo(member.name)
                f.mtime = EPOCH
                f.mode = 0o755 if member.isdir() else 0o644
                f.type = member.type
                f.size = member.size
                target.addfile(f, None if member.isdir() else source.extractfile(member))
    return data.getvalue()


def build(directory, cwd, kind, seed):
    directory.mkdir()
    command = [sys.executable, "-B", "-s", "-c", ""]
    # Pass the working directory as a separate argument, including on paths with quotes.
    command[-1] = "import sys; from setuptools import build_meta; build_meta.build_" + kind + "(sys.argv[1])"
    command.append(str(directory))
    logs = subprocess.run(command, cwd=cwd, capture_output=True,
                          env=dict(os.environ, PYTHONHASHSEED=str(seed),
                                   SOURCE_DATE_EPOCH=str(EPOCH), PIP_NO_INDEX="1"))
    if logs.returncode:
        raise ValueError(logs.stderr.decode("utf8", "replace"))
    file = directory / (WHEEL if kind == "wheel" else SDIST)
    return file.read_bytes() if kind == "wheel" else clean_sdist(file)


def unpack(archive, base):
    with tarfile.open(fileobj=BytesIO(archive), mode="r:gz") as tree:
        check(all(p.name.split("/")[0] == STEM and (p.isfile() or p.isdir()) for p in tree),
              "Unexpected source entry")
        tree.extractall(base, filter="data")
    return base / STEM


def run(source, out):
    """Only the exact files in inputs() enter the source build."""
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        if source is None:
            source = unpack((ROOT/"dist"/SDIST).read_bytes(), base/"original")
        copies = []
        for i, seed in enumerate((17, 1717)):
            work = base/f"work{i}"
            for name in inputs():
                f = source/name
                check(f.is_file() and not f.is_symlink(), "Missing or linked source")
                dest = work/"source"/name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(f, dest)
            raw = build(work/"archive", work/"source", "sdist", seed)
            new = unpack(raw, work/"transport")
            wheel = build(work/"wheel", new, "wheel", seed)
            copies.append({SDIST:raw, WHEEL:wheel})
        direct = build(base/"direct", base/"work0"/"source", "wheel", 22)
        check(copies[0] == copies[1] and direct == copies[0][WHEEL], "Build disagreement")
        for name, data in copies[0].items():
            if out is None:
                check((ROOT/"dist"/name).read_bytes() == data, "Archive differs " + name)
            else:
                with (out/name).open("xb") as f:
                    f.write(data)
        return dict(python=platform.python_version(), python_implementation=platform.python_implementation(),
                    host=[platform.system(), platform.machine()], epoch=EPOCH,
                    tools={name:version(name) for name in ("setuptools","wheel","packaging")},
                    sdist_builds=2, wheels_from_sdist=2, direct_wheels=1,
                    sha256={name:hashlib.sha256(data).hexdigest() for name,data in copies[0].items()})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path)
    p.add_argument("--out",type=Path)
    args = p.parse_args()
    print(json.dumps(run(args.source,args.out),sort_keys=True,indent=2))
