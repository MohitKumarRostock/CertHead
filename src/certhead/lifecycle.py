"""Fixed-horizon certification, private identity claims and live shadow interlocks."""
from copy import deepcopy
from fractions import Fraction as F
import hmac
import json
from pathlib import Path
import time

from .core import canonical, _read_json, _digest
from .industrial import _checked, _string, _write, _verify_encoder
from .ledger import PrivacyLedger, BudgetExceeded
from .receiver import ReceiverResult
from .receiver_math import calibration
from .recheck import _plan, recheck, verify_recheck


def _threshold(value):
    g = F(str(value))
    if not 0 < g <= 1:
        raise ValueError('Choose a minimum worthwhile improvement in (0,1]')
    return g


def _interval(c):
    if c['lower'] is None or c['upper'] is None:
        return None
    a,b = F(c['lower']),F(c['upper'])
    if not 0 <= a <= b <= 1:
        raise ValueError('Contradictory or invalid interval')
    return a,b


def gain_decision(lower, upper, minimum='0.01'):
    """Compare a verified finite-family excess interval with a worthwhile gain."""
    target = _threshold(minimum)
    interval = _interval(dict(lower=lower,upper=upper))
    if interval is None:
        return 'COLLECT_EVIDENCE'
    lo,hi = interval
    if hi < target:
        return 'SKIP_RETRAINING'
    if lo >= target:
        return 'CONSIDER_RETRAINING'
    return 'COLLECT_EVIDENCE'


def _change(reference, current):
    """Positive means worse. Both underlying intervals share the horizon event."""
    result = {}
    for key in ('risk','excess','recall','false_alarm'):
        x,y = _interval(reference[key]),_interval(current[key])
        if x is None or y is None:
            result[key] = dict(lower=None,upper=None,trend='UNRESOLVED')
            continue
        if key=='recall':
            x,y = y,x
        lo,hi = y[0]-x[1],y[1]-x[0]
        trend = 'WORSE' if lo>0 else 'BETTER' if hi<0 else 'UNRESOLVED'
        result[key] = dict(lower=str(lo),upper=str(hi),trend=trend)
    return result


def _event(plan, index, previous, first, report):
    certificates = report['certificates']
    gap = certificates['excess']
    gain = gain_decision(gap['lower'],gap['upper'],plan['minimum_gain'])
    failed = sorted(k for k,v in certificates.items() if v['status']=='REJECTED')
    uncertain = sorted(k for k,v in certificates.items() if v['status']=='INCONCLUSIVE')
    active = report['all_six']
    renewal = previous and previous['state']=='ACTIVE'
    review = ('recall' in failed or 'false_alarm' in failed or
              ('risk' in failed and gain=='SKIP_RETRAINING'))
    body = dict(batch=index,n=plan['sizes'][index-1],plan_id=_digest(plan),
                previous_id=previous['event_id'] if previous else _digest(plan),
                release_id=report['release_id'],passed=report['passed'],
                state='ACTIVE' if active else 'SUSPENDED',
                action=('RENEW' if renewal else 'CERTIFY') if active else 'SUSPEND',
                gain_action=gain,review_encoder=review,failed=failed,uncertain=uncertain,
                certificates=certificates,change_from_first=(
                    _change(first['certificates'],certificates) if first else {}),
                training_authorized=False,deployable=False)
    return dict(body,event_id=_digest(body))


def _protocol(parent, parent_id, *, name, sizes, minimum_gain, confidence,
              ttl_seconds, provenance):
    if type(parent) is not ReceiverResult or not parent.verify(_string(parent_id))['all_six']:
        raise ValueError('Start with a verified six-certificate receiver')
    sizes = list(sizes)
    if not sizes or len(sizes)>10000 or type(ttl_seconds) is not int or not 1<=ttl_seconds<=31536000:
        raise ValueError('Declare a finite horizon and positive expiry in seconds')
    if not isinstance(provenance,dict):
        raise ValueError('Use public JSON provenance')
    if any(type(n) is not int or n<2 for n in sizes):
        raise ValueError('Invalid batch sizes')
    cal = calibration(len(sizes),confidence)
    for n in set(sizes):
        _plan(parent,parent_id,'preflight',n,len(sizes),confidence)
    return dict(format='certhead-lifecycle-1.3',name=_string(name),parent_id=parent_id,
                parent_lock_id=parent.lock['lock_id'],sizes=sizes,calibration=cal,
                minimum_gain=str(_threshold(minimum_gain)),ttl_seconds=ttl_seconds,
                provenance=json.loads(canonical(provenance)),
                scope='fixed predeclared assessments, disjoint replacement units, shadow only')


def _batch_plan(parent, plan, i):
    return _plan(parent,plan['parent_id'],f"assessment-{i}-{_digest(plan)}",
                 plan['sizes'][i-1],len(plan['sizes']),plan['calibration']['confidence'])


def _folder(root,i):
    return Path(root)/f'batch-{i:04d}'


def verify_lifecycle(parent, folder, *, parent_id, expected_id, through=None):
    """Rebuild the full history, or an explicitly requested prefix, up to a trusted tip."""
    root = Path(folder)
    parent = deepcopy(parent)
    raw = _read_json(root/'lifecycle.json')
    plan = _protocol(parent,parent_id,name=raw['name'],sizes=raw['sizes'],
                     minimum_gain=raw['minimum_gain'],confidence=raw['calibration']['confidence'],
                     ttl_seconds=raw['ttl_seconds'],provenance=raw['provenance'])
    _checked(raw,plan,'lifecycle plan')
    stop = len(plan['sizes']) if through is None else through
    if type(stop) is not int or not 0<=stop<=len(plan['sizes']):
        raise ValueError('Outside the monitoring horizon')
    steps = []
    for i in range(1,stop+1):
        path = _folder(root,i)
        _checked(_read_json(path/'plan.json'),_batch_plan(parent,plan,i),'batch plan')
        report = verify_recheck(parent,path,parent_id=parent_id)
        event = _event(plan,i,steps[-1] if steps else None,steps[0] if steps else None,report)
        _checked(_read_json(path/'event.json'),event,'lifecycle transition')
        steps.append(event)
    tip = steps[-1]['event_id'] if steps else _digest(plan)
    _checked(tip,_string(expected_id),'trusted lifecycle tip')
    return dict(plan=plan,steps=steps,tip=tip,complete=stop==len(plan['sizes']),deployable=False)


def _now():
    return int(time.time())


def _identity(ledger,key):
    # Domain-separated pseudonyms never enter public evidence.
    return hmac.digest(ledger._namespace,b'certhead13-record\0'+_string(key).encode('utf8'),'sha256')


def _schema(db):
    db.execute('CREATE TABLE IF NOT EXISTS ch13_records (token BLOB PRIMARY KEY)')
    db.execute('''CREATE TABLE IF NOT EXISTS ch13_tracks (
        parent TEXT PRIMARY KEY, plan TEXT UNIQUE NOT NULL, seq INTEGER NOT NULL,
        tip TEXT NOT NULL, state TEXT NOT NULL, issued INTEGER NOT NULL, expires INTEGER NOT NULL)''')


def _state(db,parent):
    row = db.execute('SELECT plan,seq,tip,state,issued,expires FROM ch13_tracks WHERE parent=?',
                     (parent,)).fetchone()
    if row is None:
        raise PermissionError('No registered lifecycle')
    return dict(zip(('plan','batch','tip','state','issued','expires'),row))


def _claim(db,ledger,keys,*,prior=False):
    tokens = [(_identity(ledger,k),) for k in keys]
    if len(tokens)!=len(set(tokens)):
        raise ValueError('Duplicate identity in roster')
    old = db.total_changes
    db.executemany('INSERT OR IGNORE INTO ch13_records(token) VALUES (?)', tokens)
    if not prior and db.total_changes-old!=len(tokens):
        raise BudgetExceeded('Record already registered with this authority')


class Lifecycle:
    """One durable track per pinned parent and authority. No automatic training."""
    def __init__(self, parent, ledger, root, plan):
        self._parent = deepcopy(parent)
        self._root = Path(root)
        self._plan = deepcopy(plan)
        self._ledger = ledger
        self._pin = plan['parent_id']
        self.plan_id = _digest(plan)

    @classmethod
    def start(cls,parent,*,parent_id,name,sizes,ledger,out,prior_keys,
              disjoint=False,minimum_gain='0.01',confidence='0.95',
              ttl_seconds=86400,provenance=None):
        if not isinstance(ledger,PrivacyLedger) or disjoint is not True:
            raise ValueError('Confirm disjointness and provide the private ledger')
        parent = deepcopy(parent)
        plan = _protocol(parent,parent_id,name=name,sizes=sizes,minimum_gain=minimum_gain,
                         confidence=confidence,ttl_seconds=ttl_seconds,
                         provenance=provenance if provenance is not None else {})
        track = cls(parent,ledger,out,plan)
        track._root.mkdir(parents=True,exist_ok=False)
        _write(track._root/'lifecycle.json',plan)
        with ledger._transaction(write=True) as db:
            _schema(db)
            if db.execute('SELECT 1 FROM ch13_tracks WHERE parent=?',(parent_id,)).fetchone():
                raise PermissionError('Existing track. Reopen it instead.')
            _claim(db,ledger,prior_keys,prior=True)
            db.execute('INSERT INTO ch13_tracks VALUES (?,?,?,?,?,?,?)',
                       (parent_id,track.plan_id,0,track.plan_id,'PENDING',0,0))
        return track

    @classmethod
    def resume(cls,parent,*,parent_id,ledger,out,plan_id):
        if not isinstance(ledger,PrivacyLedger):
            raise ValueError('Expected persistent authority')
        plan = _read_json(Path(out)/'lifecycle.json')
        _checked(plan['parent_id'],_string(parent_id),'parent ID')
        _checked(_digest(plan),_string(plan_id),'plan ID')
        track = cls(parent,ledger,out,plan)
        track.history()
        return track

    def _snapshot(self):
        with self._ledger._transaction(write=False) as db:
            current = _state(db,self._pin)
        _checked(current['plan'],self.plan_id,'authority')
        _checked(_digest(self._plan),self.plan_id,'in-memory contract')
        return current

    def status(self):
        snap = self._snapshot()
        if snap['state']=='ACTIVE' and not snap['issued']<=_now()<snap['expires']:
            snap['state']='EXPIRED'
        snap['deployable'] = False
        return snap

    def history(self):
        snap = self._snapshot()
        return verify_lifecycle(self._parent,self._root,parent_id=self._pin,
                                through=snap['batch'],expected_id=snap['tip'])

    def observe(self, encoder, rows, *, batch, keys):
        """Claim ordered public membership before decoding the first protected row."""
        if type(batch) is not int or not callable(rows):
            raise ValueError('Pass a batch number and a lazy rows factory')
        plan = deepcopy(self._plan)
        _verify_encoder(encoder,self._parent.contract['encoder_id'])
        history = self.history()
        if batch!=len(history['steps'])+1 or history['complete']:
            raise PermissionError('Expected the next registered batch within the horizon')
        ids = tuple(keys)
        if len(ids)!=plan['sizes'][batch-1]:
            raise ValueError('Unregistered roster size')
        dest = _folder(self._root,batch)
        if dest.exists():
            raise PermissionError('Existing output. No retries.')
        bp = _batch_plan(self._parent,plan,batch)
        with self._ledger._transaction(write=True) as db:
            snap = _state(db,self._pin)
            if (snap['state'] not in ('PENDING','ACTIVE','SUSPENDED') or
                snap['tip']!=history['tip'] or snap['batch']!=batch-1 or
                snap['plan']!=self.plan_id):
                raise PermissionError('Stale or incomplete lifecycle')
            _claim(db,self._ledger,ids)
            db.execute("UPDATE ch13_tracks SET state='CHECKING' WHERE parent=?",(self._pin,))
        # Fail closed. Exceptions or crashes leave CHECKING and retain record claims.
        def ordered():
            for j,(key,x,y) in enumerate(rows()):
                if j>=len(ids) or key!=ids[j]:
                    raise ValueError('Unexpected registered order')
                yield key,x,y
        report = recheck(self._parent,encoder,ordered,parent_id=self._pin,name=bp['name'],
                         n=bp['n_test'],ledger=self._ledger,cohort='monitor.'+_digest(bp),
                         out=dest,disjoint=True,studies=len(plan['sizes']),
                         confidence=plan['calibration']['confidence'])
        steps = history['steps']
        event = _event(plan,batch,steps[-1] if steps else None,steps[0] if steps else None,report)
        _write(dest/'event.json',event)
        _checked(_read_json(dest/'plan.json'),bp,'saved batch contract')
        _checked(_read_json(dest/'event.json'),event,'saved event')
        with self._ledger._transaction(write=True) as db:
            live = _state(db,self._pin)
            if live['state']!='CHECKING' or live['tip']!=history['tip']:
                raise PermissionError('Lost exclusive assessment slot')
            now = _now()
            db.execute('UPDATE ch13_tracks SET seq=?,tip=?,state=?,issued=?,expires=? WHERE parent=?',
                       (batch,event['event_id'],event['state'],now,now+plan['ttl_seconds'],self._pin))
        return event

    def _guard(self,pin):
        snap = self.status()
        if snap['tip']!=pin or snap['state']!='ACTIVE':
            raise PermissionError('No current shadow authorization')

    def client(self,encoder,*,expected_id):
        """Recheck a pinned history. Every new event invalidates all older clients."""
        self._guard(_string(expected_id))
        trace = self.history()
        _checked(trace['tip'],expected_id,'current event')
        if not trace['steps'] or trace['steps'][-1]['state']!='ACTIVE':
            raise PermissionError('Unavailable')
        client = self._parent.client(encoder,ledger=self._ledger,expected_id=self._pin)
        return _GuardedClient(self,expected_id,client)


class _GuardedClient:
    def __init__(self,track,pin,client):
        self._track,self._pin,self._client = track,pin,client
        self.decoder = client.decoder

    def message(self,x,*,subject):
        self._track._guard(self._pin)
        bit = self._client.message(x,subject=subject)
        # Suppress an in-flight message if the state changed during encoding.
        self._track._guard(self._pin)
        return bit
