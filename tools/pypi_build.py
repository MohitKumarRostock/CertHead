"""Build the PyPI distribution from the immutable CertHead 2.1.0 Git tree.

Run with Python 3.12 and the build packages pinned in publish-pypi.yml.
Only packaging metadata and the rendered PyPI description change. This
command does not contact PyPI or publish a package.
"""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib


TREE = "9f6211f59289475e284200684808b76dd9b96833"
PROJECT = "certhead-ai"
VERSION = "2.1.0"
ROOT = "https://github.com/MohitKumarRostock/CertHead"
TAG = f"{ROOT}/tree/v{VERSION}"
DOCS = "https://mohitkumarrostock.github.io/CertHead/"


def checkout(source, target):
    """Read the tracked files from Git, without copying local build products."""
    def git(*args):
        return subprocess.check_output(["git", "-C", str(source), *args])

    if git("rev-parse", "HEAD^{tree}").decode().strip() != TREE:
        raise ValueError("Source must be the published v2.1.0 tree")
    for row in git("ls-tree", "-r", "-z", TREE).split(b"\0"):
        if not row:
            continue
        header, path = row.split(b"\t", 1)
        mode, kind, obj = header.split()
        if mode != b"100644" or kind != b"blob":
            raise ValueError("Expected regular files in this release")
        dest = target / path.decode("utf8")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(git("cat-file", "blob", obj.decode("ascii")))


def metadata(target):
    pyproject = target / "pyproject.toml"
    raw = pyproject.read_text(encoding="utf8")
    if raw.count('name = "certhead"') != 1:
        raise ValueError("Unexpected project metadata")
    changed = raw.replace('name = "certhead"', f'name = "{PROJECT}"')
    expected = tomllib.loads(raw)
    expected["project"]["name"] = PROJECT
    if tomllib.loads(changed) != expected or expected["project"]["version"] != VERSION:
        raise ValueError("Unexpected source version or packaging change")
    pyproject.write_text(changed, encoding="utf8")

    readme = target / "README.md"
    text = readme.read_text(encoding="utf8")
    start = text.index("## Start with the evidence")
    stop = text.index("Open `wind.html` locally.", start)
    intro = f"""## Install from PyPI

Use Python 3.10 or later in a fresh virtual environment. The distribution
is **{PROJECT}**. Its Python module is `certhead`. The PyPI project named
`certhead` is unrelated. Keep the two packages in separate environments.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install {PROJECT}=={VERSION}
python -m certhead verify
python -m certhead report --out wind.html
```

On Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1`. The
[original GitHub release]({TAG}) has the same Python package files and
historical evidence. Its wheel uses the original distribution name. Install
one distribution per environment.

"""
    text = text[:start] + intro + text[stop:]
    text = text.replace("version 2.1.0. [CITATION.cff]",
                        "version 2.1.0. Zenodo. [DOI 10.5281/zenodo.25585259]"
                        "(https://doi.org/10.5281/zenodo.25585259) · [CITATION.cff]")
    if text.count("https://doi.org/10.5281/zenodo.25585259") != 1:
        raise ValueError("Missing or duplicate version DOI")
    text = text.replace("## Train on synthetic data", "## Train on synthetic data\n\n"
                        f"Download the [source examples]({TAG}/examples) and run these commands from the extracted source root.")
    text = re.sub(r"\]\(docs/([a-z-]+)\.md\)", rf"]({DOCS}\1.html)", text)
    text = re.sub(r"\]\(([A-Z][A-Za-z0-9_./-]*)\)", rf"]({ROOT}/blob/v{VERSION}/\1)", text)
    readme.write_text(text, encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    if any(out.iterdir()):
        parser.error("Use an empty distribution directory")
    with TemporaryDirectory(prefix="certhead-distribution-") as directory:
        work = Path(directory)
        checkout(args.source.resolve(), work)
        metadata(work)
        subprocess.run(
            [sys.executable, "-m", "build", "--no-isolation", "--outdir", str(out)],
            cwd=work, check=True, env={**os.environ, "SOURCE_DATE_EPOCH": "1798048291"},
        )


if __name__ == "__main__":
    main()
