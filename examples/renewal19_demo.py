"""A five-period synthetic shadow trial, including paired replacement.

After installation, run python examples/renewal19_demo.py.
This standalone example only creates artificial measurements and a temporary
authority. Real monitoring requires one persistent authority across the study.
"""
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory

from certhead.adapters import IdentityEncoder
from certhead.core import _digest
from certhead.ledger import PrivacyLedger
from certhead.operations18 import design_operations
from certhead.privacy import fixed
from certhead.renewal191 import Renewal, schedule, verify_renewal


def _keys(role, n):
    return tuple(f'synthetic-19/{role}/{i}' for i in range(n))


def _rows(keys):
    # Each block has 10 low, 10 medium and 20 high readings. A weak
    # ambient signal is available to both heads. The process signal is
    # available to challengers and identifies the operating regime.
    for i, key in enumerate(keys):
        j = i % 40
        a, b = (6, 12) if j < 20 else (24, 28)
        regime = int(j >= a) + int(j >= b)
        yield key, (int(j >= 20), regime), (20, 30, 75)[regime]


def _periods():
    # The first shift changes the cost of a miss. Keeping the new weights
    # for two periods allows a paired advantage to be confirmed. A later
    # capacity cut tests suspension, then the original capacity returns.
    return [
        dict(name=label, n=6000, policy=dict(
            miss=miss, false_alarm='1', review='1/10', capacity=limit))
        for label, miss, limit in (
            ('initial', '3', '3/5'),
            ('new-cost', '3/20', '3/5'),
            ('confirmation', '3/20', '3/5'),
            ('limited-staff', '3/20', '3/10'),
            ('restored', '3/20', '3/5'),
        )
    ]


def demonstrate(root, log=print):
    """Use an empty directory. The randomized outcomes can vary across trials."""
    ledger = PrivacyLedger(root/'synthetic.sqlite')
    encoder = IdentityEncoder('synthetic-power-19')
    reference, screen, train = (_keys(role, n) for role, n in
                               [('reference', 480), ('screen', 4000), ('train', 2000)])
    periods = _periods()
    design = design_operations(
        encoder, lambda: _rows(reference), name='Synthetic power', unit='kW',
        lower=0, upper=100, ambient=1, score_index=1, cuts=[0.5, 1.5],
        policy=periods[0]['policy'], n_screen=len(screen), n_train=len(train),
        n_test=periods[0]['n'])
    plan = schedule(design, periods, ttl_seconds=86400, minimum_gain='1/1000')
    out = root/'trial'
    track = Renewal.start(
        encoder, plan, lambda: _rows(screen), lambda: _rows(train),
        reference_keys=reference, screen_keys=screen, train_keys=train,
        ledger=ledger, cohort='synthetic', out=out, expected_id=_digest(plan), disjoint=True)
    if track.status()['state'] == 'STOPPED':
        log('Screen closed the trial. No assessment has been opened.')
        return verify_renewal(out, expected_id=track.status()['tip'])
    client = None
    for i, period in enumerate(periods):
        keys = _keys(period['name'], period['n'])
        event = track.observe(encoder, lambda: _rows(keys), name=period['name'], keys=keys)
        log(f"{period['name']}  {event['action']}  head {event['focus']}  "
            f"pending {event['pending']}")
        for comparison in event['comparisons']:
            if comparison['index'] == (event['focus'] if event['action'] == 'REPLACE' else event['pending']):
                lo = fixed(F(comparison['gain']['lower'])*1000, up=False, digits=2)
                log(f"  Paired saving of at least {lo} units per 1,000 artificial readings.")
        if i == 0 and event['state'] == 'ACTIVE':
            client = track.client(encoder, expected_id=event['event_id'])
            symbol = client.message((1, 2), subject='synthetic-query-1')
            result = client.decoder.decode(symbol)
            log(f"  One local message gave {result.score} kW, review {result.flag}.")
        if i == 2 and client is not None:
            try:
                client.message((0, 1), subject='synthetic-query-2')
            except PermissionError:
                log('  The original authorization has expired.')
            else:
                raise RuntimeError('A stale client was allowed to draw a message')
        if event['state'] != 'ACTIVE':
            try:
                track.client(encoder, expected_id=event['event_id'])
            except PermissionError:
                log('  Shadow predictions are blocked.')
            else:
                raise RuntimeError('An inactive head issued a client')
    # The trusted caller retains this identifier outside the trial directory.
    replay = verify_renewal(out, expected_id=event['event_id'])
    log(f"Verified {len(replay['events'])} periods using the released tables.")
    return replay


if __name__ == '__main__':
    with TemporaryDirectory() as temp:
        demonstrate(Path(temp))
