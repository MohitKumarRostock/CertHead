"""Finite, training-selected design with one reusable assessment count event.

The design scope is binary Brier loss on a fixed set. The v0.4 API remains
available for population, regression, finite-pool and fixed-sample guarantees.
"""
from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path

from . import statistics as st
from .assurance import Requirements
from .bounds import log_bracket, release_radius
from .contract import Contract
from .core import (Client, Server, _loss_info, reconstruct, _client_config, _server_config, _digest, _dump, _read,
                   _read_json, _stats_check, canonical, verify)
from .design_math import CountSet, _assignment, count_descriptions, envelope, train_all
from .ledger import PrivacyLedger
from .optimizer import books
from .tree import PublicTree

VERSION='certhead-design-1'
MAX_DESCRIPTIONS=600000


def _label(v):
    if not isinstance(v,str) or not v.strip() or len(v)>300:
        raise ValueError('Expected a short public label')
    return v


def _enough(ratio,limit):
    if isinstance(limit,str):
        return ratio<=F(limit[4:-1])
    return log_bracket(ratio)[1]<=limit


def _spec(encoder_id,name,central,confidence,requirements):
    return Contract(encoder_id=encoder_id,task=name,mode='probability',
        train_epsilon=central,assessment_epsilon=central,input_epsilon=0,
        risk_limit=requirements.risk,confidence=confidence,layout='leaves',
        mechanism='geometric',max_leaves=1,max_outputs=1)


def _width(cells,central,confidence):
    p=st.parameters(cells,1,F(central),True,'leaves','geometric')
    t=release_radius(p,1-F(confidence))
    beta=F(p['beta'])
    # An exact equality at t-1 can be hidden by outward log enclosures.
    while t>0 and 2*p['coordinates']*beta**t <= (1-F(confidence))*(1+beta):
        t-=1
    return t


def _budget_table(cells,options,confidence,limit):
    if not F(1,2)<=confidence<=F('0.999999') or confidence.denominator>10**16:
        raise ValueError('Invalid confidence level')
    choices=sorted(set(F(str(b)) for b in options))
    if not choices or len(choices)>100 or any(x<F(1,100) or x>20 or x.denominator>10**16 for x in choices):
        raise ValueError('Invalid central budget menu')
    table=[dict(epsilon=str(b),radius=_width(cells,b,confidence),eligible=b<=limit) for b in choices]
    ok=[v for v in table if v['eligible']]
    if not ok:
        raise ValueError('No central budget fits the policy. No private access.')
    best=min(ok,key=lambda v:(v['radius'],F(v['epsilon'])))
    return table,best['epsilon']


def bit_partition(thresholds, names=None):
    """One public binary test per feature, expanding all ordered subset trees."""
    thresholds=tuple(float(v) for v in thresholds)
    n=len(thresholds)
    if not 1<=n<=3:
        raise ValueError('Choose one to three thresholds')
    names=tuple(names) if names is not None else tuple('Feature '+str(j+1) for j in range(n))
    if len(names)!=n or len(set(names))!=n:
        raise ValueError('Supply one distinct label per feature')
    tree=PublicTree(n,tuple((j,x) for j,x in enumerate(thresholds) for _ in range(2**j)))
    summaries={}
    for length in range(1,n+1):
        for axes in permutations(range(n),length):
            groups=[[] for _ in range(2**length)]
            for atom in range(tree.leaves):
                cell=0
                for j in axes:
                    cell=2*cell+((atom>>(n-j-1))&1)
                groups[cell].append(atom)
            name=' → '.join(_label(names[j]) for j in axes)
            if name in summaries:
                raise ValueError('Ambiguous partition label')
            summaries[name]=groups
    return tree,summaries


def _family(i,summary,groups,cap,grid,outputs,ratio,catalog,cells):
    order=[v for g in groups for v in g]
    m=len(groups)
    if (not m or m&(m-1) or not all(groups) or not all(type(j) is int for j in order)
            or sorted(order)!=list(range(cells))):
        raise ValueError('Every summary must partition the atomic cells exactly once')
    if any(type(x) is not int for x in (cap,grid,outputs)) or not (1<=cap<=min(8,m)
            and 1<=grid<=1000 and 1<=outputs<=8):
        raise ValueError('Invalid tree cap, grid or output count')
    r=F(str(ratio))
    if not 1<=r<=10**8 or r.denominator>10**16:
        raise ValueError('Invalid response ratio')
    if catalog is not None:
        catalog=[list(b) for b in books(grid,outputs,catalog)]
    else:
        from math import comb
        if comb(grid+outputs+1,outputs)-1>MAX_DESCRIPTIONS:
            raise ValueError('Catalog exceeds the exact search limit')
    return dict(id=_label(i),summary=_label(summary),groups=[list(g) for g in groups],
                cap=cap,grid=grid,outputs=outputs,ratio=str(r),catalog=catalog)


def family_menu(tree,summaries,*,caps=(2,3,4),grids=(5,10),ratios=(1,3,5,7),
                outputs=2,catalogs=()):
    """Cartesian search over ordered partitions, pruning caps, books and channels.

    catalogs is a sequence of (denominator, list of permitted tick sequences).
    A grid in grids always denotes a complete, unrestricted catalog.
    """
    menus=[(q,None) for q in grids]+list(catalogs)
    limits=sorted(set(caps))
    rs=sorted(set(F(str(r)) for r in ratios))
    out=[]
    for label,groups in summaries.items():
        for cap in limits:
            if cap>len(groups):
                continue
            for q,cat in menus:
                for ratio in rs:
                    out.append(_family(f'D{len(out)+1:03}',label,groups,cap,q,outputs,
                                       ratio,cat,tree.leaves))
    return out


def _validate(tree,menu,req):
    if tree.leaves>16 or not 1<=len(menu)<=1024:
        raise ValueError('Use 1–16 atomic cells and 1–1024 families')
    ids=set()
    total=0
    for f in menu:
        expected=_family(f['id'],f['summary'],f['groups'],f['cap'],f['grid'],
                         f['outputs'],f['ratio'],f['catalog'],tree.leaves)
        if canonical(expected)!=canonical(f) or f['id'] in ids:
            raise ValueError('Noncanonical or duplicate family')
        ids.add(f['id'])
        if not _enough(F(f['ratio']),req.local):
            raise ValueError('Response ratio exceeds the local privacy limit')
        total+=count_descriptions(f)
        if total>MAX_DESCRIPTIONS:
            raise ValueError('Reduce the menu for an exact search. No private access.')
    return total


def _status(low,high,limit):
    return 'CERTIFIED' if F(high)<=limit else 'REJECTED' if F(low)>limit else 'INCONCLUSIVE'


def _model(e,chosen,head):
    # Flatten each selected ordered summary tree into the one local atomic routing tree.
    actions=_assignment(chosen['groups'],head['segments'])
    return dict(encoder_id=e['encoder_id'],mode='probability',tree=e['tree'],ratio=chosen['ratio'],
                ticks=head['ticks'],grid=chosen['grid'],segments=[[j,j+1,i] for j,i in enumerate(actions)])


def _certificates(report):
    r=report
    common=dict(evidence_id=r['evidence_id'],model_id=r['model_id'],winner=r['winner'],
                scope='fixed_holdout',study=r['name'])
    def item(key,**fields):
        return dict(**common,check=r['checks'][key],limit=r['requirements'][key],**fields)
    return dict(
        risk=item('risk',metric='Expected Brier score',interval=r['risk'],
                  confidence=r['confidence'],radius=r['radius'],n=r['n_assessment'],paired_source=r.get('source_comparison')),
        optimality=item('excess',metric='Risk minus best in the entire eligible finite union',
                  interval=r['excess'],confidence=r['confidence'],best_risk=r['family'],
                  descriptions=r['description_count'],paired_witnesses=r['witnesses'],
                  unrestricted_cell_floor=r['floor']),
        training_privacy=item('central',guarantee='pure central DP',epsilon_upper=r['central'],
                  delta=0,adjacency='One replacement with role and sample sizes fixed',
                  noise='two-sided geometric',sensitivity=2,beta=str(F(2)/(2+F(r['central']))),
                  composition='Parallel across disjoint roles, postprocessing across all candidates',
                  incremental_epsilon=r['incremental_epsilon']),
        input_privacy=item('local',guarantee='pure local DP',likelihood_ratio_upper=r['local_ratio'],
                  epsilon_upper='log('+r['local_ratio']+')',delta=0,unit='One fresh local index',
                  assigned_probability=r['assigned_probability'],other_probability=r['other_probability']))


def _evaluate(e,selected=None):
    req=Requirements(**e['requirements'])
    tree=PublicTree.from_dict(e['tree'])
    tr,ass=e['training'],e['assessment']
    winner,fitted=selected if selected is not None else train_all(e['families'],tr)
    model=_model(e,winner,fitted[winner['id']]['model'])
    radius=_width(tree.leaves,e['central'],e['confidence'])
    box=CountSet(ass,radius)
    report=envelope(e['families'],fitted,winner,box)
    r=F(model['ratio'])
    k=len(model['ticks'])
    ratio=F(1) if len({v[2] for v in model['segments']})==1 else r
    checks=dict(risk=_status(*report['risk'],req.risk),excess=_status(*report['excess'],req.excess),
                central='CERTIFIED' if F(e['central'])<=req.central else 'REJECTED',
                local='CERTIFIED' if _enough(ratio,req.local) else 'REJECTED')
    if not box.feasible:
        checks['risk']=checks['excess']='INCONCLUSIVE'
    decision=('REJECTED' if 'REJECTED' in checks.values() else 'INCONCLUSIVE'
              if 'INCONCLUSIVE' in checks.values() else 'CERTIFIED')
    if not box.feasible:
        reason='EMPTY_CONFIDENCE_SET'
    elif F(report['floor'])>req.risk:
        reason='REPRESENTATION_INSUFFICIENT'
    elif F(report['family'][0])>req.risk:
        reason='NO_FEASIBLE_FAMILY_MEMBER'
    elif decision=='CERTIFIED':
        reason='ALL_LIMITS_MET'
    elif decision=='REJECTED':
        reason='SELECTED_MODEL_REJECTED'
    else:
        reason='INSUFFICIENT_PRECISION'
    report.update(**{k:e[k] for k in ('name','provenance','note','central','confidence','requirements',
                    'budgets','use','excluded_ratios')},radius=radius,local_ratio=str(ratio),
                    assigned_probability=str(r/(r+k-1)),other_probability=str(1/(r+k-1)) if k>1 else None,
                    decision=decision,reason=reason,checks=checks,model_id=_digest(model),evidence_id=_digest(e),
                    deployable=decision=='CERTIFIED' and e['use']=='operational',
                    n_train=tr['n'],n_assessment=ass['n'],cells=tree.leaves,
                    incremental_epsilon='0' if e['source'] else e['central'])
    if e['source']:
        prior=reconstruct(e['source'])
        def losses(item):
            return [v for mu,nu in _loss_info(item)[0] for v in (nu,1-2*mu+nu)]
        previous,current=losses(prior.model),losses(model)
        gap=[x-y for x,y in zip(current,previous)]
        report['source_comparison']=dict(source_model_id=prior.certificate['model_id'],
            previous_risk=list(map(str,box.interval(previous,1))),
            current_minus_previous=list(map(str,box.interval(gap,1))))
    return report,model


def _replay(e):
    fields={'format','name','provenance','note','central','confidence','requirements','training','assessment',
            'families','tree','encoder_id','source','use','budgets','excluded_ratios'}
    if set(e)!=fields or e['format']!=VERSION or e['use'] not in ('operational','evaluation'):
        raise ValueError('Unrecognized design evidence')
    for key in ('provenance','note','name','encoder_id'):
        _label(e[key])
    req=Requirements(**e['requirements'])
    tree=PublicTree.from_dict(e['tree'])
    spec=_spec(e['encoder_id'],e['name'],e['central'],e['confidence'],req)
    if (canonical(tree.to_dict())!=canonical(e['tree']) or req.to_dict()!=e['requirements']
            or str(spec.confidence)!=e['confidence']):
        raise ValueError('Noncanonical public contract')
    _validate(tree,e['families'],req)
    for r in e['excluded_ratios']:
        if _enough(F(r),req.local):
            raise ValueError('Invalid exclusion')
    _stats_check(e['training'],tree.leaves,spec,False)
    _stats_check(e['assessment'],tree.leaves,spec,True)
    if e['source'] is None:
        table,choice=_budget_table(tree.leaves,[x['epsilon'] for x in e['budgets']],spec.confidence,req.central)
        if choice!=e['central'] or table!=e['budgets']:
            raise ValueError('Central budget plan mismatch')
    else:
        old=reconstruct(e['source'])
        _match_source(e,old)
    return _evaluate(e)


def _match_source(e,bundle):
    s=bundle.release
    contract=Contract(**s['contract'])
    if (s['scope']!='fixed_holdout' or contract.mechanism!='geometric' or contract.layout!='leaves'
        or contract.mode!='probability' or contract.train_epsilon!=contract.assessment_epsilon
        or contract.encoder_id!=e['encoder_id'] or contract.confidence!=F(e['confidence'])
        or str(contract.train_epsilon)!=e['central'] or e['budgets'] or e['use']!='evaluation'
        or any(canonical(e[k])!=canonical(s[k]) for k in ('tree','training','assessment'))):
        raise ValueError('Incompatible or modified source release')


@dataclass(frozen=True)
class DesignResult:
    evidence: dict
    report: dict
    model: dict

    def certificates(self):
        return deepcopy(_certificates(self.report))

    def verify(self):
        r,m=_replay(self.evidence)
        if canonical((r,m))!=canonical((self.report,self.model)):
            raise ValueError('Design evidence, result or head changed')
        return r

    def _files(self):
        return dict(evidence=self.evidence,report=self.report,model=self.model,**self.certificates())

    def save(self,folder):
        self.verify()
        p=Path(folder)
        p.mkdir(parents=True,exist_ok=False)
        for name,value in self._files().items():
            _dump(p/(name+'.json'),value)
        return p

    def deploy(self,folder):
        if not self.verify()['deployable']:
            raise PermissionError('The approved operational policy is required')
        path=Path(folder)
        path.mkdir(parents=True,exist_ok=False)
        _dump(path/'client.json',_client_config(self.model))
        _dump(path/'server.json',_server_config(self.model))
        _dump(path/'decision.json',dict(decision='CERTIFIED',model_id=self.report['model_id'],
              evidence_id=self.report['evidence_id'],requirements=self.report['requirements']))
        return path

    def predictor(self,encoder,*,ledger,query_limit_ratio=None):
        if not self.verify()['deployable']:
            raise PermissionError('Prediction requires a certified operational design')
        if not callable(encoder) or getattr(encoder,'encoder_id',None)!=self.model['encoder_id']:
            raise ValueError('Expected the exact versioned local encoder')
        client=Client._create(_client_config(self.model),encoder,self.model['encoder_id'])
        server=Server._create(_server_config(self.model))
        books_db=ledger if isinstance(ledger,PrivacyLedger) else PrivacyLedger(ledger)
        charge=self.report['local_ratio']
        limit=charge if query_limit_ratio is None else query_limit_ratio
        def predict(x,*,subject='shared'):
            if getattr(encoder,'encoder_id',None)!=self.model['encoder_id']:
                raise ValueError('Encoder changed')
            books_db.reserve_query(subject,ratio=charge,limit=limit)
            return server.decode(client.privatize(x))
        return predict


def verify_design(folder,*,requirements=None,evidence_id=None):
    """Replay exact computations and optionally pin a trusted policy and evidence identity."""
    path=Path(folder)
    e=_read_json(path/'evidence.json')
    if evidence_id is not None and _digest(e)!=evidence_id:
        raise ValueError('Evidence identity mismatch')
    if requirements is not None:
        limits=requirements if isinstance(requirements,Requirements) else Requirements(**requirements)
        if limits.to_dict()!=e['requirements']:
            raise ValueError('Policy mismatch')
    result=DesignResult(e,*_replay(e))
    for name,obj in result._files().items():
        if canonical(_read_json(path/(name+'.json')))!=canonical(obj):
            raise ValueError('Changed design output: '+name)
    return result


class AutoDesigner:
    """Freeze one finite menu and privacy plan before accessing protected records."""
    def __init__(self,*,encoder_id,tree,families,requirements,name='Private binary design',
                 confidence='0.95',central_options=None,use='operational',
                 provenance='Independent training and fixed assessment roles.',
                 note='The bounds apply to this fixed set. Future performance requires new evidence.'):
        if use not in ('evaluation','operational') or not isinstance(tree,PublicTree):
            raise ValueError('Specify a public tree and evaluation or operational use')
        req=requirements if isinstance(requirements,Requirements) else Requirements(**requirements)
        options=(req.central,) if central_options is None else central_options
        table,choice=_budget_table(tree.leaves,options,F(str(confidence)),req.central)
        spec=_spec(encoder_id,name,choice,confidence,req)
        eligible=[]
        excluded=set()
        for f in families:
            if _enough(F(f['ratio']),req.local):
                eligible.append(deepcopy(f))
            else:
                excluded.add(f['ratio'])
        size=_validate(tree,eligible,req)
        self._config=dict(format=VERSION,name=_label(name),encoder_id=_label(encoder_id),
                tree=tree.to_dict(),confidence=str(spec.confidence),requirements=req.to_dict(),
                provenance=_label(provenance),note=_label(note),families=eligible,central=choice,
                budgets=table,excluded_ratios=sorted(excluded,key=F),use=use,source=None)
        self._id=_digest(self._config)
        self._size=size

    def _snapshot(self):
        if _digest(self._config)!=self._id:
            raise ValueError('Changed public design')
        return deepcopy(self._config)

    def plan(self):
        e=self._snapshot()
        return dict(design_id=self._id,central=e['central'],budgets=e['budgets'],
                    families=len(e['families']),descriptions=self._size,excluded_ratios=e['excluded_ratios'])

    def fit(self,training,assessment,*,encoder,ledger,cohort='shared',central_limit=None):
        e=self._snapshot()
        if not callable(encoder) or getattr(encoder,'encoder_id',None)!=e['encoder_id']:
            raise ValueError('Use the specified, versioned encoder')
        tree=PublicTree.from_dict(e['tree'])
        req=Requirements(**e['requirements'])
        spec=_spec(e['encoder_id'],e['name'],e['central'],e['confidence'],req)
        db=ledger if isinstance(ledger,PrivacyLedger) else PrivacyLedger(ledger)
        db.reserve_training(cohort,train_epsilon=spec.train_epsilon,
                assessment_epsilon=spec.assessment_epsilon,limit=req.central if central_limit is None else central_limit)
        seen=set()
        def release(rows,test):
            return st.release(_read(rows,encoder,tree,spec,seen),leaves=tree.leaves,Q=1,
                  budget=spec.train_epsilon,assessment=test,layout='leaves',mechanism='geometric')
        e['training']=release(training,False)
        locked=train_all(e['families'],e['training'])
        e['assessment']=release(assessment,True)
        if getattr(encoder,'encoder_id',None)!=e['encoder_id']:
            raise ValueError('Encoder version changed during processing')
        return DesignResult(e,*_evaluate(e,locked))

    def reuse(self,folder):
        """Postprocess an existing v0.4 fixed-holdout bundle without touching any raw row."""
        old=verify(folder)
        e=self._snapshot()
        s=old.release
        e.update(training=s['training'],assessment=s['assessment'],source=s,budgets=[],
                 central=old.certificate['joint_epsilon'],use='evaluation')
        _match_source(e,old)
        return DesignResult(e,*_evaluate(e))
