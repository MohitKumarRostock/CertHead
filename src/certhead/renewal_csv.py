"""Run one registered shadow-monitoring schedule on fixed local CSV features."""
import argparse
import csv
import json
from pathlib import Path
from random import Random
import re

from .adapters import IdentityEncoder
from .auto_csv import _header
from .core import _digest, _read_json
from .industrial import _checked, _string, _write
from .ledger import PrivacyLedger
from .operations18 import check_reference, design_operations
from .regression_csv import _rows
from .renewal191 import Renewal, schedule, verify_renewal


_FIELDS = {'name','unit','lower','upper','encoder_id','dimension','ambient',
           'score_index','cuts','n_screen','n_train','periods','ttl_seconds','minimum_gain'}
_RESERVED = {'reference','screen','train','con','prn','aux','nul',
             *(f'{kind}{i}' for kind in ('com','lpt') for i in range(10))}


def _names(periods):
    """Permit portable single-component period names, including on case-folding filesystems."""
    seen = set(_RESERVED)
    for period in periods:
        name = _string(period['name'])
        if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,63}', name) or name.lower() in seen:
            raise ValueError('Unsafe or repeated period name')
        seen.add(name.lower())


def _encoder(design):
    label = _string(design['encoder_id'])
    if label.startswith(('metropt3-current-', 'wind-t1-same-time-')):
        raise ValueError('Reserved study identifier')
    return IdentityEncoder(label)


def _input(root, role, suffix):
    # All filenames derive from literals or authenticated, checked period names.
    path = root / (role + suffix)
    if path.is_symlink() or not path.is_file() or path.resolve().parent != root.resolve():
        raise ValueError('Expected a regular local file')
    return path


def _reader(root, role, width, ids=None):
    def read():
        _input(root, role, '.csv')
        return _rows(root, role, width, ids)
    return read


def _ids(root, role, n):
    with _input(root, role, '.ids').open(encoding='utf8') as f:
        keys = tuple(_string(line.rstrip('\r\n')) for line in f)
    if len(keys) != n or len(set(keys)) != n:
        raise ValueError('Bad roster')
    return keys


def _design(args):
    cfg = _read_json(args.config)
    if type(cfg) is not dict or set(cfg) != _FIELDS or args.out.exists():
        raise ValueError('Check design settings and choose a fresh directory')
    width = cfg.pop('dimension')
    if type(width) is not int or width < 1:
        raise ValueError('Invalid input width')
    enc = _encoder(cfg)
    cfg.pop('encoder_id')
    for field in ('name','unit','lower','upper','minimum_gain'):
        _string(cfg[field])
    periods = cfg.pop('periods')
    _names(periods)
    for v in periods:
        for x in v['policy'].values():
            _string(x)
    first = periods[0]
    ttl, threshold = cfg.pop('ttl_seconds'), cfg.pop('minimum_gain')
    design = design_operations(enc, _reader(args.data, 'reference', width),
                               n_test=first['n'], policy=first['policy'], **cfg)
    plan = schedule(design, periods, ttl_seconds=ttl, minimum_gain=threshold)
    args.out.mkdir(parents=True, mode=0o700, exist_ok=False)
    _write(args.out/'schedule.json', plan)
    return dict(plan_id=_digest(plan), periods=[v['name'] for v in periods], deployable=False)


def _summary(tr, plan_id, status=None):
    _checked(_digest(tr['plan']), plan_id, 'trusted plan')
    if status is not None:
        _checked([status['plan'],status['tip']],[plan_id,tr['tip']],'current authority')
    e = tr['events'][-1] if tr['events'] else None
    gate = tr['base']['gate']['action']
    upcoming = None if tr['complete'] else tr['plan']['periods'][len(tr['events'])]['name']
    return dict(plan_id=plan_id, tip=tr['tip'], next_period=upcoming, complete=tr['complete'],
                screen=gate, name=e['name'] if e else None, action=e['action'] if e else gate,
                passed=e['passed'] if e else 0, focus=e['focus'] if e else None,
                certificates=(e['reports'][e['focus']]['certificates'] if e and e['focus'] is not None else {}),
                recorded_state=e['state'] if e else None, state=status['state'] if status else None,
                expires=status['expires'] if status else None, deployable=False,
                high_water=status['high_water'] if status else None,
                expiry_reason=status['expiry_reason'] if status else None)


def _start(args):
    plan = _read_json(args.design/'schedule.json')
    _checked(_digest(plan), args.id, 'trusted plan')
    _names(plan['periods'])
    design = plan['design']
    enc = _encoder(design)
    width = design['dimension']
    ref = check_reference(enc, design, _reader(args.data,'reference',width))
    sk = _ids(args.data, 'screen', design['n_screen'])
    tk = _ids(args.data, 'train', design['n_train'])
    track = Renewal.start(enc, plan, _reader(args.data,'screen',width,sk),
                          _reader(args.data,'train',width,tk), reference_keys=ref,
                          screen_keys=sk, train_keys=tk, cohort=_string(args.cohort),
                          ledger=PrivacyLedger(args.ledger,create=False), expected_id=args.id,
                          out=args.out, disjoint=args.disjoint)
    return _summary(track.history(), args.id, track.status())


def _live(args):
    track = Renewal.resume(out=args.track, ledger=PrivacyLedger(args.ledger,create=False),
                           plan_id=args.id)
    tr = track.history()
    _checked(tr['tip'], args.tip, 'trusted tip')
    periods = tr['plan']['periods']
    _names(periods)
    design = tr['plan']['design']
    enc = _encoder(design)
    if args.command == 'status':
        return _summary(tr, args.id, track.status())
    if args.command == 'export':
        track.export(args.out, expected_id=args.tip)
        return _summary(tr, args.id)
    if args.command == 'observe':
        if tr['complete']:
            raise PermissionError('Schedule already closed')
        v = periods[len(tr['events'])]
        _checked(args.name, v['name'], 'scheduled period')
        keys = _ids(args.data, v['name'], v['n'])
        reader = _reader(args.data, v['name'], design['dimension'], keys)
        event = track.observe(enc, reader, name=v['name'], keys=keys)
        current = track.history()
        _checked(current['tip'], event['event_id'], 'committed period')
        return _summary(current, args.id, track.status())
    client = track.client(enc, expected_id=args.tip)
    if args.command == 'message':
        req = _read_json(args.request)
        if type(req) is not dict or set(req) != {'subject','input','encoder_id'}:
            raise ValueError('Unknown request fields')
        _checked(req['encoder_id'], design['encoder_id'], 'encoder')
        return client.message(req['input'], subject=_string(req['subject']))
    decision = client.decoder.decode(args.index)
    track._guard(args.tip)
    return dict(prediction=str(decision.score), unit=design['unit'], review=decision.flag,
                tip=args.tip, deployable=False)


def _demo(root):
    root.mkdir(parents=True, mode=0o700, exist_ok=False)
    periods = [dict(name=f'p{i}', n=12000, policy=dict(miss='3', false_alarm='1',
                    review='1/10', capacity='3/10' if i == 3 else '9/20')) for i in range(1,6)]
    cfg = dict(name='Synthetic process yield', unit='kg', lower='100', upper='180',
               score_index=1, cuts=[12.0], periods=periods, ttl_seconds=86400,
               minimum_gain='1/1000', ambient=1, encoder_id='synthetic-sensor-19',
               dimension=2, n_screen=8000, n_train=8000)
    _write(root/'config.json', cfg)
    _write(root/'request.json', dict(encoder_id=cfg['encoder_id'], subject='example-19', input=[9.5,13.5]))
    rng = Random(19)
    sizes = dict(reference=1200, screen=cfg['n_screen'], train=cfg['n_train'])
    sizes.update({v['name']:v['n'] for v in periods})
    for role, n in sizes.items():
        high = [0]*7*(n//10) + [1]*3*(n//10)
        rng.shuffle(high)
        keys = [f'toy19-{role}-{i}' for i in range(n)]
        with (root/(role+'.csv')).open('x', encoding='utf8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(_header(2,True))
            for k,b in zip(keys,high,strict=True):
                writer.writerow([k, f'{rng.uniform(5,25):.4f}', f'{10+4*b+rng.uniform(-1,1):.4f}',
                                 f'{116+48*b+rng.uniform(-2,2):.4f}'])
        if role != 'reference':
            with (root/(role+'.ids')).open('x',encoding='utf8',newline='') as f:
                f.writelines(k+'\n' for k in keys)
    return dict(synthetic=True, sizes=sizes, deployable=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('demo').add_argument('directory', type=Path)
    for cmd in ('design','start','observe','status','verify','export','message','decode'):
        a = sub.add_parser(cmd)
        a.add_argument(dict(design='config', start='design').get(cmd, 'track'), type=Path)
        if cmd != 'design':
            a.add_argument('--id', required=True, help='Independently retained schedule ID')
        if cmd not in ('design','start'):
            a.add_argument('--tip', required=True, help='Independently retained history ID')
        if cmd not in ('design','verify'):
            a.add_argument('--ledger', type=Path, required=True)
        if cmd in ('design','start','observe'):
            a.add_argument('--data', type=Path, required=True)
        if cmd in ('design','start','export'):
            a.add_argument('--out', type=Path, required=True)
        if cmd == 'start':
            a.add_argument('--cohort', required=True)
            a.add_argument('--disjoint', action='store_true', required=True)
        if cmd == 'observe':
            a.add_argument('--name', required=True, help='Exact next period')
        if cmd == 'message':
            a.add_argument('--request', type=Path, required=True)
        if cmd == 'decode':
            a.add_argument('--index', type=int, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == 'demo':
            result = _demo(args.directory)
        elif args.command == 'design':
            result = _design(args)
        elif args.command == 'start':
            result = _start(args)
        elif args.command == 'verify':
            result = _summary(verify_renewal(args.track, expected_id=args.tip), args.id)
        else:
            result = _live(args)
    except Exception:
        msg = 'Stopped. Check the local setup, schedule, authority and trusted IDs. See the operations guide.'
        if args.command in ('start','observe','message'):
            msg += ' A charge or identity claim may remain. Do not retry protected records.'
        parser.exit(2, msg+'\n')
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
