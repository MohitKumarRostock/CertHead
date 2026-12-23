"""Read-only chronology check for a completed delayed-label shadow trial.

Pass the verified renewal history and independently retained service schedule.
No raw inputs, local identifiers, labels, authority or live clock are needed.
Checking a transcript cannot prove real arrival times or correct random draws.
"""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from json import dumps


def _require(ok, field):
    if not ok:
        raise ValueError('Inconsistent delayed-label evidence for ' + field)


def _integer(value, field):
    _require(type(value) is int, field)
    return value


def _canonical(obj):
    return dumps(obj, ensure_ascii=True, sort_keys=True,
                 separators=(',', ':'), allow_nan=False)


def _fields(record, names, field):
    _require(type(record) is dict and set(record) == set(names), field)


def _list(value, field):
    _require(type(value) is list, field)
    return value


def _check(trace, spec, log):
    _fields(spec, ('windows', 'requests', 'label_delay', 'finish'), 'schedule')
    _fields(log, ('decisions', 'requests'), 'log')
    windows = _list(spec['windows'], 'windows')
    times = _list(spec['requests'], 'request times')
    finish = _integer(spec['finish'], 'finish')
    lag = _integer(spec['label_delay'], 'service label delay')
    ttl = _integer(trace['plan']['ttl_seconds'], 'authorization lifetime')
    _require(lag > 0 and ttl > 0, 'delay or lifetime')
    periods = _list(trace['plan']['periods'], 'plan periods')
    events = _list(trace['events'], 'renewal history')
    models = _list(trace['base']['models'], 'locked family')
    decisions = _list(log['decisions'], 'decisions')
    receipts = _list(log['requests'], 'request outcomes')
    _require(1 <= len(windows) <= 5 and
             len(windows) == len(periods) == len(events) == len(decisions),
             'completed horizon')
    _require(len(receipts) == len(times), 'request count')
    initial = sha256(_canonical(trace['base']).encode('ascii')).hexdigest()
    names, tips = set(), {initial}
    ready, passed = [], []
    previous_end = None
    for win, plan, event, decision in zip(windows, periods, events, decisions):
        _fields(win, ('name', 'start', 'end', 'delay'), 'window')
        name = win['name']
        _require(type(name) is str and name.strip() and name not in names and
                 name == plan['name'] == event['name'], 'period name or order')
        names.add(name)
        start = _integer(win['start'], 'start')
        end = _integer(win['end'], 'end')
        delay = _integer(win['delay'], 'window delay')
        _require(start < end and delay >= 0 and
                 (previous_end is None or start == previous_end), 'window sequence')
        previous_end = end
        when = end + delay
        _require((not ready or ready[-1] < when) and when <= finish, 'decision time')
        ready.append(when)

        pin, head, state = event['event_id'], event['focus'], event['state']
        _require(type(pin) is str and pin and pin not in tips, 'renewal identifier')
        tips.add(pin)
        total = _integer(event['passed'], 'certificate count')
        _require(0 <= total <= 9 and state == ('ACTIVE' if total == 9 else 'SUSPENDED'),
                 'certificate state')
        _require((head is None and total == 0) or
                 (type(head) is int and 0 <= head < len(models)), 'head')
        passed.append(total)
        expected = dict(name=name, opened=when, decided=when, tip=pin,
                        expires=when+ttl, state=state, head=head)
        _require(_canonical(decision) == _canonical(expected), 'decision receipt')

    counts = Counter()
    last_time = None
    joined = 0
    for at, receipt in zip(times, receipts):
        _integer(at, 'request time')
        _require((last_time is None or last_time < at) and at <= finish, 'request schedule')
        last_time = at
        # Inclusive availability of a new decision and exclusive expiry.
        # A later suspension supersedes even an unexpired earlier decision.
        j = bisect_right(ready, at) - 1
        if j < 0:
            state, head, pin = 'PENDING', None, initial
        else:
            event = events[j]
            state, head, pin = event['state'], event['focus'], event['event_id']
            if state == 'ACTIVE' and at >= ready[j] + ttl:
                state = 'EXPIRED'

        symbol, joined_at = None, None
        if state == 'ACTIVE':
            k = _integer(models[head]['k'], 'output count')
            symbol = _integer(receipt['symbol'], 'symbol')
            _require(k in (2, 3) and 0 <= symbol < k, 'output range')
            joined_at = at + lag
            _require(joined_at <= finish, 'service label watermark')
            joined += 1
        expected = dict(at=at, state=state, tip=pin, head=head,
                        symbol=symbol, joined=joined_at)
        _require(_canonical(receipt) == _canonical(expected), 'service receipt')
        counts[state] += 1

    served = counts['ACTIVE']
    return dict(requests=len(times), served=served, blocked=len(times)-served,
                joined=joined, expired=counts['EXPIRED'], passed=passed, counts=dict(counts))


def check(trace, spec, log):
    """Cross-check every service receipt against the last decision then available."""
    try:
        return _check(trace, spec, log)
    except (KeyError, TypeError, IndexError, OverflowError) as exc:
        raise ValueError('Malformed delayed-label chronology') from exc
