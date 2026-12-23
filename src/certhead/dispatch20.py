"""Scheduled shadow service for a registered track, with an explicit simulation clock.

The dispatcher consumes ordered requests, outcomes and batch deliveries. Only a
randomized symbol and public scheduling information enter the service receipts.
"""
from contextlib import ExitStack
from fractions import Fraction
from http.client import HTTPConnection
from secrets import token_hex
from threading import Thread
from time import perf_counter_ns
from math import ceil
from .core import canonical, _digest
from .industrial import _checked
from .sdk20 import Inference, loopback
from .renewal191 import Renewal
from .audit20 import check

class VirtualClock:
    """For a sealed simulation only. Never attach this to a real site account."""
    def __init__(self,start):
        self.now=start
        class SimulatedRenewal(Renewal):
            @staticmethod
            def _now():
                return self.now
        self.authority=SimulatedRenewal
    def advance(self,t):
        if type(t) is not int or t<self.now:
            raise ValueError('Clock moved backwards')
        self.now=t

class Endpoint:
    """Run one loopback endpoint per active event. No HTTP retries."""
    def __init__(self,track,encoder,tip):
        self.inference=Inference(track,encoder,expected_id=tip)
        self.token=token_hex(32)
        self.server=loopback(self.inference,token=self.token)
        self.thread=Thread(target=self.server.serve_forever,args=(.01,),daemon=True)
        self.thread.start()
    def close(self):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()
    def predict(self,raw,subject):
        c=HTTPConnection('127.0.0.1',self.server.server_port,timeout=10)
        try:
            c.request('POST','/message',canonical(dict(subject=subject,input=raw)),
                      headers={'Authorization':'Bearer '+self.token,'Content-Type':'application/json'})
            response=c.getresponse()
            body=response.read()
            if response.status!=200 or body not in (b'0',b'1',b'2'):
                raise PermissionError('No output. Preserve reservations and stop.')
            return int(body),self.inference.decode(int(body))
        finally:
            c.close()

def _stream(spec):
    # A batch released at the current instant is applied before any request.
    jobs=[(w['end']+w['delay'],0,w) for w in spec['windows']]
    for at in spec['requests']:
        jobs.extend(((at,2,at),(at+spec['label_delay'],1,at)))
    if max(t for t,_,_ in jobs)>spec['finish']:
        raise ValueError('Insufficient follow-up')
    return sorted(jobs,key=lambda x:x[:2])

def validate(plan,spec):
    """Check delivery timing against the frozen plan before opening any batch."""
    w=spec['windows']
    t=spec['requests']
    if not w or len(w)>5 or [v['name'] for v in w]!=[p['name'] for p in plan['periods']]:
        raise ValueError('Unregistered schedule')
    if type(spec['label_delay']) is not int or spec['label_delay']<=0 or type(spec['finish']) is not int:
        raise ValueError('Missing outcome delay')
    for i,v in enumerate(w):
        if (set(v)!={'name','start','end','delay'} or
                any(type(v[k]) is not int for k in ('start','end','delay')) or
                v['start']>=v['end'] or v['delay']<0 or
                (i and (v['start']!=w[i-1]['end'] or
                 v['end']+v['delay']<=w[i-1]['end']+w[i-1]['delay']))):
            raise ValueError('Invalid window sequence')
    if (any(type(a) is not int or a<w[0]['start'] for a in t) or sorted(set(t))!=t or
        set(spec)!={'windows','requests','label_delay','finish'}):
        raise ValueError('Invalid fixed request roster')
    _stream(spec)

def dispatch(track,encoder,source,clock,record,*,expected_schedule,private_metrics=None):
    """Simulate once on a newly locked track. An error stops processing.

    The caller owns its ledger and the write-once journal. No message is issued
    unless the prior evidence is still valid. No outcome enters model selection.
    """
    spec=source.spec
    _checked(_digest(spec),expected_schedule,'externally committed timing')
    initial=track.history()
    validate(initial['plan'],spec)
    status=track.status()
    if initial['events'] or status['state']!='PENDING' or not isinstance(track,clock.authority):
        raise PermissionError('Expected a fresh pending simulation')
    log=dict(decisions=[],requests=[])
    pending={}
    absolute=squared=Fraction(0)
    completed=0
    latencies=[]
    head=None
    endpoint=None
    with ExitStack() as stack:
        for at,kind,item in _stream(spec):
            clock.advance(at)
            source.set_time(at)
            if kind==0:
                name=item['name']
                stack.close()
                endpoint=None
                event=track.observe(encoder,lambda:source.rows(name),name=name,keys=source.keys(name))
                head=event['focus']
                status=track.status()
                dec=dict(name=name,opened=at,decided=at,expires=status['expires'],
                         tip=status['tip'],head=head,state=status['state'])
                record('assessment',dec)
                log['decisions'].append(dec)
                if status['state']=='ACTIVE':
                    endpoint=Endpoint(track,encoder,status['tip'])
                    stack.callback(endpoint.close)
            elif kind==1:
                # Only previously recorded messages get a label. Scores stay
                # inside the trusted process. The outcome never goes to HTTP.
                if item in pending:
                    receipt,decision=pending.pop(item)
                    y=Fraction(source.label(item))
                    error=decision.score-y
                    absolute+=abs(error)
                    squared+=error**2
                    completed+=1
                    receipt['joined']=at
                    record('join',dict(request=item,at=at))
            else:
                status=track.status()
                tip=status['tip']
                r=dict(at=at,state=status['state'],tip=tip,head=head,symbol=None,joined=None)
                if status['state']=='ACTIVE':
                    raw=source.features(at)
                    start=perf_counter_ns()
                    r['symbol'],decision=endpoint.predict(raw,source.subject(at))
                    latencies.append(perf_counter_ns()-start)
                    pending[at]=(r,decision)
                else:
                    # Confirm that both a cached sender and a new sender are
                    # denied before touching the feature or reserving a symbol.
                    for probe in ([lambda: endpoint.inference.decoder] if endpoint else [])+[
                            lambda: Inference(track,encoder,expected_id=tip)]:
                        try:
                            probe()
                        except PermissionError:
                            continue
                        raise RuntimeError('Inactive request unexpectedly allowed')
                record('request',dict(r))
                log['requests'].append(r)
    if pending:
        raise RuntimeError('Unmatched labels')
    clock.advance(spec['finish'])
    source.set_time(spec['finish'])
    result=check(track.history(),spec,log)
    samples=sorted(latencies)
    timing=dict(n=len(samples), **{k:samples[ceil(len(samples)*q/100)-1] if samples else None
                                    for k,q in [('median_ns',50),('p95_ns',95),('p99_ns',99)]})
    if private_metrics is not None and completed:
        # Trusted diagnostic only. Do not include this in evidence or expose to a receiver.
        private_metrics.update(mae=absolute/completed,mse=squared/completed,n=completed)
    return log,result,timing

def journal(spec,log):
    """Reconstruct the unjoined state of every request and each later receipt."""
    ri=iter(log['requests'])
    di=iter(log['decisions'])
    served=set()
    for at,kind,item in _stream(spec):
        if kind==0:
            yield ['assessment',next(di)]
        elif kind==1:
            if item in served:
                yield ['join',dict(request=item,at=at)]
        else:
            r=next(ri)
            if r['symbol'] is not None:
                served.add(at)
            yield ['request',dict(r,joined=None)]
