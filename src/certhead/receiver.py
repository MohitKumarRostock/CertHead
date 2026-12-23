"""One fixed encoder, one locked binary head, one private receiver assessment."""
from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path

from .core import _digest, _read_json, _label, canonical
from .dual_runtime import _Local, RemoteClient, RemoteDecoder
from .industrial import _checked, _string, _verify_encoder, _write
from .ledger import PrivacyLedger
from .operating_search import EXAMPLE, _req
from .privacy import noise
from .receiver_math import (COUNT_BETA, GAP_BETA, receiver_preflight, calibration,
                            fit_receiver, _queries, assess_receiver)
from .statistics import release
from .tree import PublicTree

FORMAT = 'certhead-receiver-1.2'
_FILES = ('contract','training','model','lock','assessment','report')


def _contract(*, name, encoder_id, tree, n_train, n_test, requirements, studies,
              confidence, n_public, provenance):
    if type(n_train) is not int or n_train<1 or type(n_public) is not int or n_public<0:
        raise ValueError('Invalid public sizes')
    if not isinstance(tree, PublicTree) or not 2<=tree.leaves<=16:
        raise ValueError('Choose a fixed public tree with 2, 4, 8 or 16 leaves')
    req = _req(requirements)
    pre = receiver_preflight(n_test,req)
    if type(provenance) is not dict:
        raise ValueError('Expected a public provenance dictionary')
    import json
    provenance = json.loads(canonical(provenance))
    return dict(format=FORMAT, name=_string(name), encoder_id=_string(encoder_id),
                tree=tree.to_dict(), n_train=n_train, n_test=n_test, n_public=n_public,
                requirements=req.to_dict(), provenance=provenance, preflight=pre,
                calibration=calibration(studies,confidence), grid=10, label='binary',
                training='signed finest leaf counts, geometric 2/3',
                observation='signed TN FP FN TP and signed ceil(total randomized gap / 2)',
                policy='maximin expected slacks, bit 1 triggers review',
                scope='fixed assessment cohort, expectation over the released bit')


def _restore(c):
    plan = c['calibration']
    return _contract(name=c['name'],encoder_id=c['encoder_id'],tree=PublicTree.from_dict(c['tree']),
                     n_train=c['n_train'],n_test=c['n_test'],n_public=c['n_public'],
                     requirements=c['requirements'],provenance=c['provenance'],
                     studies=plan['studies'],confidence=plan['confidence'])


def _lock(c,t,m):
    body = dict(contract_id=_digest(c), training_id=_digest(t), model_id=_digest(m))
    return dict(body,lock_id=_digest(body))


def _report(c,m,locked,o):
    certs = assess_receiver(o,m,c)
    passed = sum(d['status']=='CERTIFIED' for d in certs.values())
    body = dict(lock_id=locked['lock_id'],assessment_id=_digest(o),
                coverage=c['calibration']['coverage'],certificates=certs,passed=passed,
                all_six=passed==6,deployable=False,public_class_totals=False)
    return dict(body,release_id=_digest(body))


@dataclass(frozen=True)
class ReceiverResult:
    contract: dict
    training: dict
    model: dict
    lock: dict
    assessment: dict
    report: dict

    def verify(self, expected_id=None):
        c = _restore(self.contract)
        _checked(self.contract,c,'contract')
        m = fit_receiver(self.training,c)
        _checked(self.model,m,'training optimum')
        locked = _lock(c,self.training,m)
        _checked(self.lock,locked,'pre-assessment lock')
        report = _report(c,m,locked,self.assessment)
        _checked(self.report,report,'assessment')
        if expected_id is not None and expected_id != report['release_id']:
            raise ValueError('Unexpected receiver release ID')
        return deepcopy(report)

    def client(self, encoder, *, ledger, expected_id):
        """Research client for a verified pass. The caller must pin the release externally."""
        if not isinstance(ledger,PrivacyLedger):
            raise ValueError('Use a private persistent query ledger')
        snap = deepcopy(self)
        result = snap.verify(_string(expected_id))
        if not result['all_six']:
            raise PermissionError('Receiver did not certify all six requirements')
        c,m = snap.contract,snap.model
        _verify_encoder(encoder,c['encoder_id'])
        ratio = F(c['preflight']['channel']['channel_ratio'])
        decoder = RemoteDecoder(tuple(F(k,10) for k in m['ticks']), F(m['threshold']))
        local = _Local(encoder,c['encoder_id'],PublicTree.from_dict(c['tree']),
                       m['mask'],ratio,ratio,ledger,ratio)
        return RemoteClient(local,decoder)


def verify_receiver(folder, *, expected_id=None):
    """Reconstruct selection, lock, exact confidence bounds and decision without source data."""
    result = ReceiverResult(*(_read_json(Path(folder)/(k+'.json')) for k in _FILES))
    result.verify(expected_id)
    return result


class CertHead:
    """Adapt any fixed, versioned encoder with a binary label and public partition.

    No callable is invoked by construction or preflight. Each protected input
    factory yields (stable_id, raw_input, target). See RECEIVER.md for assumptions.
    """
    def __init__(self, encoder, tree, *, name, n_train, n_test, requirements=EXAMPLE,
                 n_public=0, provenance=None, studies=1, confidence='0.95'):
        eid = getattr(encoder,'encoder_id',None)
        _verify_encoder(encoder,_string(eid))
        self._encoder = encoder
        self._data = _contract(name=name,encoder_id=eid,tree=tree,n_train=n_train,n_test=n_test,
                               requirements=requirements,studies=studies,confidence=confidence,
                               n_public=n_public,provenance={} if provenance is None else provenance)
        self._id = _digest(self._data)

    def contract(self):
        c = deepcopy(self._data)
        if _digest(c)!=self._id:
            raise ValueError('Changed public requirements')
        return c

    def preflight(self):
        return self.contract()['preflight']

    def fit_and_certify(self, training, assessment, *, ledger, cohort, out,
                        public_keys=tuple, disjoint=False):
        """Persist and check the fitted head before opening the assessment factory."""
        c = self.contract()
        if not c['preflight']['allowed']:
            raise ValueError(c['preflight']['reason'])
        if disjoint is not True or not isinstance(ledger, PrivacyLedger):
            raise ValueError('Confirm disjoint roles and provide a persistent authority')
        if not all(callable(f) for f in (public_keys,training,assessment)):
            raise ValueError('Pass lazy role factories')
        encoder = self._encoder
        _verify_encoder(encoder,c['encoder_id'])
        tree = PublicTree.from_dict(c['tree'])
        seen = set()
        for key in public_keys():
            if _string(key) in seen:
                raise ValueError('Duplicate public identity')
            seen.add(key)
        if len(seen)!=c['n_public']:
            raise ValueError('Wrong number of public identities')
        folder = Path(out)
        folder.mkdir(exist_ok=False,parents=True)
        _write(folder/'contract.json',c)
        ledger.reserve_training(_string(cohort),train_epsilon=1,assessment_epsilon=1,limit=1)

        def stream(factory,n):
            used = 0
            for key, raw, y in factory():
                if used>=n or _string(key) in seen:
                    raise ValueError('Invalid role size or repeated identity')
                seen.add(key)
                _verify_encoder(encoder,c['encoder_id'])
                cell = tree.route(encoder(raw))
                _verify_encoder(encoder,c['encoder_id'])
                yield cell, int(_label(y,'binary'))
                used += 1
            if used!=n:
                raise ValueError('Role size mismatch')
            _verify_encoder(encoder,c['encoder_id'])

        t = release(stream(training,c['n_train']),leaves=tree.leaves,Q=1,budget=1,
                    assessment=False,layout='leaves',mechanism='geometric')
        _write(folder/'training.json',t)
        m = fit_receiver(t,c)
        _write(folder/'model.json',m)
        locked = _lock(c,t,m)
        _write(folder/'lock.json',locked)
        for k,v in zip(_FILES,(c,t,m,locked)):
            _checked(_read_json(folder/(k+'.json')),v,k)
        pairs = [[0,0] for _ in range(tree.leaves)]
        for i,y in stream(assessment,c['n_test']):
            pairs[i][y] += 1
        cells,gap = _queries(pairs,m,F(c['preflight']['channel']['channel_ratio']))
        obs = dict(signed_counts=[v+noise(COUNT_BETA) for v in cells],
                   signed_half_gap=gap+noise(GAP_BETA))
        _write(folder/'assessment.json',obs)
        report = _report(c,m,locked,obs)
        _write(folder/'report.json',report)
        return verify_receiver(folder,expected_id=report['release_id'])
