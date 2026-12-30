"""Offline joint assessment of a fixed decision under explicit observation and timing assumptions."""
import argparse
import json
from pathlib import Path
import sys
from .. import __version__
from . import (EXAMPLES, dependence_limit, example, from_census, issue, load,
               verify, verify_prior)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["aggregate"]:
        from .aggregate.__main__ import main as run
        return run(argv[1:])
    if argv[:1] == ["research"]:
        from .research import main as run
        return run(argv[1:])
    parser = argparse.ArgumentParser(prog="certhead joint", description=__doc__,
                                     allow_abbrev=False)
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="action", required=True)
    def command(name, help_text):
        sub = commands.add_parser(name, help=help_text, allow_abbrev=False)
        sub.add_argument("--out", type=Path, help="A new file. Omit for JSON on stdout.")
        return sub
    ex = command("example", "Export a synthetic case or terms")
    ex.add_argument("name", choices=EXAMPLES)
    convert = command("convert", "Convert a declared public census, including fitted scores")
    convert.add_argument("request")
    convert.add_argument("mode", choices=("joint","separate","bounded","marginal"))
    convert.add_argument("--cap", help="Absolute covariance cap for bounded mode")
    for op, label in (("issue","Issue a certificate and check all its proofs"),
                      ("verify","Check a record against a case and separate terms"),
                      ("radius","Find the admissible covariance boundary"),
                      ("verify-prior","Compare a Phase 12.38 record with the original calculation")):
        sub = command(op, label)
        sub.add_argument("case", help="Case JSON or original request for verify-prior")
        sub.add_argument("terms")
        if op.startswith("verify"):
            sub.add_argument("record")
        if op != "radius":
            sub.add_argument("--require-supported", action="store_true",
                             help="Exit 3 after a valid but unresolved or excluded result")
    commands.add_parser("aggregate", help="Original four evidence forms and charge analysis")
    commands.add_parser("research", help="Use the optional isolated research companion")
    a = parser.parse_args(argv)
    try:
        if a.action == "example":
            result = example(a.name)
        elif a.action == "convert":
            result = from_census(load(a.request), a.mode, cap=a.cap)
        else:
            case, terms = load(a.case), load(a.terms)
            if a.action == "issue":
                result = issue(case, terms)
            elif a.action == "radius":
                result = dependence_limit(case, terms)
            else:
                fn = verify_prior if a.action == "verify-prior" else verify
                result = fn(case, terms, load(a.record))
        body = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False)+"\n").encode("ascii")
        if len(body) > 1048576:
            raise ValueError("Result exceeds the replay limit")
        if a.out is None:
            sys.stdout.write(body.decode("ascii"))
        else:
            with a.out.open("xb") as f:
                f.write(body)
            if "status" in result:
                print("Decision",result["status"],"| No operating permission",file=sys.stderr)
            else:
                print("Wrote",a.out,file=sys.stderr)
        if getattr(a,"require_supported",False) and result["status"] != "supported":
            return 3
        return 0
    except (OSError, ValueError, ArithmeticError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
