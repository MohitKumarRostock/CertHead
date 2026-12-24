"""Build the public CertHead 2.1.0 evaluation ZIP and its SHA-256 sidecar."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZIP_STORED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NAME = "CertHead-2.1.0-Evaluation-Kit"
SITE = "https://mohitkumarrostock.github.io/CertHead/"
REPO = "https://github.com/MohitKumarRostock/CertHead/"
# Permit only published material. Never archive a checkout, user output or report register.
GUIDES = ("START_HERE.md", "SHORT_REPORT.md", "INDEPENDENT_REVIEW.md",
          "REPORT_TEMPLATE.md", "APPLICATION_PLAN.md", "SHADOW_TRIAL.md")
NOTICES = ("LICENSE", "LICENSES/CC-BY-4.0.txt", "NOTICE", "THIRD_PARTY.md")


def digest(data):
    return sha256(data).hexdigest()


def guide(name):
    """Resolve checkout-only links without bundling the V3 reference solution."""
    text = (HERE / name).read_text(encoding="utf-8")
    text = re.sub(r"\(\.\./docs/([\w-]+)\.md(?=[#)])", r"(" + SITE + r"\1.html", text)
    text = text.replace("(../SECURITY.md)", "(" + REPO + "security/policy)")
    text = text.replace("(check_math.py)", "(" + REPO + "blob/main/validation/check_math.py)")
    text = text.replace("this worksheet's commit", "the kit ID from `KIT_ID.txt`")
    return text.encode("utf-8")


def members():
    files = {name: guide(name) for name in GUIDES}
    files.update({name: (ROOT / name).read_bytes() for name in NOTICES})
    script = (HERE / "benchmark.py").read_bytes()
    wheel = (HERE / "wheel.txt").read_text(encoding="ascii").strip()
    release = (ROOT / "RELEASE.md").read_text(encoding="utf-8")
    evidence = re.search(rb'^EVIDENCE = "([0-9a-f]{64})"$', script.replace(b"\r\n", b"\n"), re.M)
    if (not re.fullmatch(r"certhead-ai==2\.1\.0 --hash=sha256:[0-9a-f]{64}", wheel)
            or f'WHEEL = "{wheel}"'.encode() not in script or wheel[-64:] not in release
            or not evidence or evidence[1].decode() not in release):
        raise ValueError("Check the release record, wheel pin and evidence identifier")
    files["benchmark.py"] = script
    for name in ("reproduce.py", "inspect_wind.py"):
        files[name] = (HERE / name).read_bytes()
    files["wheel.txt"] = (wheel + "\n").encode("ascii")
    files["EVIDENCE_ID.txt"] = evidence[1] + b"\n"
    # Keep the manifest independent of the archive name, timestamps and Git metadata.
    manifest = "".join(f"{digest(files[name])}  {name}\n" for name in sorted(files)).encode("ascii")
    files["SHA256SUMS"] = manifest
    files["KIT_ID.txt"] = (digest(manifest) + "\n").encode("ascii")
    return files


def build(out):
    files = members()
    out.mkdir(parents=True, exist_ok=True)
    archive = out / (NAME + ".zip")
    # Stored text is small and produces the same bytes across compression libraries.
    with ZipFile(archive, "w", compression=ZIP_STORED) as z:
        for name, data in sorted(files.items()):
            item = ZipInfo(f"{NAME}/{name}", date_time=(1980, 1, 1, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            z.writestr(item, data)
    checksum = f"{digest(archive.read_bytes())}  {archive.name}\n"
    archive.with_suffix(".zip.sha256").write_bytes(checksum.encode("ascii"))
    return archive


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="Destination directory")
    result = build(parser.parse_args().out)
    print(result.with_suffix(".zip.sha256").read_text(encoding="ascii").strip())
