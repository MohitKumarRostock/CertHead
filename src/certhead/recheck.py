"""Assess an already verified receiver on one new, independently registered cohort."""
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path

from .core import _digest, _read_json, _label
from .industrial import _checked, _string, _verify_encoder, _write
from .ledger import PrivacyLedger
from .privacy import noise
from .receiver import ReceiverResult, _report
from .receiver_math import (COUNT_BETA,GAP_BETA,_queries,calibration,receiver_preflight)
from .tree import PublicTree


def _plan(parent, pin, name, n, studies, confidence):
    if type(parent) is not ReceiverResult:
        raise ValueError('Expected a fitted receiver result')
    parent.verify(_string(pin))
    c = parent.contract
    pre = receiver_preflight(n,c['requirements'])
    if (not pre['allowed'] or parent.model['ticks'] not in
            [item['ticks'] for item in pre['surviving_pairs']]):
        raise ValueError('Locked decoder incompatible with these requirements and size')
    return dict(format='certhead-recheck-1.2',name=_string(name),n_test=n,
                parent_release_id=pin,parent_lock_id=parent.lock['lock_id'],
                model_id=_digest(parent.model),encoder_id=c['encoder_id'],
                requirements=c['requirements'],tree=c['tree'],preflight=pre,
                calibration=calibration(studies,confidence),
                scope='One further fixed cohort, no fitting or change to earlier results')


def verify_recheck(parent, folder, *, parent_id, expected_id=None):
    """Replay a new cohort against its original head. No new private reads."""
    parent = deepcopy(parent)
    folder = Path(folder)
    plan = _read_json(folder/'plan.json')
    cal = plan['calibration']
    expected = _plan(parent,parent_id,plan['name'],plan['n_test'],cal['studies'],cal['confidence'])
    _checked(plan,expected,'fresh assessment plan')
    report = _report(plan,parent.model,dict(lock_id=_digest(plan)),_read_json(folder/'assessment.json'))
    _checked(_read_json(folder/'report.json'),report,'fresh assessment report')
    if expected_id is not None:
        _checked(report['release_id'],expected_id,'fresh assessment pin')
    return report


def recheck(parent, encoder, assessment, *, parent_id, name, n, ledger, cohort, out,
            disjoint=False, studies=1, confidence='0.95'):
    """Caller attests disjointness across earlier cohorts. No training operation."""
    parent = deepcopy(parent)
    plan = _plan(parent,parent_id,name,n,studies,confidence)
    if not callable(assessment) or disjoint is not True or not isinstance(ledger,PrivacyLedger):
        raise ValueError('Supply a lazy factory, disjoint role attestation and private ledger')
    _verify_encoder(encoder,plan['encoder_id'])
    tree = PublicTree.from_dict(plan['tree'])
    folder = Path(out)
    folder.mkdir(parents=True,exist_ok=False)
    _write(folder/'plan.json',plan)
    _checked(_read_json(folder/'plan.json'),plan,'fresh assessment plan')
    ledger.reserve_training(_string(cohort),train_epsilon=0,assessment_epsilon=1,limit=1)
    pairs = [[0,0] for _ in range(tree.leaves)]
    seen = set()
    for key,x,y in assessment():
        if _string(key) in seen or len(seen)>=n:
            raise ValueError('Invalid assessment identities')
        seen.add(key)
        _verify_encoder(encoder,plan['encoder_id'])
        cell = tree.route(encoder(x))
        _verify_encoder(encoder,plan['encoder_id'])
        pairs[cell][int(_label(y,'binary'))] += 1
    if len(seen)!=n:
        raise ValueError('Invalid assessment size')
    _verify_encoder(encoder,plan['encoder_id'])
    cells,gap = _queries(pairs,parent.model,F(plan['preflight']['channel']['channel_ratio']))
    observation = dict(signed_counts=[x+noise(COUNT_BETA) for x in cells],
                       signed_half_gap=gap+noise(GAP_BETA))
    _write(folder/'assessment.json',observation)
    report = _report(plan,parent.model,dict(lock_id=_digest(plan)),observation)
    _write(folder/'report.json',report)
    return verify_recheck(parent,folder,parent_id=parent_id,expected_id=report['release_id'])
