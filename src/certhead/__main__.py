"""Inspect the frozen wind pilot and generate an offline report."""
import sys

def main():
    from . import __version__
    if sys.argv[1:2] == ['joint']:
        from .joint.__main__ import main as joint
        return joint(sys.argv[2:])
    if sys.argv[1:] in (['--help'], ['-h']):
        print("For joint privacy and risk assessment, see certhead joint --help.\n")
    from .review20 import main as run
    if sys.argv[1:] in (['--version'],['-V']):
        print('CertHead '+__version__)
        return
    try:
        run()
    except (ValueError, ArithmeticError, OSError, TypeError, KeyError) as err:
        raise SystemExit('Verification or export stopped. '+str(err)) from None

if __name__ == '__main__':
    raise SystemExit(main())
