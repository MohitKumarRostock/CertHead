"""Public design tournament followed by one private binary receiver trial."""
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

from .core import _digest, _read_json, _label
from .industrial import _string, _verify_encoder, _write, _checked
from .ledger import PrivacyLedger
from .lifecycle import _schema, _claim
from .receiver import CertHead, _contract, verify_receiver, EXAMPLE
from .receiver_math import fit_receiver
from .tree import PublicTree, _vector, _midpoint
from .score15 import VIEWS, folds, crossfit, fit_component, RefinedEncoder
from .diagnose15 import diagnose

# Upper-tail targets among public positives. These are design heuristics.
CUTS = {
    'wide': (55,70,78,82,86,90,95),
    'focused': (74,77,80,83,86,89,92),
    'compact': (78,84,90),
}


def _roster(keys):
    return _digest([_string(s) for s in keys])


def _partition(scores,y,targets):
    order=sorted(range(len(y)),key=scores.__getitem__)
    total=int(sum(y))
    pos=total
    available=[]
    for t,i in enumerate(order[:-1],1):
        pos-=int(y[i])
        a,b=map(float,(scores[i],scores[order[t]]))
        if a<b:
            available.append((pos,t,_midpoint(a,b)))
    if len(available)<len(targets):
        raise ValueError('Too few distinct public scores for the proposed splits')
    cuts=[]
    for goal in targets:
        item=min(available,key=lambda r:(abs(100*r[0]-goal*total),-r[1]))
        cuts.append(item[2])
        available.remove(item)
    cuts.sort()
    splits=[]
    step=(len(cuts)+1)//2
    while step:
        splits.extend((0,cuts[i-1]) for i in range(step,len(cuts)+1,2*step))
        step//=2
    return PublicTree(1,splits)


def _candidate(view,layout,tree,pairs,n_test):
    """Fit a proxy head to the pooled public score histogram. No privacy claim."""
    neg,pos=map(sum,zip(*pairs))
    n=neg+pos
    if not (neg and pos and len(pairs)==tree.leaves==len(CUTS[layout])+1):
        raise ValueError('Bad public histogram')
    if any(len(row)!=2 or any(type(x) is not int or x<0 for x in row) for row in pairs):
        raise ValueError('Expected nonnegative reference counts')
    c=_contract(name='Public design',encoder_id='public',tree=tree,n_train=n,n_test=n_test,
                n_public=n,requirements=EXAMPLE,confidence='0.95',studies=1,provenance={})
    t=dict(n=n,T=None,pairs=pairs)
    head=fit_receiver(t,c)
    loss=F(head['training_loss_sum'])
    gap=loss-F(head['training_best_sum'])
    fp,tp=[sum(row[k] for i,row in enumerate(pairs) if head['mask']>>i&1) for k in (0,1)]
    q=F(50,419)
    recall=q+(1-2*q)*tp/pos
    alarm=q+(1-2*q)*fp/neg
    margin=min(EXAMPLE.risk-loss/n,(EXAMPLE.excess-gap/n)/2,
               (recall-EXAMPLE.recall)*pos/n,(EXAMPLE.false_alarm-alarm)*neg/n)
    _checked(str(margin),str(F(head['training_slack'])/n),'public training objective')
    return dict(name=view+' / '+layout,view=view,layout=layout,risk=str(loss/n),
                excess=str(gap/n),recall=str(recall),false_alarm=str(alarm),margin=str(margin),
                pairs=pairs,tree=tree.to_dict(),model=head)


def _rank(candidates):
    return min(candidates,key=lambda entry:(-F(entry['margin']),F(entry['risk'])))


def _select(scores,y,n_test):
    rows=[]
    for j,view in enumerate(VIEWS):
        values=scores[:,j].tolist()
        for layout,goals in CUTS.items():
            tree=_partition(values,y,goals)
            pairs=[[0,0] for _ in range(tree.leaves)]
            for v,target in zip(values,y):
                pairs[tree.route((v,))][int(target)]+=1
            rows.append(_candidate(view,layout,tree,pairs,n_test))
    return dict(candidates=rows,winner=_rank(rows)['name'],folds=5,certified=False,
                criterion='Maximize pooled minimum public slack, then minimize risk, then menu order')


def _verify_menu(selection,n,n_test):
    menu=selection['candidates']
    _checked([(r['view'],r['layout']) for r in menu],[(v,k) for v in VIEWS for k in CUTS],
             'complete design menu')
    for r in menu:
        check=_candidate(r['view'],r['layout'],PublicTree.from_dict(r['tree']),r['pairs'],n_test)
        _checked(check,r,'pooled public candidate')
        _checked(sum(map(sum,r['pairs'])),n,'public support')
    _checked(len({tuple(map(sum,zip(*r['pairs']))) for r in menu}),1,'same public class support')
    _checked(selection['winner'],_rank(menu)['name'],'public winner')
    _checked(selection['certified'],False,'proxy is not a certificate')
    _checked(selection['folds'],5,'public cross-fitting')
    return _rank(menu)


def _design(encoder_id,keys,x,y,groups,*,n_train,n_test,name,reason,workers,cache=None):
    import numpy as np
    from threadpoolctl import threadpool_limits
    from importlib.metadata import version
    if reason not in ('REFINE_ROUTING','REFINE_PARTITION_OR_FEATURES','REVIEW_HEAD'):
        raise ValueError('Need a rejected source or a declared new refinement task')
    if len(set(keys))!=len(keys) or len(keys)!=len(x) or len(groups)!=len(keys):
        raise ValueError('Invalid public identities')
    if x.ndim!=2 or x.shape[1]<1 or not np.isfinite(x).all() or y.shape!=(len(x),) or set(y)!={0,1}:
        raise ValueError('Require public vectors with finite coordinates and both labels')
    if type(n_train) is not int or n_train<2 or type(n_test) is not int or n_test<2:
        raise ValueError('Invalid training or assessment size')
    group_index=folds(groups)
    pred=crossfit(x,y,groups,workers=workers) if cache is None else cache
    if pred.shape!=(len(y),len(VIEWS)) or not np.isfinite(pred).all():
        raise ValueError('Unexpected public scores')
    selected=_select(pred,y,n_test)
    best=_verify_menu(selected,len(y),n_test)
    view=best['view']
    with threadpool_limits(limits=1):
        components={k:fit_component(x,y,k) for k in VIEWS[view]}
    spec=dict(encoder_id=_string(encoder_id),dimension=int(x.shape[1]),view=view,components=components)
    info=dict(format='certhead-public-refinement-1.5',name=_string(name),diagnosis=reason,
              encoder_id=encoder_id,dimension=int(x.shape[1]),n_reference=len(keys),
              n_train=n_train,n_test=n_test,n_groups=len(set(groups)),reference_id=_roster(keys),
              group_id=_roster(groups),fold_sizes=np.bincount(group_index).tolist(),
              public_matrix_sha256=sha256(x.astype('<f8').tobytes()+y.astype('u1').tobytes()).hexdigest(),
              public_scores_sha256=sha256(pred.astype('<f8').tobytes()).hexdigest(),
              runtime={k:version(k) for k in ('numpy','scikit-learn','threadpoolctl','joblib')},
              selection=selected,scorer_id=_digest(spec))
    return info,spec


def design_refinement(encoder,reference,*,n_train,n_test,name,workers=1,
                      source=None,expected_id=None):
    """Rows of the callable public reference are (stable ID, acquisition group, input, label)."""
    import numpy as np
    pin=_string(encoder.encoder_id)
    reason='REFINE_PARTITION_OR_FEATURES'
    if source is not None:
        d=diagnose(source,expected_id=expected_id)
        reason=d['action']
        if d['status']!='REJECTED':
            raise ValueError('Source does not call for a redesign')
    elif expected_id is not None:
        raise ValueError('Missing source release')
    keys,groups,x,y=[],[],[],[]
    for key,group,raw,label in reference():
        _verify_encoder(encoder,pin)
        keys.append(_string(key))
        groups.append(_string(group))
        x.append(_vector(encoder(raw)))
        y.append(int(_label(label,'binary')))
    _verify_encoder(encoder,pin)
    plan,spec=_design(pin,keys,np.asarray(x,dtype=float),np.asarray(y),groups,n_train=n_train,
                  n_test=n_test,name=name,reason=reason,workers=workers)
    plan['parent_id']=expected_id
    return plan,spec


def design_id(plan,spec):
    _checked(_digest(spec),plan['scorer_id'],'scorer commitment')
    return _digest(plan)


def _contract_for(plan,spec):
    _checked(plan['format'],'certhead-public-refinement-1.5','version')
    if plan['diagnosis'] not in ('REFINE_ROUTING','REFINE_PARTITION_OR_FEATURES','REVIEW_HEAD'):
        raise ValueError('Refinement not indicated')
    winner=_verify_menu(plan['selection'],plan['n_reference'],plan['n_test'])
    for k,v in [('view',winner['view']),('dimension',plan['dimension']),('encoder_id',plan['encoder_id'])]:
        _checked(spec[k],v,'public scorer '+k)
    _checked(sorted(spec['components']),sorted(VIEWS[winner['view']]),'component set')
    return _contract(name=plan['name'],encoder_id='certhead15-'+plan['scorer_id'],
                     tree=PublicTree.from_dict(winner['tree']),n_train=plan['n_train'],
                     n_test=plan['n_test'],n_public=plan['n_reference'],requirements=EXAMPLE,
                     confidence='0.95',studies=1,provenance=dict(design_id=design_id(plan,spec)))


def verify_refinement(out,*,expected_id):
    """Replay the public ranking, fitted receiver, lock and assessment without any inputs."""
    root=Path(out)
    plan=_read_json(root/'plan.json')
    spec=_read_json(root/'scorer.json')
    c=_contract_for(plan,spec)
    r=verify_receiver(root/'receiver',expected_id=_string(expected_id))
    _checked(r.contract,c,'refinement contract')
    _checked(_read_json(root/'assessment_started.json'),dict(lock_id=r.lock['lock_id']),'pre-read marker')
    return r


def _store_spec(path,spec):
    import os
    from .core import canonical
    with path.open('x',encoding='utf8') as f:
        f.write(canonical(spec)+'\n')
        f.flush()
        os.fsync(f.fileno())


def run_refinement(encoder,plan,spec,training,assessment,*,reference_keys,train_keys,test_keys,
                   ledger,cohort,out,disjoint=False,expected_id,prior_keys=()):
    """Reserve once for two fixed disjoint roles. Recheck the model before opening the holdout."""
    if disjoint is not True or not isinstance(ledger,PrivacyLedger) or not all(map(callable,(training,assessment))):
        raise ValueError('Require a persistent ledger, disjoint roles and lazy row factories')
    plan,spec=deepcopy(plan),deepcopy(spec)
    pin=_string(expected_id)
    _checked(design_id(plan,spec),pin,'registered public design')
    c=_contract_for(plan,spec)
    wrapped=RefinedEncoder(encoder,spec)
    learner=CertHead(wrapped,PublicTree.from_dict(c['tree']),name=c['name'],n_train=c['n_train'],
                     n_test=c['n_test'],n_public=c['n_public'],provenance=c['provenance'])
    _checked(learner.contract(),c,'verified profile')
    if not learner.preflight()['allowed']:
        raise ValueError('Invalid policy')
    ref,tr,te=tuple(reference_keys),tuple(train_keys),tuple(test_keys)
    _checked(_roster(ref),plan['reference_id'],'fixed public references')
    for role,n in [(ref,c['n_public']),(tr,c['n_train']),(te,c['n_test'])]:
        if len(set(role))!=n or len(role)!=n:
            raise ValueError('Invalid roster size or duplicates')
    if len(set(ref+tr+te))!=len(ref)+len(tr)+len(te):
        raise ValueError('Overlapping roles')
    tag=_string(cohort)
    if ledger.balance('training',tag) is not None:
        raise ValueError('Previously registered cohort')
    root=Path(out)
    root.mkdir(exist_ok=False,parents=True)
    _write(root/'plan.json',plan)
    _store_spec(root/'scorer.json',spec)
    with ledger._transaction(write=True) as db:
        _schema(db)
        _claim(db,ledger,prior_keys,prior=True)
        _claim(db,ledger,ref,prior=True)
        _claim(db,ledger,tr+te)
    def rows(factory,keys):
        for key,row in zip(keys,factory(),strict=True):
            actual,raw,y=row
            _checked(_string(actual),key,'ordered identity')
            yield actual,raw,y
    def sealed():
        _checked(design_id(_read_json(root/'plan.json'),_read_json(root/'scorer.json')),pin,
                 'pre-assessment design')
        lock=_read_json(root/'receiver/lock.json')
        _write(root/'assessment_started.json',dict(lock_id=lock['lock_id']))
        yield from rows(assessment,te)
    result=learner.fit_and_certify(lambda:rows(training,tr),sealed,public_keys=lambda:ref,ledger=ledger,
                                   cohort=tag,out=root/'receiver',disjoint=True)
    return verify_refinement(root,expected_id=result.report['release_id'])
