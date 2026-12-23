"""Synthetic public histories for the delayed-label chronology checker."""
from copy import deepcopy
from unittest import TestCase

from certhead.audit20 import check
from certhead.core import _digest


def fixture():
    base = dict(models=[dict(k=2), dict(k=3)])
    anchor = _digest(base)
    choices = [
        ('one', 2, 112, 'ACTIVE', 0, 9),
        ('two', 5, 125, 'ACTIVE', 1, 9),
        ('three', 3, 133, 'SUSPENDED', 1, 8),
        ('four', 2, 142, 'ACTIVE', 0, 9),
        ('five', 0, 150, 'SUSPENDED', 0, 7),
    ]
    spec = dict(windows=[], requests=[], label_delay=7, finish=170)
    log = dict(decisions=[], requests=[])
    plan = dict(periods=[], ttl_seconds=10)
    trace = dict(base=base, plan=plan, events=[])
    for i, (name, delay, when, state, head, passed) in enumerate(choices):
        plan['periods'].append(dict(name=name))
        spec['windows'].append(dict(name=name, start=100+10*i, end=110+10*i, delay=delay))
        trace['events'].append(dict(name=name, event_id=name, focus=head,
                                    state=state, passed=passed))
        log['decisions'].append(dict(name=name, opened=when, decided=when, expires=when+10,
                                     state=state, head=head, tip=name))
    for at, state, head, tip, symbol, joined in [
        (99, 'PENDING', None, anchor, None, None),
        (111, 'PENDING', None, anchor, None, None),
        (112, 'ACTIVE', 0, 'one', 1, 119),
        (121, 'ACTIVE', 0, 'one', 0, 128),
        (122, 'EXPIRED', 0, 'one', None, None),
        (125, 'ACTIVE', 1, 'two', 2, 132),
        (132, 'ACTIVE', 1, 'two', 0, 139),
        (133, 'SUSPENDED', 1, 'three', None, None),
        (141, 'SUSPENDED', 1, 'three', None, None),
        (142, 'ACTIVE', 0, 'four', 1, 149),
        (149, 'ACTIVE', 0, 'four', 0, 156),
        (150, 'SUSPENDED', 0, 'five', None, None),
        (170, 'SUSPENDED', 0, 'five', None, None),
    ]:
        spec['requests'].append(at)
        log['requests'].append(dict(at=at, state=state, head=head,
                                    tip=tip, symbol=symbol, joined=joined))
    return trace, spec, log


class ChronologyAudit(TestCase):
    def test_exact_boundaries_and_post_expiration_labels(self):
        args = fixture()
        prior = deepcopy(args)
        result = check(*args)
        self.assertEqual(args, prior)
        self.assertEqual(result, dict(
            requests=13, served=6, blocked=7, joined=6, expired=1, passed=[9, 9, 8, 9, 7],
            counts=dict(PENDING=2, ACTIVE=6, EXPIRED=1, SUSPENDED=4)))

    def test_single_period_final_watermark_and_empty_counts(self):
        trace, spec, log = fixture()
        for seq in (trace['plan']['periods'], trace['events'], spec['windows'], log['decisions']):
            del seq[1:]
        spec['requests'] = [121]
        log['requests'] = log['requests'][3:4]
        spec['finish'] = 128
        self.assertEqual(check(trace, spec, log), dict(
            requests=1, served=1, joined=1, blocked=0, expired=0,
            passed=[9], counts=dict(ACTIVE=1)))
        spec['finish'] = 127
        with self.assertRaises(ValueError):
            check(trace, spec, log)
        spec['requests'].clear()
        log['requests'].clear()
        self.assertEqual(check(trace, spec, log)['counts'], {})

    def test_tamper_time_state_output_and_join(self):
        for path, replacement in [
            ((0, 'events', 1, 'focus'), True), ((0, 'events', 0, 'passed'), 8),
            ((0, 'events', 1, 'event_id'), 'one'),
            ((0, 'plan', 'ttl_seconds'), 0), ((0, 'plan', 'periods', 1, 'name'), 'one'),
            ((1, 'windows', 1, 'start'), 109), ((1, 'windows', 1, 'start'), 111),
            ((1, 'windows', 0, 'end'), 100), ((1, 'windows', 0, 'delay'), -1),
            ((1, 'windows', 0, 'delay'), 2.0), ((1, 'windows', 1, 'delay'), 13),
            ((1, 'finish'), 149), ((1, 'finish'), 169), ((1, 'label_delay'), 0),
            ((1, 'requests', 1), 99), ((1, 'requests', 1), 98),
            ((2, 'decisions', 0, 'opened'), 111), ((2, 'decisions', 0, 'decided'), 113),
            ((2, 'decisions', 1, 'expires'), 136), ((2, 'decisions', 1, 'head'), True),
            ((2, 'decisions', 2, 'state'), 'ACTIVE'), ((2, 'decisions', 2, 'tip'), 'two'),
            ((2, 'requests', 0, 'tip'), 'one'), ((2, 'requests', 0, 'head'), 0),
            ((2, 'requests', 1, 'symbol'), 0), ((2, 'requests', 2, 'symbol'), 2),
            ((2, 'requests', 2, 'symbol'), True), ((2, 'requests', 2, 'joined'), 118),
            ((2, 'requests', 3, 'symbol'), None), ((2, 'requests', 4, 'joined'), 129),
            ((2, 'requests', 5, 'symbol'), -1), ((2, 'requests', 5, 'symbol'), 3),
            ((2, 'requests', 6, 'head'), 0), ((2, 'requests', 7, 'tip'), 'two'),
            ((2, 'requests', 8, 'head'), None), ((2, 'requests', 10, 'joined'), None),
            ((2, 'requests', 11, 'state'), 'ACTIVE'), ((2, 'requests', 12, 'at'), 171),
        ]:
            with self.subTest(path=path, value=replacement):
                args = fixture()
                target = args
                for part in path[:-1]:
                    target = target[part]
                target[path[-1]] = replacement
                with self.assertRaises(ValueError):
                    check(*args)

    def test_incomplete_log_and_unexpected_receipt_fields(self):
        for section in ('decisions', 'requests'):
            trace, spec, log = fixture()
            log[section][0]['unregistered'] = 'unexpected'
            with self.assertRaises(ValueError):
                check(trace, spec, log)
            del log[section][0]
            with self.assertRaises(ValueError):
                check(trace, spec, log)

    def test_suspended_history_without_a_selected_model(self):
        trace, spec, log = fixture()
        trace['events'][0].update(state='SUSPENDED', focus=None, passed=0)
        log['decisions'][0].update(state='SUSPENDED', head=None)
        for item in log['requests'][2:5]:
            item.update(state='SUSPENDED', head=None, symbol=None, joined=None)
        result = check(trace, spec, log)
        self.assertEqual(result['served'], 4)
        self.assertEqual(result['counts']['SUSPENDED'], 7)
        self.assertNotIn('EXPIRED', result['counts'])
