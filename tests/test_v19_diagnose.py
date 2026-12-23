"""Synthetic reports for exact monitoring comparisons and diagnostics."""
from copy import deepcopy
import unittest

from certhead.diagnose19 import compare, diagnose


def _pair(a, b):
    return dict(lower=a, upper=b)


def _report(**statuses):
    intervals = dict(
        risk=('2/25', '9/100'), excess=('1/500', '1/200'),
        central=('0', '1'), local=('0', '2'),
        recall=('3/4', '4/5'), false_alarm=('1/10', '3/20'),
        improvement=('1/5', '3/10'), cost_saving=('1/2', '3/5'),
        capacity=('1/3', '7/20'))
    c = {k: dict(_pair(*v), status=statuses.get(k, 'CERTIFIED'))
         for k, v in intervals.items()}
    c['risk']['limit'] = '1/10'
    return dict(certificates=c, operating=dict(
        cost=_pair('3/10', '7/20'), saving=c['cost_saving'], workload=c['capacity']))


class Diagnostics19(unittest.TestCase):
    def test_both_directions_and_touching(self):
        base = _report()
        now = _report()
        now['certificates']['risk'].update(_pair('19/200', '1/10'))
        now['certificates']['recall'].update(_pair('81/100', '9/10'))
        now['certificates']['false_alarm'].update(_pair('1/20', '1/10'))
        now['operating']['workload'].update(_pair('1/5', '1/4'))
        now['operating']['cost'].update(_pair('1/4', '7/25'))
        now['operating']['saving'].update(_pair('3/10', '2/5'))
        before = deepcopy((base, now))
        out = compare(base, now)
        self.assertEqual(out['risk'], dict(lower='1/200', upper='1/50', status='DETERIORATED'))
        self.assertEqual(out['recall'], dict(lower='1/100', upper='3/20', status='IMPROVED'))
        self.assertEqual(out['false_alarm']['status'], 'UNRESOLVED')
        self.assertEqual(out['excess']['status'], 'UNRESOLVED')
        self.assertEqual(out['workload']['status'], 'IMPROVED')
        self.assertEqual(out['cost']['status'], 'IMPROVED')
        self.assertEqual(out['saving']['status'], 'DETERIORATED')
        self.assertEqual((base, now), before)

    def test_loss_of_comparability(self):
        base, now = _report(), _report()
        now['certificates']['recall'].update(_pair(None, None))
        out = compare(base, now, same_costs=False)
        for name in ('cost', 'saving', 'recall'):
            self.assertEqual(out[name], dict(lower=None, upper=None, status='UNAVAILABLE'))
        self.assertEqual(out['workload']['status'], 'UNRESOLVED')
        with self.assertRaises(ValueError):
            compare(base, now, same_costs='False')

    def test_best_family_exclusion_and_equality(self):
        r = _report(risk='REJECTED')
        c = r['certificates']
        c['risk'].update(_pair('11/100', '3/25'))
        d = diagnose(r)
        self.assertEqual(d['family_risk'], _pair('21/200', '59/500'))
        self.assertEqual(d['summary'], 'FAMILY_RISK_UNATTAINABLE')
        self.assertTrue(d['family_risk_unattainable'])
        c['risk'].update(_pair('21/200', '3/25'))
        self.assertEqual(diagnose(r)['summary'], 'PREDICTION_REQUIREMENTS')
        self.assertFalse(diagnose(r)['family_risk_unattainable'])

    def test_unavailable_and_clipped_family(self):
        r = _report(risk='INCONCLUSIVE')
        r['certificates']['risk'].update(_pair(None, None))
        d = diagnose(r)
        self.assertEqual(d['family_risk'], _pair(None, None))
        self.assertFalse(d['family_risk_unattainable'])
        self.assertEqual(d['summary'], 'INSUFFICIENT_EVIDENCE')
        r['certificates']['risk'].update(_pair('0', '1/20'))
        self.assertEqual(diagnose(r)['family_risk']['lower'], '0')

    def test_issue_categories_and_alternatives(self):
        self.assertEqual(diagnose(_report())['summary'], 'ALL_CERTIFIED')
        r = _report(capacity='REJECTED')
        d = diagnose(r, alternatives=[9, 0])
        self.assertEqual(d['summary'], 'CAPACITY_ONLY')
        self.assertEqual(d['alternatives'], [0, 9])
        self.assertEqual(d['rejected'], ['capacity'])
        r['certificates']['cost_saving']['status'] = 'INCONCLUSIVE'
        self.assertEqual(diagnose(r)['summary'], 'OPERATING_REQUIREMENTS')
        r['certificates']['recall']['status'] = 'REJECTED'
        self.assertEqual(diagnose(r)['summary'], 'MIXED_REQUIREMENTS')
        self.assertEqual(diagnose(r)['unresolved'], ['cost_saving'])
        r['certificates']['local']['status'] = 'INCONCLUSIVE'
        self.assertEqual(diagnose(r)['summary'], 'PRIVACY_CHECK')

    def test_malformed_input(self):
        r = _report()
        for ids in ([True], [-1], [5, 5]):
            with self.assertRaises(ValueError):
                diagnose(r, alternatives=ids)
        r['certificates']['risk'].update(_pair('1/10', '1/20'))
        with self.assertRaises(ValueError):
            compare(r, _report())
        del r['certificates']['central']
        with self.assertRaises(ValueError):
            diagnose(r)
