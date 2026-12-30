"""Phase 12.40. Exact qualification checks for installed CertHead. Apache-2.0.

The synthetic requests below use no files, network or service inputs.
Run with python -IB test_decision_edges.py in the candidate environment.
"""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
import json
import unittest

from certhead.joint.bridge import make
from certhead.joint.radius import radius
from certhead.joint.robust import calculate, key, parse, privacy, verify


def census(miss='1234567891/10000000000', overlap='1/51', delay='1/30',
           schedule='expected', ticks=(1, 2), counts=((40, 2), (50, 3))):
    return dict(format='certhead.aggregate.request/1', data=dict(
        counts=[list(row) for row in counts], decoder=dict(ticks=list(ticks)),
        delay=delay, form='census', public=True, source='public_aggregate',
        schedule=schedule, parameters=dict(miss=miss, common_max=overlap)))


def terms(observer='instruction_only', budget='17/8', request='0', call='0'):
    return dict(observer=observer, max_factor=budget, per_request=request, per_call=call)


class EdgeQualification(unittest.TestCase):

    def checked(self, case, agreement):
        cert = calculate(case, agreement)
        receipt = verify(case, agreement, json.loads(json.dumps(cert)))
        self.assertTrue(receipt['verified'])
        for flag in ('operating_permission', 'external_replication', 'field_validation',
                     'commercial_clearance', 'release_authorized'):
            self.assertIs(receipt[flag], False)
        return cert

    def charge_boundary(self, field, expected_length):
        case = make(census(), 'joint')
        agreement = terms(request='1/1000', call='1/160')
        initial = self.checked(case, agreement)
        self.assertEqual(initial['status'], 'supported')
        margin = min(F(initial['minima'][k]['margin']) for k in ('primary', 'alternative'))
        multiplier = F(initial['allocation']['call_rate']) if field == 'per_call' else 1
        edge = F(agreement[field]) + margin / multiplier
        self.assertEqual(len(str(edge)), expected_length)
        for delta, supported in ((-F(1, 10**90), True), (F(), False), (F(1, 10**90), False)):
            current = self.checked(case, {**agreement, field: str(edge + delta)})
            self.assertIs(current['robust_supported'], supported)
            self.assertEqual(min(F(current['minima'][k]['margin'])
                                 for k in ('primary', 'alternative')), -delta * multiplier)

    def test_exact_per_request_edge(self):
        self.charge_boundary('per_request', 124)

    def test_exact_per_call_edge(self):
        self.charge_boundary('per_call', 121)

    def test_exact_pooled_privacy_threshold(self):
        req = census(schedule='blocks')
        m = F(req['data']['parameters']['miss'])
        # At the all-ones assignment the probability of a call to position
        # one with report one is 188221/2000000. Here 10 times c equals one.
        critical = F(188221, 2000000) * m**10
        self.assertEqual(len(str(critical)), 205)
        agreement = terms('instruction_and_supplier', '10')
        for ratio in (F(9999, 10000), F(1), F(10001, 10000)):
            req['data']['delay'] = str(critical * ratio)
            cert = self.checked(make(req, 'joint'), agreement)
            self.assertEqual(cert['disclosure']['critical_delay'], str(critical))
            self.assertEqual(cert['disclosure']['factor'] == 'infinity', ratio >= 1)

    def test_zero_denominator_rejected_as_input(self):
        case, agreement = make(census(), 'separate'), terms()
        initial = self.checked(case, agreement)
        for component in ('primal', 'dual'):
            record = deepcopy(initial)
            values = record['minima']['primary']['proof'][component]
            values[0 if component == 'primal' else next(iter(values))] = '1/0'
            record.pop('record_sha256')
            record['record_sha256'] = key(record)
            with self.assertRaises(ValueError):
                verify(case, agreement, record)

    def test_inclusive_loss_edge(self):
        # Both groups have the same error rate. At the least favorable x
        # the loss margin is (3/10) times ((1250-errors)/10000 - d).
        for errors in (1249, 1250):
            req = census('3/50', '0', '0', ticks=(1, 3), counts=((9400, errors),)*2)
            expected = F(1250-errors, 10000)
            result = radius(make(req, 'marginal'), terms())
            self.assertEqual(result['state'], 'bounded')
            self.assertEqual(result['limit'], str(expected))
            self.assertTrue(result['inclusive'])
            self.assertEqual({row['condition'] for row in result['binding']}, {'loss'})
            for extra in (F(), F(1, 10**18)):
                case = make(req, 'bounded', str(expected + extra))
                cert = self.checked(case, terms())
                self.assertEqual(F(cert['minima']['loss']['margin']), -F(3, 10)*extra)
                self.assertEqual(cert['status'], 'supported' if extra == 0 else 'unresolved')

    def test_worst_share_inside_interval(self):
        # With g=0 and x=y=em we have C=4H and both decline as the
        # second group's share rises. Gross gain is least at C=eta*c.
        for schedule in ('expected', 'blocks'):
            req = census('3/20', '0', '1/5', schedule, counts=((10, 1), (10, 3)))
            cert = self.checked(make(req, 'separate'), terms())
            gross = cert['minima']['gross']
            share = F(gross['share'])
            self.assertLess(F(1, 4), share)
            self.assertLess(share, F(3, 4))
            if schedule == 'expected':
                self.assertEqual(share, F(29, 48))
            c = F(cert['allocation']['call_rate'])
            self.assertEqual(F(gross['masses']['useful']), c/5)
            self.assertEqual(F(gross['margin']), -c/20)
            self.assertIsNone(cert['joint_slack'])

    def test_exhausted_useful_mass(self):
        # Independent calculation by enumerating the four companion reports.
        # Each group's fixed law has e=1/20, m=1/10 and no joint absence.
        m, e = F(1, 10), F(1, 20)
        q = (1 + 3*m)/5
        a = sum(q**sum(bits)*(1-q)**(4-sum(bits))
                * F((781, 499, 376, 304, 256)[sum(bits)], 2560)
                for bits in product((0, 1), repeat=4))
        harm = a*m*(1-e)/5
        for schedule in ('expected', 'blocks'):
            case = make(census('1/10', '0', '1', schedule, counts=((20, 1),)*2), 'joint')
            cert = self.checked(case, terms())
            # All useful calls may be lost. Harmful calls may still arrive.
            self.assertEqual(F(cert['minima']['gross']['margin']), -harm)
            self.assertEqual(cert['qualifying'], 'none')
            self.assertEqual(cert['status'], 'excluded')
            case['timing'] = dict(kind='pointwise', low='0', high='0')
            late = self.checked(case, terms('instruction_and_supplier'))
            self.assertEqual(F(late['minima']['gross']['margin']), 0)
            self.assertEqual(late['disclosure']['factor'],
                             '17/8' if schedule == 'expected' else '160000/75337')

    def test_degenerate_signal_observation(self):
        # The pure ratio ranges over all adjacent assignments, including
        # assignments outside the support of the operating distribution.
        for m in ('0', '1'):
            case = make(census(m, m, '0'), 'joint')
            supplier = terms('instruction_and_supplier', '4')
            pooled = privacy(parse(case, supplier))
            self.assertEqual(pooled['critical_delay'], '0')
            self.assertEqual(pooled['factor'], 'infinity')
            case['timing'] = dict(kind='pointwise', low='1', high='1')
            self.assertEqual(privacy(parse(case, supplier))['factor'], '4')

    def test_randomized_flag_endpoints(self):
        for schedule in ('expected', 'blocks'):
            case = make(census(schedule=schedule), 'joint')
            for model in (case['timing'], dict(kind='pointwise', low='3/4', high='1')):
                case['timing'] = model
                for f, channel in (('1/2','instruction_only'), ('1','instruction_and_supplier')):
                    audit = dict(terms('instruction_and_audit'), fidelity=f)
                    a = privacy(parse(case, audit))
                    b = privacy(parse(case, terms(channel)))
                    self.assertEqual(a['factor'], b['factor'])

    def test_immutable_observation_replay(self):
        case = make(census(), 'joint')
        agreement = terms('instruction_and_supplier')
        first = self.checked(case, agreement)
        original = deepcopy(first)
        first['disclosure']['witness']['left'][0] ^= 1
        with self.assertRaises(ValueError):
            verify(case, agreement, first)
        self.assertEqual(self.checked(case, agreement), original)


if __name__ == '__main__':
    unittest.main()
