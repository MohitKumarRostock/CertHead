"""Local CLI. No input is uploaded. Existing files are never overwritten."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys
from . import demo, assess, verify, __version__
from ._margins import read_document


def main(argv=None):
    parser = ArgumentParser(prog="certhead joint aggregate", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="action", required=True)
    for name, help_text in (("demo", "Generate an artificial public census"),
                            ("assess", "Evaluate a public aggregate request"),
                            ("verify", "Replay every field with the same charges")):
        sub = commands.add_parser(name, help=help_text)
        if name != "demo":
            sub.add_argument("input", help="Aggregate request JSON")
            if name == "verify":
                sub.add_argument("report", help="Exact aggregate report JSON")
            for flag in ("--per-request", "--per-call"):
                sub.add_argument(flag, default="0", help="Extra failure units, e.g. 1/400 (default 0)")
        sub.add_argument("--out", type=Path, help="New JSON file (default stdout)")
    args = parser.parse_args(argv)
    try:
        if args.action == "demo":
            record = demo()
        else:
            req = read_document(args.input)
            kw = dict(per_request=args.per_request, per_call=args.per_call)
            record = (assess(req, **kw) if args.action == "assess"
                      else verify(req, read_document(args.report), **kw))
        text = json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n"
        if args.out:
            with args.out.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(text)
            if args.action == "assess":
                print("Base", record["decision"]["status"], "| After charges",
                      record["cost"]["qualifying"], "| No operating authority", file=sys.stderr)
            print("Wrote", args.out, file=sys.stderr)
        else:
            sys.stdout.write(text)
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
