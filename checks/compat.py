"""Black-box compatibility experiment for two installed CertHead distributions.

Run this file with separate venv Python executable paths and a fresh directory.
The child interpreters may point through symlinks. No downloads or installation.
Apache-2.0. CertHead Phase 12.40. Prepared with AI assistance.
"""
import argparse
import hashlib
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys

BASE = '2.1.0'
EVIDENCE = '3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29'
SCOPES = ('fixed_sample', 'fixed_holdout', 'fixed_pool', 'population')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False,
                                     separators=(',', ':')).encode('ascii')).hexdigest()


def refusal(action):
    try:
        action()
    except ValueError as exc:
        return str(exc)
    raise ValueError('Expected a ValueError')


def api(package):
    from importlib import metadata
    dist = metadata.distribution('certhead-ai')
    require(Path(package.__file__).resolve() ==
            Path(dist.locate_file('certhead/__init__.py')).resolve(), 'Unexpected module')
    require(package.__version__ == dist.version, 'Metadata and import disagree')
    entry_points = {item.name: item.value for item in dist.entry_points
                    if item.group == 'console_scripts'}
    exports = {}
    for name in sorted(package.__all__):
        item = getattr(package, name)
        try:
            sig = inspect.signature(item)
            if name == 'verify_validation':
                # This one default is the installed package's parent directory.
                root = sig.parameters['root']
                expected = Path(package.__file__).resolve().parents[1]
                require(root.default == expected, 'Validation root is not the package parent')
                sig = sig.replace(parameters=[x.replace(default='<package parent>') if x is root else x
                                              for x in sig.parameters.values()])
            signature = str(sig)
        except (ValueError, TypeError):
            require(inspect.isclass(item) and issubclass(item, Exception),
                    'Uninspectable export ' + name)
            signature = None
        members = {}
        if inspect.isclass(item) and not issubclass(item, Exception):
            for key, method in inspect.getmembers(item, callable):
                if not key.startswith('_'):
                    members[key] = str(inspect.signature(method))
        exports[name] = dict(module=item.__module__, name=item.__qualname__,
                             signature=signature, methods=members)
    return dict(version=dist.version, interpreter=list(sys.version_info[:3]),
                entry_points=entry_points, exports=exports)


def generate(package, dest):
    # Fresh public synthetic records. Only the two readers of the *same* saved
    # record are compared. Randomized fits from separate runs can differ.
    from dataclasses import replace
    tree = package.PublicTree(1, ((0, 0.5),))
    spec = package.Contract(encoder_id='test-1', task='synthetic', mode='probability',
                            train_epsilon=1, assessment_epsilon=1, input_epsilon='log(4)',
                            risk_limit='1/5', grid=4, max_leaves=2, max_outputs=2,
                            layout='leaves')
    args = dict(tree=tree, encoder=lambda a: (a,), contract=spec)
    rows = [(str(i), i % 2, (i % 2) ^ int(i % 11 == 0)) for i in range(128)]
    package.fit_sample(**args, records=rows).save(dest/'fixed_sample')
    package.fit_fixed_holdout(**args, train=rows[:64], assessment=rows[64:]).save(
        dest/'fixed_holdout')
    args['contract'] = replace(spec, gain='1/100')
    package.fit_pool(**args, pool_size=128, assessment_size=64, read_record=rows.__getitem__,
                     public={'ticks': [2], 'segments': [[0, 2, 0]]}).save(dest/'fixed_pool')
    args['contract'] = replace(spec, mode='regression', target_grid=4, layout='nodes')
    targets = [(str(i), i % 2, (1+2*(i % 2))/4) for i in range(128)]
    package.fit_and_certify(**args, train=targets[:64], assessment=targets[64:]).save(
        dest/'population')
    return api(package)


def replay(package):
    results = {}
    for sender in ('baseline', 'candidate'):
        for scope in SCOPES:
            path = Path(sender)/scope
            bundle = package.verify(path)
            require(bundle.release['scope'] == scope, 'Wrong target law')
            require(bundle == package.reconstruct(bundle.release), 'Reconstruction differs')
            decoder = package.Server.load(path/'server.json')
            decoder_output = [str(decoder.decode(k)) for k in range(len(decoder.ticks))]
            errors = [
                refusal(lambda: decoder.decode(len(decoder.ticks))),
                refusal(lambda: package.reconstruct(dict(bundle.release, scope='unknown'))),
                refusal(lambda: bundle.client(lambda x: (x,), encoder_id='invalid')),
            ]
            results[sender+'/'+scope] = dict(
                sha256=digest([bundle.release, bundle.model, bundle.certificate, decoder_output]),
                refusals=errors)
    return results


def run(python, cwd, *args, success=True):
    p = subprocess.run([python, '-IB', *args], cwd=cwd, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, timeout=300, stdin=subprocess.DEVNULL)
    if success:
        if p.returncode != 0:
            raise RuntimeError(p.stderr.decode(errors='replace')[-1800:])
        return p.stdout
    require(p.returncode != 0 and not p.stdout and b'Traceback' not in p.stderr,
            'Unexpected CLI error behavior')
    return [p.returncode, p.stderr.decode().strip()]


def cli(python, root, version):
    def call(*args, success=True):
        return run(python, root, '-m', 'certhead', *args, success=success)
    for flag in ('--version', '-V'):
        require(call(flag).decode().strip() == 'CertHead ' + version, 'Unexpected CLI version')
    help_text = run(python, root, '-m', 'certhead.live20', '--help')
    require(b'--ledger' in help_text and b'--id' in help_text, 'Monitor interface')
    error = call('verify', '--file', 'wind.json', success=False)
    require('trusted ID' in error[1], 'No trusted ID rejection')
    return dict(monitor_help=hashlib.sha256(help_text).hexdigest(),
                missing_identifier=error)


def compare(a, b, dest, expected):
    dest.mkdir(parents=True, exist_ok=False)
    script = Path(__file__).resolve()
    sa = json.loads(run(a, dest, script, '_write', 'baseline'))
    sb = json.loads(run(b, dest, script, '_write', 'candidate'))
    require(sa['version'] == BASE and sb['version'] == expected, 'Wrong distributions')
    require(sa['interpreter'] == sb['interpreter'], 'Use the same Python version in both environments')
    require(len(sa['exports']) == 102, 'Unexpected baseline exports')
    for section in ('exports', 'entry_points'):
        for key, obj in sa[section].items():
            require(sb[section].get(key) == obj, section+' changed at '+key)
    x = json.loads(run(a, dest, script, '_read'))
    y = json.loads(run(b, dest, script, '_read'))
    require(x == y and len(x) == 8, 'Record replay differs')
    ua = cli(a, dest, BASE)
    ub = cli(b, dest, expected)
    require(ua == ub, 'Legacy CLI behavior differs')

    # The comparator pins the historical identifier independently of the replay.
    ref = json.loads(run(a, dest, '-m', 'certhead', 'export', '--out', 'wind.json'))
    got = json.loads(run(b, dest, '-m', 'certhead', 'verify', '--file', 'wind.json',
                         '--id', EVIDENCE))
    require(ref == got and got['evidence_id'] == EVIDENCE and got['verified'] is True and
            got['deployable'] is False and got['replay_privacy_spend'] == 0,
            'Historical evidence replay differs')
    exports = sa['exports']
    report = dict(baseline=BASE, candidate=expected, self_test=(expected == BASE),
                  python=sa['interpreter'], legacy_exports=len(exports),
                  inspectable_exports=sum(i['signature'] is not None for i in exports.values()),
                  public_method_signatures=sum(len(i['methods']) for i in exports.values()),
                  export_inventory_sha256=digest(exports), legacy_entry_points=sa['entry_points'],
                  new_exports=sorted(set(sb['exports'])-set(exports)),
                  cli=ua, historical_id=EVIDENCE, historical_summary_sha256=digest(ref),
                  historical_reports=ref['reports'], journal_entries=ref['journal_entries'],
                  cross_read=x, scope='Synthetic fit, interface and frozen evidence comparison only',
                  matched=True)
    with (dest/'result.json').open('x', encoding='utf-8') as output:
        json.dump(report, output, indent=2, sort_keys=True)
    print('Matched', len(exports), 'exports,', len(x), 'synthetic bundles and the historical record.')


if __name__ == '__main__':
    if sys.argv[1:2] in (['_write'], ['_read']):
        import certhead
        obj = generate(certhead, Path(sys.argv[2])) if sys.argv[1]=='_write' else replay(certhead)
        print(json.dumps(obj, sort_keys=True, allow_nan=False))
    else:
        parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
        parser.add_argument('baseline_python')
        parser.add_argument('candidate_python')
        parser.add_argument('fresh_directory', type=Path)
        parser.add_argument('--candidate-version', default='2.2.0',
                            help='Use 2.1.0 only for a baseline self-test')
        args = parser.parse_args()
        compare(os.path.abspath(args.baseline_python), os.path.abspath(args.candidate_python),
                args.fresh_directory.resolve(), args.candidate_version)
