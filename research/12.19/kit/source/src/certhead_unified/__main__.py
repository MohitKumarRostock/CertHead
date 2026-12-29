"""Assess a typed request, replay a result or inspect the supplied demonstrations."""
import argparse
import json
import sys

from . import audit, check, screen, EXAMPLES, __version__, assess, example, load, save, verify


def summary(report):
    return dict(kind=report["kind"],mode=report["mode"],
                status=report["decision"]["status"],explanation=report["decision"]["explanation"],
                report_sha256=report["report_sha256"], operating_permission=False)


def main():
    if sys.argv[1:2] == ["pipeline"]:
        from .pipeline import main as pipeline
        return pipeline(sys.argv[2:])
    parser = argparse.ArgumentParser(prog="certhead-unified",description=__doc__,allow_abbrev=False)
    parser.add_argument("--version",action="version",version="%(prog)s "+__version__)
    sub = parser.add_subparsers(dest="command",required=True)
    sub.add_parser("pipeline",help="Link the language models, stable head and private intervention")
    for cmd,desc in (("list","List the 16 individual examples"),("suite","Compute summaries only. Use check to verify the release."),
                     ("check","Verify all examples, the linked study and bundled evidence offline"),
                     ("audit","Check seven archived language records against stored-score replay"),
                     ("screen","Check necessary conditions on a bare paired-count table"),
                     ("example","Write an explicit request"),("demo","Assess a built-in example"),
                     ("assess","Run a JSON request"),("verify","Recompute and compare a complete report")):
        item = sub.add_parser(cmd,help=desc,allow_abbrev=False)
        if cmd in ("example","demo"):
            item.add_argument("name",choices=EXAMPLES)
            item.add_argument("--inference",action="store_true",help="Request a fresh run of both local language models")
        if cmd=="audit":
            item.add_argument("directory",help="Directory with request, reports, receipts and summaries")
        if cmd in ("assess","verify","screen"):
            item.add_argument("input")
        if cmd=="verify":
            item.add_argument("report",help="Full assessment JSON, without --summary")
            item.add_argument("--receipt",help="Require this saved receipt to match in full")
        if cmd in ("assess","demo","verify"):
            item.add_argument("--cache",help="Model directory for explicit local inference only")
        if cmd in ("assess","demo"):
            item.add_argument("--summary",action="store_true",help="Short display only. Omit for a verifiable report")
        item.add_argument("--out",help="New output file. Omit to write JSON to standard output.")
    args = parser.parse_args()
    try:
        if args.command=="list":
            result = {key:example(key)["kind"] for key in EXAMPLES}
        elif args.command=="check":
            result = check()
        elif args.command=="audit":
            result = audit(args.directory)
        elif args.command=="screen":
            result = screen(load(args.input))
        elif args.command=="suite":
            result = {key:summary(assess(example(key))) for key in EXAMPLES}
        else:
            if args.command in ("example","demo"):
                request = example(args.name)
                if args.inference:
                    if request["kind"]!="language":
                        raise ValueError("Only language studies support local inference")
                    request["data"]["source"]="local_inference"
            else:
                request = load(args.input)
            if args.command=="example":
                result = request
            elif args.command=="verify":
                supplied = load(args.receipt) if args.receipt is not None else None
                if args.receipt is not None and type(supplied) is not dict:
                    raise ValueError("Expected a complete receipt object")
                result = verify(request,load(args.report),cache=args.cache,receipt=supplied)
            else:
                result = assess(request,cache=args.cache)
                if args.summary:
                    result = summary(result)
        if args.out is not None:
            save(args.out,result)
            if getattr(args,"summary",False):
                print("Saved a summary only. Omit --summary to save a verifiable report.",file=sys.stderr)
        else:
            print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))
        return 0
    except (ValueError, ArithmeticError, LookupError, ImportError, OSError, TypeError, RuntimeError) as exc:
        print("Assessment stopped. "+str(exc),file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
