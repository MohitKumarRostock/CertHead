"""Public refinement of a frozen encoder, with protected fit and fixed-set audit."""
from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

from .adapters import IdentityEncoder
from .assurance import Requirements
from .core import _assigned, _digest, _dump, _read_json, canonical
from .design import AutoDesigner, DesignResult, _family, verify_design
from .design_math import CountSet, _better, _costs, coefficients
from .optimizer import books
from .privacy import rr_ratio
from .tree import PublicTree, _vector, _midpoint

FORMAT='certhead-refinement-1'


def _impurity(pair):
    a,b=pair
    return F(a*b,a+b) if a+b else F(0)


def _select(rows,names,depth):
    """Greedy public cuts, one per axis. The first feature is a declared baseline."""
    n=len(rows)
    side=max(1,(3*n+99)//100)
    cells=[0]*n
    signals=[]
    remaining=list(range(len(names)))
    for level in range(min(depth,len(names))):
        top=None
        for axis in ([0] if level==0 else remaining):
            values=sorted((x[axis],c,y) for c,(_,x,y) in zip(cells,rows))
            left=[[0,0] for _ in range(1<<level)]
            right=deepcopy(left)
            for _,c,y in values:
                right[c][y]+=1
            cost=sum(map(_impurity,right))
            for i,(v,c,y) in enumerate(values[:-1],1):
                a,b=left[c],right[c]
                cost-=_impurity(a)+_impurity(b)
                a[y]+=1
                b[y]-=1
                cost+=_impurity(a)+_impurity(b)
                nxt=values[i][0]
                if v<nxt and side<=i<=n-side:
                    key=(cost,abs(n-2*i),axis,_midpoint(v,nxt))
                    if top is None or key<top:
                        top=key
        if top is None:
            if not signals:
                raise ValueError('First public feature needs a split with at least 3% on each side')
            break
        cost,_,axis,cut=top
        signals.append(dict(axis=axis,name=names[axis],threshold=cut,public_loss=str(cost/n)))
        cells=[2*c+int(x[axis]>cut) for c,(_,x,_) in zip(cells,rows)]
        remaining.remove(axis)
    return signals


def _public(public,features,max_bits):
    names=list(features)
    if (not names or type(max_bits) is not int or not 1<=max_bits<=3 or
            any(not isinstance(x,str) or not x.strip() or len(x)>90 for x in names)
            or len(set(names))!=len(names)):
        raise ValueError('Use distinct feature names and a maximum of one to three signals')
    rows=[]
    keys=set()
    for k,x,y in public:
        v=_vector(x)
        if len(v)!=len(names) or y not in (0,1) or not isinstance(k,str) or not k.strip() or k in keys:
            raise ValueError('Expected distinct public IDs, matching width and binary targets')
        rows.append((k,v,int(y)))
        keys.add(k)
    if len(rows)<2:
        raise ValueError('Need public design examples')
    return dict(format=FORMAT,screened=len(names),features=names,n_public=len(rows),
        max_bits=max_bits,public_digest=_digest(sorted(rows)),signals=_select(rows,names,max_bits)),keys


def _subsets(n):
    return [list(s) for size in range(n+1) for s in combinations(range(n),size)]


def _design(p,requirements):
    s=p['signals']
    n=len(s)
    if not 1<=n<=p['max_bits']<=3 or p['screened']!=len(p['features']) or p['format']!=FORMAT:
        raise ValueError('Invalid refinement plan')
    if (s[0]['axis']!=0 or len(set(x['axis'] for x in s))!=n or
            any(x['name']!=p['features'][x['axis']] for x in s)):
        raise ValueError('Invalid signal description')
    tree=PublicTree(p['screened'],tuple((x['axis'],x['threshold']) for j,x in enumerate(s)
                                        for _ in range(2**j)))
    local=requirements.local
    r=F(local[4:-1]) if isinstance(local,str) else rr_ratio(min(F(2),local))
    r=min(F(369,50),r)
    menu=[]
    for i,bits in enumerate(_subsets(n)):
        groups=[[] for _ in range(1<<len(bits))]
        for atom in range(1<<n):
            key=0
            for j in bits:
                key=2*key+((atom>>(n-1-j))&1)
            groups[key].append(atom)
        label=' + '.join(s[j]['name'] for j in bits) or 'Constant'
        menu.append(_family(f'S{i}',label,groups,len(groups),10,2,r,None,tree.leaves))
    return tree,menu


class RepresentationRefiner:
    """Prepare only from public, versioned embeddings. All feature names are public."""
    def __init__(self,public,*,features,encoder_id,requirements,name='Refined binary head',
                 max_bits=3,confidence='0.95',use='evaluation',
                 provenance='Public thresholds and disjoint protected roles.',
                 note='Fixed assessment set. No extrapolation to future inputs.'):
        req=requirements if isinstance(requirements,Requirements) else Requirements(**requirements)
        p,self._keys=_public(public,features,max_bits)
        tree,menu=_design(p,req)
        self._designer=AutoDesigner(encoder_id=encoder_id,name=name,tree=tree,families=menu,
            requirements=req,confidence=confidence,use=use,provenance=provenance,note=note)
        self._plan=dict(**p,encoder_id=encoder_id,design=self._designer.plan())
        self._id=_digest(self._plan)

    def plan(self):
        if _digest(self._plan)!=self._id or self._designer.plan()!=self._plan['design']:
            raise ValueError('Changed public refinement plan')
        return deepcopy(self._plan)

    def fit(self,training,assessment,*,ledger,cohort='shared',encoder=None,central_limit=None):
        plan=self.plan()
        def fresh(rows):
            for k,x,y in rows:
                if k in self._keys:
                    raise ValueError('Public ID reused in a protected role')
                yield k,x,y
        if encoder is None:
            encoder=IdentityEncoder(plan['encoder_id'])
        result=self._designer.fit(fresh(training),fresh(assessment),encoder=encoder,ledger=ledger,
                                  cohort=cohort,central_limit=central_limit)
        return _result(plan,result)


def _paired(f,box,anchor):
    """Best in a subset minus locked head. Full-depth assignments cover every pruning."""
    a,ad=anchor
    best=[None,None]
    cells=len(f['groups'])
    owner=[None]*(len(a)//2)
    for i,group in enumerate(f['groups']):
        for j in group:
            owner[j]=i
    for ticks in books(f['grid'],f['outputs'],f['catalog']):
        rows,d=_costs(ticks,f['grid'],F(f['ratio']))
        for assignment in product(rows,repeat=cells):
            v=(z for i in owner for z in assignment[i])
            diff=tuple(x*ad-y*d for x,y in zip(v,a))
            for side,value in enumerate(box.extrema(diff)):
                if _better(value,ad*d,best[side],True):
                    best[side]=(value,ad*d)
    return [F(x,y*box.n) for x,y in best]


def minimum_false_alarm(recall,ratio):
    """Necessary false-alarm rate given recall and the pure LDP likelihood ratio."""
    u,r=F(str(recall)),F(str(ratio))
    if not 0<=u<=1 or r<1:
        raise ValueError('Use a recall in [0,1] and a likelihood ratio of at least one')
    return max(u/r,1-r*(1-u))


def _alternative(model,box):
    scores={F(t,model['grid']) for t in model['ticks']}
    if len(scores)==2 and (max(scores)<F(1,2) or min(scores)>=F(1,2)):
        return _operating(model,box,max(scores))
    return None


def _operating(model,box,threshold=F(1,2)):
    """Expected flag rates. Conditional rates enclose a larger box without the fixed sum."""
    t=model['ticks']
    flags=[F(v,model['grid'])>=threshold for v in t]
    r=F(model['ratio'])
    p=[(sum(flags)+(r-1)*flags[i])/(r+len(t)-1) for i in _assigned(model)]
    def rate(y):
        c=box.lo[y::2]
        if not sum(c):
            return None
        choices=[(a,a+b) for a,b in zip(c,box.room[y::2])]
        ratios=[sum(a*b for a,b in zip(p,w))/sum(w) for w in product(*choices)]
        return [str(min(ratios)),str(max(ratios))]
    return dict(threshold=str(threshold),recall=rate(1),false_alarm=rate(0),
                flagged=list(map(str,box.interval([x for v in p for x in (v,v)],1))))


def _extend(plan,base):
    r=deepcopy(base.report)
    e=base.evidence
    req=Requirements(**e['requirements'])
    tree,menu=_design(plan,req)
    config={k:v for k,v in e.items() if k not in ('training','assessment')}
    expected=dict(design_id=_digest(config),central=e['central'],budgets=e['budgets'],
                  families=len(menu),descriptions=r['description_count'],excluded_ratios=[])
    if (plan['encoder_id']!=e['encoder_id'] or plan['design']!=expected or
            canonical(tree.to_dict())!=canonical(e['tree']) or canonical(menu)!=canonical(e['families'])):
        raise ValueError('Public plan differs from the certified design')
    box=CountSet(e['assessment'],r['radius'])
    candidates=r['candidates']
    locked=next(f for f in candidates if f['id']==r['winner'])
    a,ad=coefficients(locked,locked['model'])
    b,bd=coefficients(candidates[1],candidates[1]['model'])
    gain=box.interval([x*ad-y*bd for x,y in zip(b,a)],ad*bd)
    d=tree.depth
    z=_assigned(base.model)
    used=[j for j in range(d) if F(r['local_ratio'])>1 and
          any(v!=z[i^(1<<(d-1-j))] for i,v in enumerate(z))]
    lower,upper=map(F,r['family'])
    elo,ehi=map(F,r['excess'])
    for bits,f in zip(_subsets(d),candidates):
        pairs=[[sum(box.lo[2*j+y] for j in group) for y in (0,1)] for group in f['groups']]
        floor=sum(map(_impurity,pairs))/box.n
        lo,hi=map(F,f['family'])
        left,right=_paired(f,box,(a,ad))
        low=max(F(0),lo-upper,left+elo)
        high=min(hi-lower,right+ehi)
        if set(used).issubset(bits):
            high=min(high,ehi)
        if len(bits)==d:
            high=F(0)
        if not 0<=low<=high:
            raise ArithmeticError('Inconsistent paired bounds')
        state='UNRESOLVED'
        if box.feasible:
            if max(lo,floor)>req.risk or low>req.excess:
                state='RULED_OUT'
            elif hi<=req.risk and high<=req.excess:
                state='FEASIBLE'
        f.update(bits=bits,floor=str(floor),margin=[str(left),str(right)],
                 regret=[str(low),str(high)],status=state)
    if [min(F(c['margin'][j]) for c in candidates) for j in (0,1)]!=[-ehi,-elo]:
        raise ArithmeticError('Union comparison failed')
    possible=[f['bits'] for f in candidates if f['status']!='RULED_OUT']
    feasible=[f['bits'] for f in candidates if f['status']=='FEASIBLE']
    bounds=[min(map(len,g),default=None) for g in (possible,feasible)]
    required=[j for j in range(d) if feasible and all(j in bits for bits in possible)]
    if not box.feasible:
        conclusion='The confidence set is empty. No subset decision is available.'
    elif not possible:
        conclusion='No tested subset can meet both performance limits.'
    elif not feasible:
        conclusion='No subset has been shown to meet both limits. More evidence is needed.'
    elif bounds[0]==bounds[1]:
        conclusion=f'The minimum number of tested signals needed is {bounds[0]}.'
    else:
        conclusion=f'The minimum lies between {bounds[0]} and {bounds[1]} tested signals.'
    r['refinement']=dict(plan_id=_digest(plan),signals=deepcopy(plan['signals']),screened=plan['screened'],
        n_public=plan['n_public'],baseline=candidates[1]['id'],gain=list(map(str,gain)),
        min_bits=bounds,required=required,used=used,conclusion=conclusion,
        operating=_operating(base.model,box),alternative=_alternative(base.model,box))
    return r


@dataclass(frozen=True)
class RefinementResult:
    plan: dict
    base: DesignResult
    report: dict

    @property
    def model(self):
        return self.base.model

    def certificates(self):
        return self.base.certificates()

    def verify(self):
        self.base.verify()
        checked=_extend(self.plan,self.base)
        if canonical(checked)!=canonical(self.report):
            raise ValueError('Refinement report changed')
        return checked

    def _files(self):
        return {'base/'+key:v for key,v in self.base._files().items()} | dict(plan=self.plan,report=self.report)

    def save(self,folder):
        self.verify()
        path=Path(folder)
        path.mkdir(parents=True,exist_ok=False)
        (path/'base').mkdir()
        for key,value in self._files().items():
            _dump(path/(key+'.json'),value)
        return path

    def deploy(self,folder):
        self.verify()
        return self.base.deploy(folder)

    def predictor(self,encoder,**options):
        self.verify()
        return self.base.predictor(encoder,**options)


def _result(plan,base):
    return RefinementResult(plan,base,_extend(plan,base))


def verify_refinement(folder,*,requirements=None,evidence_id=None,plan_id=None,public=None):
    """Replay every file. Public examples optionally reproduce the entire search for cuts."""
    path=Path(folder)
    p=_read_json(path/'plan.json')
    if plan_id is not None and _digest(p)!=plan_id:
        raise ValueError('Plan identity mismatch')
    if public is not None:
        supplied,_=_public(public,p['features'],p['max_bits'])
        if any(canonical(p[k])!=canonical(v) for k,v in supplied.items()):
            raise ValueError('Public design examples or selection changed')
    base=verify_design(path/'base',requirements=requirements,evidence_id=evidence_id)
    result=_result(p,base)
    if canonical(result.report)!=canonical(_read_json(path/'report.json')):
        raise ValueError('Saved refinement changed')
    return result
