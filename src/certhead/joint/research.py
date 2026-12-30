"""Run the separate, pinned research environment and import public census examples.

CertHead Phase 12.40. Apache-2.0. No benchmark data or third-party code here.
The explicit executable, host, environment and working files must be trusted.
"""
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys

__all__ = ["run", "aggregate", "census", "main"]

# The isolated child checks the original runtime inventory before delegating.
# The inventory itself is omitted from the original comparison, so pin it here.
_CHILD = r"""
import hashlib
from importlib import metadata
from pathlib import Path
import sys

def require(value, msg):
    if not value:
        raise ValueError(msg)

try:
    require(sys.prefix != sys.base_prefix, "Expected a dedicated research environment")
    require(metadata.version("certhead-ai") == "2.1.0" and
            metadata.version("certhead-unified") == "0.2.0rc1",
            "The two original research package versions are required")
    import certhead_unified as u
    pin = Path(u.__file__).resolve().parent / "data" / "runtime.json"
    require(hashlib.sha256(pin.read_bytes()).hexdigest() ==
            "9a6320040e8363b1e6e25deebafcd71336a3284ce1117788c4542623178b101b",
            "Different research inventory")
    result = u.preflight()
    require(result["inventory_matches"] is True, "Research inventory mismatch")
    from certhead_unified.__main__ import main
except (ValueError, OSError, ImportError, LookupError, RuntimeError) as exc:
    raise SystemExit("Research comparison stopped. " + str(exc))

sys.argv[0] = "certhead-unified"
raise SystemExit(main())
"""


def _command(python, args):
    # Resolving the interpreter symlink on POSIX would escape its venv.
    exe = Path(python).absolute()
    if not exe.is_file() or not (exe.parent.parent / "pyvenv.cfg").is_file():
        raise ValueError("Specify the Python executable of the trusted research virtual environment")
    return [os.fspath(exe), "-IB", "-X", "utf8", "-c", _CHILD, *map(os.fspath, args)]


def run(python, *args):
    """Return the original JSON from a read-only certhead-unified command.

    The Python argument names the interpreter in the separate research
    environment. Commands that write files belong to the CLI.
    """
    args = [os.fspath(v) for v in args]
    if not args or any(v == "--out" or v.startswith("--out=") or v in ("-h", "--help", "--version")
                       for v in args) or args[0] in ("workbench", "pipeline"):
        raise ValueError("Use the command line for file creation, pipeline, help or version")
    result = subprocess.run(_command(python, args), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        message = result.stderr.decode("utf-8", "replace").strip()
        raise ValueError(message or "Research comparison failed")
    return json.loads(result.stdout)


def aggregate(python, name):
    """Export a registered aggregate in the original unified request format."""
    return run(python, "example", name, "--aggregate")


def census(python, name):
    """Change the public census envelope and preserve all fitted-score inputs."""
    request = aggregate(python, name)
    if (request.get("format") != "certhead.unified.request/1" or
            request.get("kind") != "service" or request["data"].get("form") != "census" or
            request["data"].get("source") != "public_aggregate" or
            request["data"].get("public") is not True):
        raise ValueError("A stored public census is required. Samples, pairs and signals have different semantics.")
    return {"format": "certhead.aggregate.request/1", "data": request["data"]}


def main(argv=None):
    """Delegate to the original research CLI or export a public census."""
    parser = argparse.ArgumentParser(
        prog="certhead joint research", allow_abbrev=False,
        description="Use the separate Phase 12.37 research environment. No authority to operate.",
        epilog="Examples after --python PATH include list, demo access --summary, check, "
               "census access --out census.json and census blocks --out blocks.json.")
    parser.add_argument("--python", required=True, metavar="PATH",
                        help="Python executable in a trusted Phase 12.37 virtual environment")
    parser.add_argument("command", nargs=argparse.REMAINDER,
                        help="Original certhead-unified command and arguments, or census NAME [--out PATH]")
    a = parser.parse_args(argv)
    try:
        if a.command[:1] == ["census"]:
            sub = argparse.ArgumentParser(prog=parser.prog + " census", allow_abbrev=False)
            sub.add_argument("name")
            sub.add_argument("--out", type=Path, help="New file. Omit to write JSON to standard output.")
            b = sub.parse_args(a.command[1:])
            value = json.dumps(census(a.python, b.name), indent=2, sort_keys=True, allow_nan=False)
            if b.out is None:
                print(value)
            else:
                with b.out.open("xb") as f:
                    f.write((value + "\n").encode("ascii"))
            return 0
        return subprocess.run(_command(a.python, a.command or ["--help"])).returncode
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
