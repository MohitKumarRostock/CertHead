"""Build or check the supplementary CertHead 2.2.0 intervention assessment archive."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "evaluation" / "2.2.0"
WEB = ROOT / "docs" / "intervention"
BASENAME = "CertHead-2.2.0-Assessment"
FILES = ("CC-BY-4.0.txt LICENSE README.md check_commercial.py check_cost.py "
         "check_language.py check_math.py cost.html field-plan.md language.json "
         "purchasing.html report.md requirements.txt run_study.py solution.md worksheet.md").split()


def assemble():
    stream = BytesIO()
    # A fixed timestamp, byte order and uncompressed entries give reproducible bytes.
    with ZipFile(stream, "w", ZIP_STORED) as out:
        for name in FILES:
            body = (SOURCE / name).read_bytes()
            if name.endswith(".html") and (WEB / name).read_bytes() != body:
                raise ValueError("Different calculator in documentation: " + name)
            item = ZipInfo(BASENAME + "/" + name, (2026, 12, 30, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            out.writestr(item, body)
    return stream.getvalue()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the committed files without writing")
    args = parser.parse_args()
    data = assemble()
    archive = WEB / (BASENAME + ".zip")
    digest = (sha256(data).hexdigest() + "  " + archive.name + "\n").encode("ascii")
    for target, contents in ((archive, data), (archive.with_suffix(".zip.sha256"), digest)):
        if args.check:
            if target.read_bytes() != contents:
                raise SystemExit(f"Source and {target.name} disagree")
        else:
            target.write_bytes(contents)
    print(digest.decode("ascii").rstrip())


if __name__ == "__main__":
    main()
