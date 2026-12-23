"""Precommitted, ordered renewal of one family of private regression heads."""
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path
from time import time

from . import operations_math as op, upgrade_math as u, monitor_math19 as math
from . import audit19, diagnose19
from .core import _digest, _read_json
from .dual_runtime import RemoteDecoder
from .industrial import _write, _checked, _string, _verify_encoder
from .ledger import PrivacyLedger
from .lifecycle import _claim, _schema, _state
from .operations18 import contract, _Sender, levels
from .tree import PublicTree
from .upgrade17 import _lock, _row, _leaf


def schedule(design,periods,*,ttl_seconds=86400,minimum_gain='1/1000'):
    """Register an initial assessment and up to four further labeled periods."""
    c=contract(design)
    if type(ttl_seconds) is not int or not 1<=ttl_seconds<=31536000 or F(str(minimum_gain))<0:
        raise ValueError('Invalid expiry or switching threshold')
    settings=[]
    for v in periods:
        if set(v)!={'name','n','policy'} or type(v['n']) is not int or v['n']<2:
            raise ValueError('Expected name, fixed batch size and policy')
        settings.append(dict(name=_string(v['name']),n=v['n'],policy=op.policy(v['policy'])))
    if (not 1<=len(settings)<=math.MAX_PERIODS or
        len(set(v['name'] for v in settings))!=len(settings)):
        raise ValueError('Choose one to five distinct periods')
    _checked([settings[0]['n'],settings[0]['policy']],[c['n_test'],c['policy']],'initial period')
    return dict(format='certhead-renewal-1.9',design=deepcopy(design),periods=settings,
                ttl_seconds=ttl_seconds,minimum_gain=str(F(str(minimum_gain))),
                calibration=math.profile(c['leaves']),deployment=False)


def _contract(plan):
    _checked(plan,schedule(plan['design'],plan['periods'],ttl_seconds=plan['ttl_seconds'],
                           minimum_gain=plan['minimum_gain']),'renewal schedule')
    return dict(contract(plan['design']),calibration=plan['calibration'],schedule_id=_digest(plan),
                format='certhead-locked-family-1.9')


def period_contract(c,v):
    return dict(c,n_test=v['n'],policy=v['policy'],
                requirements=dict(c['requirements'],capacity=v['policy']['capacity']))


def _weights(v):
    return [v['policy'][k] for k in op.WEIGHTS[:3]]


def _rank(r,i):
    return F(r['operating']['cost']['upper']),F(r['certificates']['risk']['upper']),i


def _transition(plan,base,events,obs):
    pos=len(events)
    v=plan['periods'][pos]
    c=period_contract(base['contract'],v)
    models=base['models']
    reports=[math.assess(c,m,obs) for m in models]
    choice=op.choose(reports)
    audit19.check(c,c['public'],base['training'],obs,models,reports,choice)
    prev=events[-1] if events else None
    old=prev['focus'] if prev else None
    focus=old if old is not None else choice['index']
    pending=None
    contrasts=[]
    replaced=False
    # A replacement must beat the locked head on two consecutive cohorts.
    # One-period rank changes or an inconclusive interval never force a swap.
    if old is not None:
        for i in sorted(choice['eligible'],key=lambda j:_rank(reports[j],j)):
            if i==old:
                continue
            gain=math.paired(c,obs,models[old],models[i])
            _checked(gain,audit19.paired(c,obs,models[old],models[i]),'paired saving')
            positive=gain['lower'] is not None and F(gain['lower'])>F(plan['minimum_gain'])
            contrasts.append(dict(index=i,gain=gain,positive=positive))
        viable=[x['index'] for x in contrasts if x['positive']]
        if prev['pending'] in viable and _weights(v)==_weights(plan['periods'][pos-1]):
            focus=prev['pending']
            replaced=True
        elif viable:
            pending=viable[0]
    if focus is None:
        action='SUSPEND' if choice['action']=='RETAIN' else 'INCONCLUSIVE'
        detail=change=None
        passed=0
        active=False
    else:
        r=reports[focus]
        passed=r['passed']
        active=r['all_nine']
        detail=diagnose19.diagnose(r,alternatives=[j for j in choice['eligible'] if j!=focus])
        if not active:
            action='SUSPEND' if detail['rejected'] else 'INCONCLUSIVE'
        elif replaced:
            action='REPLACE'
        elif old is None:
            action='CERTIFY'
        else:
            action='RENEW' if prev['state']=='ACTIVE' else 'RECERTIFY'
        # Always compare the same model with its initial-cohort evaluation.
        change=diagnose19.compare(events[0]['reports'][focus] if pos else r,r,
                                  same_costs=_weights(v)==_weights(plan['periods'][0]))
    body=dict(name=v['name'],sequence=pos+1,n=v['n'],assessment=obs,policy=v['policy'],
              previous=prev['event_id'] if prev else _digest(base),lock_id=base['lock']['lock_id'],
              reports=reports,choice=choice,focus=focus,previous_focus=old,passed=passed,
              pending=pending,comparisons=contrasts,diagnosis=detail,change=change,
              state='ACTIVE' if active else 'SUSPENDED',action=action,deployable=False)
    return dict(body,event_id=_digest(body))


def _verify_base(plan,base):
    c=_contract(plan)
    s=base['screen']
    gate=math.opportunity(c,s)
    audit19.screen(c,s,gate)
    t=models=lock=None
    if gate['action']=='PROCEED':
        t=base['training']
        u.validate(t,c,'train')
        models=op.fit_candidates(c['public'],t)
        lock=_lock(c,s,gate,t,models)
    _checked(base,dict(contract=c,screen=s,gate=gate,training=t,models=models,lock=lock),'screen and training lock')


def _trace(p,base,events):
    stop=base['gate']['action']!='PROCEED'
    return dict(plan=p,base=base,events=events,tip=events[-1]['event_id'] if events else _digest(base),
                complete=stop or len(events)==len(p['periods']),deployable=False)


def _path(root,i):
    return root/f'period-{i+1:02}'


def _load(root):
    plan=_read_json(root/'schedule.json')
    base=_read_json(root/'base.json')
    for name in ('screen','gate','training','lock','models'):
        path=root/(name+'.json')
        if base[name] is None:
            if path.exists():
                raise ValueError('Unplanned artifacts after stopped preflight')
        else:
            _checked(_read_json(path),base[name],name)
    events=[]
    periods=sorted(root.glob('period-*'))
    if periods and (not base['lock'] or len(periods)>len(plan['periods'])):
        raise ValueError('Periods outside schedule')
    for i,folder in enumerate(periods):
        if folder!=_path(root,i):
            raise ValueError('Missing or out-of-order period')
        e=_read_json(folder/'event.json')
        _checked(_read_json(folder/'started.json'),
                 dict(lock_id=base['lock']['lock_id'],previous=events[-1]['event_id'] if i else _digest(base),
                      period=plan['periods'][i]),'pre-read lock')
        _checked(_read_json(folder/'assessment.json'),e['assessment'],'period release')
        events.append(e)
    return _trace(plan,base,events)


def verify_renewal(path,*,expected_id):
    """Verify a directory or a portable history, including an authenticated prefix."""
    path=Path(path)
    tr=_load(path) if path.is_dir() else _read_json(path)
    plan,base=tr['plan'],tr['base']
    _verify_base(plan,base)
    events=[]
    if tr['events'] and (not base['lock'] or len(tr['events'])>len(plan['periods'])):
        raise ValueError('Outside the authorized horizon')
    for event in tr['events']:
        computed=_transition(plan,base,events,event['assessment'])
        _checked(event,computed,'event, all candidates and decision')
        events.append(computed)
    _checked(tr,_trace(plan,base,events),'trace')
    _checked(_string(expected_id),tr['tip'],'trusted history ID')
    return tr


def _keys(roster,n):
    ids=tuple(_string(k) for k in roster)
    if len(ids)!=n or len(set(ids))!=n:
        raise ValueError('Incorrect or duplicated membership')
    return ids


def _read(encoder,c,ids,reader):
    tree=PublicTree.from_dict(c['incumbent']['tree'])
    for k,(actual,raw,y) in zip(ids,reader(),strict=True):
        _checked(_string(actual),k,'registered order')
        x=_row(encoder,c,raw)
        yield (_leaf(x[c['score_index']],c['cuts']),*u.target(y,c['lower'],c['upper']),
               tree.route(x[:c['ambient']]))


def _now():
    return int(time())


class Renewal:
    """Single persistent authority and append-only evidence, for shadow review only."""
    def __init__(self,path,ledger,plan_id):
        if not isinstance(ledger,PrivacyLedger):
            raise ValueError('Provide a persistent privacy authority')
        self._root=Path(path)
        self._ledger=ledger
        self.plan_id=_string(plan_id)
        self._pin='monitor19.'+self.plan_id
        self._cached=None

    @classmethod
    def start(cls,encoder,plan,screen,training,*,reference_keys,screen_keys,train_keys,
              ledger,cohort,out,expected_id,disjoint=False,prior_keys=()):
        if disjoint is not True or not callable(screen) or not callable(training):
            raise ValueError('Confirm disjoint privacy units and supply lazy readers')
        p=deepcopy(plan)
        _checked(_digest(p),_string(expected_id),'precommitted plan')
        c=_contract(p)
        _verify_encoder(encoder,c['encoder_id'])
        ref=_keys(reference_keys,c['n_reference'])
        _checked(_digest(ref),c['reference_id'],'reference identities')
        sk=_keys(screen_keys,c['n_screen'])
        tk=_keys(train_keys,c['n_train'])
        if len(set(ref+sk+tk))!=len(ref)+len(sk)+len(tk):
            raise ValueError('Overlapping identity rosters')
        self=cls(out,ledger,expected_id)
        if ledger.balance('training',cohort) is not None:
            raise PermissionError('Cohort already registered')
        root=self._root
        root.mkdir(parents=True,exist_ok=False)
        _write(root/'schedule.json',p)
        with ledger._transaction(write=True) as db:
            _schema(db)
            _claim(db,ledger,prior_keys,prior=True)
            _claim(db,ledger,ref,prior=True)
            _claim(db,ledger,sk)
            db.execute('INSERT INTO ch13_tracks VALUES (?,?,?,?,?,?,?)',
                       (self._pin,self.plan_id,0,self.plan_id,'CHECKING',0,0))
        # A single pre-charge covers disjoint positions across all planned roles.
        ledger.reserve_training(cohort,train_epsilon=1,assessment_epsilon=1,limit=1)
        s=op.emit(_read(encoder,c,sk,screen),c,'screen')
        _write(root/'screen.json',s)
        gate=math.opportunity(c,s)
        _write(root/'gate.json',gate)
        audit19.screen(c,s,gate)
        t=models=lock=None
        if gate['action']=='PROCEED':
            with ledger._transaction(write=True) as db:
                _claim(db,ledger,tk)
            t=op.emit(_read(encoder,c,tk,training),c,'train')
            _write(root/'training.json',t)
            models=op.fit_candidates(c['public'],t)
            lock=_lock(c,s,gate,t,models)
            _write(root/'models.json',models)
            _write(root/'lock.json',lock)
        base=dict(contract=c,screen=s,gate=gate,training=t,models=models,lock=lock)
        _write(root/'base.json',base)
        _checked(verify_renewal(root,expected_id=_digest(base)),_trace(p,base,[]),'saved plan and lock')
        with ledger._transaction(write=True) as db:
            db.execute('UPDATE ch13_tracks SET tip=?,state=? WHERE parent=?',
                       (_digest(base),'PENDING' if lock else 'STOPPED',self._pin))
        return self

    @classmethod
    def resume(cls,*,out,ledger,plan_id):
        self=cls(out,ledger,plan_id)
        self.history()
        return self

    def status(self):
        with self._ledger._transaction(write=False) as db:
            a=_state(db,self._pin)
        _checked(a['plan'],self.plan_id,'authority plan')
        if a['state']=='ACTIVE' and not a['issued']<=_now()<a['expires']:
            a['state']='EXPIRED'
        return dict(a,deployable=False)

    def history(self):
        a=self.status()
        if a['state']=='CHECKING':
            raise PermissionError('Period still in progress or interrupted. Do not retry.')
        tr=_load(self._root)
        _checked([_digest(tr['plan']),len(tr['events']),tr['tip']],
                 [self.plan_id,a['batch'],a['tip']],'current plan, sequence and tip')
        fingerprint=_digest(tr)
        if self._cached!=fingerprint:
            _checked(verify_renewal(self._root,expected_id=a['tip']),tr,'stable evidence')
            self._cached=fingerprint
        return tr

    def export(self,path,*,expected_id):
        trace=self.history()
        _checked(trace['tip'],_string(expected_id),'authority tip')
        _write(path,trace)

    def observe(self,encoder,rows,*,name,keys):
        tr=self.history()
        if tr['complete'] or not callable(rows):
            raise PermissionError('Need a planned next period and lazy reader')
        plan,base,events=tr['plan'],tr['base'],tr['events']
        pos=len(events)
        v=plan['periods'][pos]
        _checked(name,v['name'],'scheduled period')
        ids=_keys(keys,v['n'])
        c=period_contract(base['contract'],v)
        _verify_encoder(encoder,c['encoder_id'])
        dest=_path(self._root,pos)
        with self._ledger._transaction(write=True) as db:
            snap=_state(db,self._pin)
            if (snap['tip']!=tr['tip'] or snap['batch']!=pos or
                snap['state'] not in ('PENDING','ACTIVE','SUSPENDED') or dest.exists()):
                raise PermissionError('Stale or unfinished review')
            _claim(db,self._ledger,ids)
            db.execute("UPDATE ch13_tracks SET state='CHECKING' WHERE parent=?",(self._pin,))
        # Errors retain CHECKING and all spent identities. No fallback to the old client.
        dest.mkdir()
        _write(dest/'started.json',dict(lock_id=base['lock']['lock_id'],previous=tr['tip'],period=v))
        obs=op.emit(_read(encoder,c,ids,rows),c,'test')
        _write(dest/'assessment.json',obs)
        event=_transition(plan,base,events,obs)
        _write(dest/'event.json',event)
        saved=_load(self._root)
        _checked(saved,_trace(plan,base,events+[event]),'committed event')
        with self._ledger._transaction(write=True) as db:
            snap=_state(db,self._pin)
            if snap['tip']!=tr['tip'] or snap['state']!='CHECKING':
                raise PermissionError('Lost monitoring authority')
            now=_now()
            db.execute('UPDATE ch13_tracks SET seq=?,tip=?,state=?,issued=?,expires=? WHERE parent=?',
                       (pos+1,event['event_id'],event['state'],now,now+plan['ttl_seconds'],self._pin))
        self._cached=_digest(saved)
        return event

    def _guard(self,pin):
        a=self.status()
        if a['state']!='ACTIVE' or a['tip']!=pin:
            raise PermissionError('No current shadow authorization')

    def client(self,encoder,*,expected_id):
        self._guard(_string(expected_id))
        tr=self.history()
        _checked(tr['tip'],expected_id,'active event')
        event=tr['events'][-1]
        if event['state']!='ACTIVE' or not event['reports'][event['focus']]['all_nine']:
            raise PermissionError('All nine certificates are required')
        c=tr['base']['contract']
        _verify_encoder(encoder,c['encoder_id'])
        m=tr['base']['models'][event['focus']]
        return _Guard(self,expected_id,_Sender(encoder,self._ledger,c,m),
                      RemoteDecoder(levels(c,m),F(c['threshold'])))


class _Guard:
    def __init__(self,track,pin,sender,decoder):
        self._track,self._pin,self._sender,self.decoder=track,pin,sender,decoder

    def message(self,raw,*,subject):
        self._track._guard(self._pin)
        symbol=self._sender.message(raw,subject=subject)
        self._track._guard(self._pin)
        return symbol
