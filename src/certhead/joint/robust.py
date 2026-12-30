"""CertHead Phase 12.39. Offline certificates under uncertain dependence.
Apache-2.0. Exact arithmetic for two fixed finite group laws. No operating authority.
"""
from pathlib import Path
import json,hashlib,re
from fractions import Fraction as F
from math import comb
from functools import lru_cache

from .linear import Program,require
from . import recipient

NAMES=('loss','overall','uncalled','primary','alternative','gross')
STRICT=NAMES[1:5]
SCHEMA='certhead.dependence/1'
FLAGS=dict(operating_permission=False,external_replication=False,field_validation=False,
           commercial_clearance=False,release_authorized=False)
SHARES=(F(1,4),F(3,4))

def encode(x):
    return json.dumps(x,sort_keys=True,allow_nan=False,separators=(',',':')).encode('ascii')
def key(x):return hashlib.sha256(encode(x)).hexdigest()
def show(x):return json.loads(json.dumps(x,default=str,allow_nan=False))
def fields(x,names):require(type(x) is dict and x.keys()==set(names.split()),"Unexpected or missing fields. Expected "+names)
def rat(x,limit=120):
    require(type(x) is str and 1<=len(x)<=limit and re.fullmatch(r'[0-9]+(?:/[1-9][0-9]*)?',x),"Nonnegative rational string required")
    r=F(x)
    require(str(r)==x,"Reduced rational required")
    return r
def prob(x,limit=120):
    r=rat(x,limit)
    require(r<=1,"Probability exceeds one")
    return r
def pair(x):
    require(type(x) is list and len(x)==2,"Two entries required")
    return x
def limits(x,limit=120):
    a,b=(prob(v,limit) for v in pair(x))
    require(a<=b,"Reversed limits")
    return a,b

def parse(case,terms):
    fields(case,'groups miss ticks schedule timing')
    audit=type(terms) is dict and terms.get('observer')=='instruction_and_audit'
    fields(terms,'observer max_factor per_request per_call'+(' fidelity' if audit else ''))
    f=prob(terms['fidelity'],4096) if audit else None
    require(not audit or f>=F(1,2),"Audit fidelity must be between 1/2 and 1")
    m=prob(case['miss'])
    groups=[]
    for g in pair(case['groups']):
        fields(g,'error ws wt st ratio')
        l,u=pair(g['ratio'])
        l=prob(l)
        if u is not None:
            u=rat(u)
            require(u>=l,"Reversed triple constraint")
        groups.append((prob(g['error']),limits(g['ws'],4096),limits(g['wt'],4096),limits(g['st']),(l,u)))
    tick=pair(case['ticks'])
    require(all(type(a) is int for a in tick) and 0<=tick[0]<tick[1]<=4,"Two increasing grid ticks required")
    s=case['schedule']
    require(s in ('expected','blocks'),"Unknown schedule")
    t=case['timing']
    require(type(t) is dict,"Timing declaration required")
    if t.get('kind')=='pooled':
        fields(t,'kind delay')
        timing=(prob(t['delay'],4096),)
    else:
        fields(t,'kind low high')
        require(t['kind']=='pointwise',"Unknown timing model")
        timing=limits([t['low'],t['high']])
    o=terms['observer']
    require(o in ('instruction_only','instruction_and_selected_report','instruction_and_score',
                  'all_reports_and_instruction','instruction_and_supplier','instruction_and_audit'),"Unknown observer")
    ceiling=rat(terms['max_factor'],4096)
    require(ceiling>=1,"Ceiling below one")
    return dict(m=m,groups=groups,schedule=s,ticks=tuple(F(t,4) for t in tick),timing=timing,
                h=rat(terms['per_request'],4096),v=rat(terms['per_call'],4096),ceiling=ceiling,observer=o,fidelity=f)

def allocation(p):
    q=(1+3*p['m'])/5
    a=sum(F(k,2560)*comb(4,j)*q**j*(1-q)**(4-j)
          for j,k in enumerate([781,499,376,304,256]))
    b=a/4
    if p['schedule']=='blocks':b+=(F(1,10)-F(781,10240))*(1-q)**4
    c=q*a+(1-q)*b
    require(0<c<=F(1,10) and (p['schedule']=='expected' or c==F(1,10)),"Capacity")
    return q,a,b,c

def cells(p,lp,weights,radius=None):
    """Build a simultaneous nonnegative table for each group. Variables are weighted."""
    rows=[]
    m=p['m']
    for i,(w,group) in enumerate(zip(weights,p['groups'])):
        e,ws,wt,st,(r,u)=group
        x,y,g,t=lp.var[4*i:4*i+4]
        prefix='g'+str(i+1)+'.'
        # Order W,S,T as binary digits, W most significant.
        cell=[(1-e-2*m)*w+x+y+g-t, m*w-y-g+t, m*w-x-g+t,g-t,
              e*w-x-y+t, y-t,x-t,t]
        for j,k in enumerate(cell):lp.le(0,k,prefix+format(j,'03b'))
        for v,name,interval in ((x,'ws',ws),(y,'wt',wt),(g,'st',st)):
            lo,hi=interval
            lp.le(lo*w,v,prefix+name+'-lo')
            lp.le(v,hi*w,prefix+name+'-hi')
            if radius is not None and name!='st':
                lp.le(v-e*m*w,radius*w,prefix+name+'-plus')
                lp.le(e*m*w-v,radius*w,prefix+name+'-minus')
        lp.le(r*e*g,t,prefix+'ratio-lo')
        if u is not None:lp.le(t,u*e*g,prefix+'ratio-hi')
        rows.append(cell)
    return rows

def measures(p,row):
    m=p['m']
    q,a,b,c=allocation(p)
    # Conditional focal masses of primary and alternative failure.
    P=sum(row[2:])
    Q=row[1]+sum(row[3:])
    # Failure and positive report, failure and negative report.
    one=(P+3*m)/5
    zero=P-one
    t0,t1=p['ticks']
    loss=(1-q)*t0**2+q*t1**2+(1-2*t0)*zero+(1-2*t1)*one
    uncalled=(1-b)*zero+(1-a)*one
    C=F(4,5)*a*row[2]
    H=a*row[1]/5
    if len(p['timing'])==1:
        residual=C-p['timing'][0]*c
        gain=residual-H
    else:
        l,u=p['timing']
        residual=None
        gain=l*C-u*H
    fees=F(1,250)+p['h']+p['v']*c
    margins=dict(loss=F(1,5)-loss,uncalled=(1-c)/5-uncalled,overall=F(1,5)-P+gain,
                 primary=gain-fees-c/50,alternative=gain+Q-P-fees,gross=gain)
    return margins,residual,dict(primary_failure=P,alternative_failure=Q,useful=C,harmful=H)

def mix(rows,share):
    return [(1-share)*x+share*y for x,y in zip(*rows)]
def witness(rows,weights,x):
    def val(v):return v.at(x) if hasattr(v,'at') else v
    return [[val(c)/val(w) for c in row] for row,w in zip(rows,weights)]

def worst(p,name,proof=None):
    """Allow the group share and the completion to vary jointly."""
    clipped=len(p['timing'])==1 and name not in ('loss','uncalled')
    lp=Program(10 if clipped else 9)
    s=lp.var[8]
    weights=(1-s,s)
    lp.le(SHARES[0],s,'share-lo')
    lp.le(s,SHARES[1],'share-hi')
    rows=cells(p,lp,weights)
    row=[a+b for a,b in zip(*rows)]
    margins,residual,aux=measures(p,row)
    objective=margins[name]
    if clipped:
        z=lp.var[9]
        lp.le(residual,z,'effective-correction')
        objective=objective-residual+z
    sol=lp.maximize(-objective,proof)
    require(sol is not None,"Incompatible evidence. No joint table exists")
    value,x,cert=sol
    return dict(margin=-value,share=x[8],tables=witness(rows,weights,x),
                masses={k:v.at(x) for k,v in aux.items()},proof=cert)

def best(p,loss_only=False,proof=None):
    """Same pair of conditional laws at both share endpoints, one common slack."""
    lp=Program(9)
    rows=cells(p,lp,(F(1),F(1)))
    z=lp.var[8]-(4+p['h']+p['v'])
    for j,s in enumerate(SHARES):
        margins,_,_=measures(p,mix(rows,s))
        lp.le(z if loss_only else 0,margins['loss'],str(j)+'.loss')
        if not loss_only:
            for k in STRICT:lp.le(z,margins[k],str(j)+'.'+k)
    solution=lp.maximize(z,proof)
    require(solution is not None,"Infeasible completion test")
    value,x,cert=solution
    return dict(margin=value,tables=witness(rows,(F(1),F(1)),x),proof=cert)

@lru_cache(maxsize=128)
def _privacy(schedule,m,timing,o):
    if o=='instruction_and_supplier':
        if len(timing)==1:return recipient.pooled_profile(schedule,m,timing[0])
        return recipient.profile(schedule,*timing)
    if o=='instruction_only':
        result=recipient.profile(schedule,F(),F())
        w=result['witness']
        return dict(factor=result['factor'],witness={**{k:v for k,v in w.items() if not k.endswith('_timely')},
                    'event':w['event'].replace('_retention','')})
    if o=='all_reports_and_instruction':
        n=5 if schedule=='expected' else 10
        return dict(factor='4',witness=dict(left=[1]+[0]*(n-1),right=[0]*n,
            left_probability='4/5',right_probability='1/5',event='first_report_is_one'))
    d=recipient.profile(schedule,F(1),F(1))
    event=d['witness']['event'].replace('substitution','one').replace('retention','zero')
    if o=='instruction_and_score':event=event.replace('call_1_', 'call_1_score_for_report_')
    return dict(factor=d['factor'],witness={**{k:v for k,v in d['witness'].items() if not k.endswith('_timely')},'event':event})

def privacy(p):
    if p['observer']=='instruction_and_audit':
        from .audit import compute
        return show(compute(p,allocation(p)[3]))
    return json.loads(encode(_privacy(p['schedule'],p['m'],p['timing'],p['observer'])))

def calculate(case,terms,proofs=None):
    p=parse(case,terms)
    def proof(*path):
        if proofs is None:return None
        d=proofs
        for k in path+('proof',):
            require(type(d) is dict and k in d,"Missing proof")
            d=d[k]
        require(type(d) is dict,"Missing linear witness")
        return d
    q,A,B,c=allocation(p)
    risks={k:worst(p,k,proof('minima',k)) for k in NAMES}
    loss=best(p,True,proof('best_loss'))
    possible=best(p,False,proof('joint_slack')) if loss['margin']>=0 else None
    passes=risks['loss']['margin']>=0 and all(risks[k]['margin']>0 for k in STRICT)
    exists=possible is not None and possible['margin']>0
    require(not passes or exists,"Inconsistent quantifiers")
    risk='all' if passes else 'some' if exists else 'none'
    observed=privacy(p)
    allowed=observed['factor']!='infinity' and F(observed['factor'])<=p['ceiling']
    status='excluded' if not allowed else {'all':'supported','some':'unresolved','none':'excluded'}[risk]
    record=show(dict(format=SCHEMA,case_sha256=key(case),terms_sha256=key(terms),terms=terms,
             allocation=dict(positive_report=q,call_if_positive=A,call_if_negative=B,call_rate=c),
             costs=dict(fixed_request='1/250',additional_primary_per_call='1/50',
                        extra_per_request=p['h'],extra_per_call=p['v'],units='failure per request'),
             minima=risks,best_loss=loss,joint_slack=possible,qualifying=risk,
             disclosure=observed,privacy_met=allowed,status=status,robust_supported=(status=='supported'),
             scope='One fixed assignment change and one decision. No text, evidence or repeated-use privacy.',
             **FLAGS))
    for part in [*record['minima'].values(),record['best_loss'],record['joint_slack']]:
        if part is not None:
            proof=part['proof']
            require(all(len(v)<=4096 for v in proof['primal']+list(proof['dual'].values())),'Witness exceeds replay precision limit')
    record['record_sha256']=key(record)
    return record

def verify(case,terms,record):
    require(type(record) is dict and record.get('case_sha256')==key(case) and
            record.get('terms_sha256')==key(terms),"Request or terms changed")
    out=calculate(case,terms,proofs=record)
    require(encode(out)==encode(record),"Certificate differs from its verified implications")
    return dict(verified=True,status=out['status'],robust_supported=out['robust_supported'],record_sha256=out['record_sha256'],
                qualifying=out['qualifying'],privacy_met=out['privacy_met'],factor=out['disclosure']['factor'],**FLAGS)

def load(path):
    def distinct(pairs):
        require(len(pairs)==len(dict(pairs)),"Duplicate JSON field")
        return dict(pairs)
    def reject(v):raise ValueError("No decimals or special values")
    with Path(path).open('rb') as f:raw=f.read(1048577)
    require(len(raw)<=1048576,"Input exceeds 1 MiB")
    return json.loads(raw.decode('utf-8'),object_pairs_hook=distinct,parse_float=reject,parse_constant=reject)
