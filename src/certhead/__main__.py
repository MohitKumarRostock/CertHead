"""Inspect the frozen wind pilot and generate an offline report."""
import sys

def main():
    from . import __version__
    from .review20 import main as run
    if sys.argv[1:] in (['--version'],['-V']):
        print('CertHead '+__version__)
        return
    try:
        run()
    except (ValueError, ArithmeticError, OSError, TypeError, KeyError) as err:
        raise SystemExit('Verification or export stopped. '+str(err)) from None

if __name__ == '__main__':
    main()
