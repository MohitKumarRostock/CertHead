"""Publish only the reviewed public demonstration and evaluation materials."""
import argparse
from hashlib import sha256
from pathlib import Path
from subprocess import run
import sys
from zipfile import ZipFile,ZipInfo

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "validation"
SPACE = HERE / "space"


def assemble(out):
    demo = out / "demo"
    downloads = out / "downloads"
    demo.mkdir(parents=True, exist_ok=True)
    downloads.mkdir(parents=True, exist_ok=True)
    run([sys.executable, "-I", str(KIT / "build_kit.py"), "--out", str(downloads)],check=True)
    (downloads / "INDEPENDENT_REVIEW.md").write_bytes((KIT / "INDEPENDENT_REVIEW.md").read_bytes())
    page = (SPACE / "index.html").read_bytes()
    card = (SPACE / "README.md").read_bytes()
    for phrase in [b"sdk: static",b"app_file: index.html",b"arxiv:2612.36569",b"https://arxiv.org/abs/2612.36569"]:
        if phrase not in card:
            raise ValueError("Missing Space metadata or research attribution")
    if b"evaluation.html" not in page or b"/reach" not in page:
        raise ValueError("Missing participation links")
    (demo / "index.html").write_bytes(page)
    bundle = downloads / "CertHead-2.1.0-Space.zip"
    with ZipFile(bundle,"w") as z:
        for name,data in [("README.md",card),("index.html",page)]:
            info=ZipInfo(name)
            info.create_system=3
            info.external_attr=0o100644 << 16
            z.writestr(info,data)
    print(sha256(page).hexdigest(), "demo/index.html")


if __name__ == "__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--out",required=True,type=Path)
    assemble(arg.parse_args().out)
