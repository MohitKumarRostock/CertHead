"""Reconstruct the structural comparison from user-supplied public sources."""
from pathlib import Path
import argparse
import hashlib
import os
import sys
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent

def verify(blob, name):
    if blob != (ROOT / 'evidence' / name).read_bytes():
        raise SystemExit(f'{name} differs from the recorded data')
    print('Matched', name, hashlib.sha256(blob).hexdigest())

def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--manuals', type=Path, required=True)
    args.add_argument('--model', type=Path, required=True)
    opt = args.parse_args()
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
    def run(script, *extra):
        p = [sys.executable,'-IB',str(ROOT / 'study' / script),str(opt.manuals.resolve()),*map(str,extra)]
        return subprocess.run(p, env=env, check=True, stdout=subprocess.PIPE).stdout
    with TemporaryDirectory(prefix='certhead-source-') as tmp:
        run('run.py',opt.model.resolve(),tmp)
        for name in ['cases.csv','segments.csv']:
            verify((Path(tmp)/name).read_bytes(),name)
        verify(run('revisions.py'),'revisions.csv')

if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    main()
