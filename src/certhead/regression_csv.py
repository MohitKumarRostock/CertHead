"""Design and assess bounded regression locally from ordered, frozen CSV features."""
import argparse
import csv
import json
from math import isfinite
from pathlib import Path
from random import Random

from .adapters import IdentityEncoder
from .auto_csv import _header
from .core import _digest, _read_json
from .industrial import _checked, _string, _write
from .ledger import PrivacyLedger
from . import regression16


_FIELDS = {'name', 'unit', 'scale', 'critical', 'threshold',
           'encoder_id', 'dimension', 'n_train', 'n_test'}


def _rows(data, role, dimension, keys=None):
    """Pass original decimal target text to the engine, with no float conversion."""
    with (data/(role+'.csv')).open(encoding='utf8', newline='') as fh:
        reader = csv.reader(fh, strict=True)
        header = _header(dimension, True)
        if next(reader, None) != header:
            raise ValueError('Wrong CSV header')
        count = 0
        for row in reader:
            if len(row) != len(header):
                raise ValueError('Wrong CSV width')
            key = _string(row[0])
            if keys is not None and (count >= len(keys) or keys[count] != key):
                raise ValueError('CSV order differs from roster')
            v = tuple(float(s) for s in row[1:-1])
            if not all(map(isfinite, v)):
                raise ValueError('Nonfinite frozen feature')
            count += 1
            yield key, v, _string(row[-1])
        if keys is not None and count != len(keys):
            raise ValueError('Missing protected row')


def _design(args):
    if args.out.exists():
        raise FileExistsError('Choose a new design folder')
    cfg = _read_json(args.config)
    if type(cfg) is not dict or set(cfg) != _FIELDS:
        raise ValueError('Unexpected public settings')
    width = cfg.pop('dimension')
    if type(width) is not int or width < 1:
        raise ValueError('Invalid width')
    for k in ('name','unit','scale','critical','threshold'):
        _string(cfg[k])
    encoder = IdentityEncoder(_string(cfg.pop('encoder_id')))
    plan = regression16.design_regression(
        encoder, lambda: _rows(args.data, 'reference', width), **cfg)
    _checked(plan['dimension'], width, 'public feature width')
    pin = _digest(plan)
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    _write(args.out/'plan.json', plan)
    return dict(plan_id=pin, winner=plan['selection']['winner'],
                n_reference=plan['n_reference'], n_train=plan['n_train'],
                n_test=plan['n_test'], certified=False)


def _rosters(data, encoder, plan):
    ref = regression16.check_reference(encoder, plan, lambda: _rows(
        data, 'reference', plan['dimension']))
    ref = tuple(ref)
    _checked(_digest(list(ref)), plan['reference_id'], 'public identities')
    seen = set(ref)
    if len(seen) != len(ref) or len(ref) != plan['n_reference']:
        raise ValueError('Inconsistent reference roster')
    keys = dict(reference=ref)
    for role in ('train', 'test'):
        with (data/(role+'.ids')).open(encoding='utf8') as fh:
            batch = tuple(_string(line.rstrip('\r\n')) for line in fh)
        if (len(batch) != plan['n_'+role] or len(batch) != len(set(batch))
                or not seen.isdisjoint(batch)):
            raise ValueError('Incorrect size or overlapping roles')
        keys[role] = batch
        seen.update(batch)
    return keys


def _run(args):
    if args.out.exists() or not args.disjoint:
        raise ValueError('Require new output and fixed disjoint identities')
    plan = _read_json(args.design/'plan.json')
    _checked(_digest(plan), args.id, 'external plan ID')
    encoder = IdentityEncoder(plan['encoder_id'])
    keys = _rosters(args.data, encoder, plan)
    ledger = PrivacyLedger(args.ledger, create=False)
    ledger.balance('training', _string(args.cohort))

    def factory(role):
        return lambda: _rows(args.data, role, plan['dimension'], keys[role])

    result = regression16.run_regression(
        encoder, plan, factory('train'), factory('test'),
        reference_keys=keys['reference'], train_keys=keys['train'], test_keys=keys['test'],
        ledger=ledger, cohort=args.cohort, out=args.out, disjoint=args.disjoint,
        expected_id=args.id)
    return result.report


def _demo(root):
    """Generate reproducible paired sensor summaries with decimal kWh targets."""
    root.mkdir(mode=0o700, exist_ok=False)
    cfg = dict(name='Synthetic energy review', unit='kWh', scale='160',
               critical='50', threshold='50', encoder_id='synthetic-sensor-16',
               dimension=3, n_train=4096, n_test=8400)
    _write(root/'config.json', cfg)
    rng = Random(16)
    for role, n in [('reference', 900), ('train', cfg['n_train']), ('test', cfg['n_test'])]:
        with (root/(role+'.csv')).open('x', encoding='utf8', newline='') as fh:
            writer = csv.writer(fh)
            writer.writerow(_header(cfg['dimension'], True))
            for i in range(n):
                slot = i%48
                previous = rng.uniform(75,105) if 12 <= slot < 28 else rng.uniform(7,24)
                target = previous+rng.uniform(-5,5)
                writer.writerow([f'toy16-{role}-{i}', f'{previous:.3f}', slot, (i//48)%7,
                                 f'{target:.3f}'])
        if role != 'reference':
            with (root/(role+'.ids')).open('x', encoding='utf8', newline='') as fh:
                fh.writelines(f'toy16-{role}-{i}\n' for i in range(n))
    return dict(synthetic=True, n_reference=900, **cfg)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    a = sub.add_parser('demo', help='Generate artificial sensor readings')
    a.add_argument('directory', type=Path)
    a = sub.add_parser('design', help='Choose a model on the public reference only')
    a.add_argument('config', type=Path)
    a.add_argument('--data', required=True, type=Path)
    a.add_argument('--out', required=True, type=Path)
    a = sub.add_parser('run', help='One private fit and one assessment')
    a.add_argument('design', type=Path)
    a.add_argument('--id', required=True, help='Independently saved plan ID')
    for name in ('data', 'ledger', 'out'):
        a.add_argument('--'+name, type=Path, required=True)
    a.add_argument('--cohort', required=True)
    a.add_argument('--disjoint', action='store_true', required=True)
    a = sub.add_parser('verify', help='Replay a saved release with no input files or ledger')
    a.add_argument('path', type=Path)
    a.add_argument('--id', required=True, help='Independently saved release ID')
    args = parser.parse_args(argv)
    try:
        if args.command == 'demo':
            result = _demo(args.directory)
        elif args.command == 'design':
            result = _design(args)
        elif args.command == 'run':
            result = _run(args)
        else:
            result = regression16.verify_regression(args.path, expected_id=args.id).report
    except Exception as exc:
        msg = 'Stopped ('+type(exc).__name__+'). Check the private setup and REGRESSION_CSV.md.'
        if args.command == 'run':
            msg += ' A privacy charge may remain. Do not retry protected records.'
        parser.exit(2, msg+'\n')
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
