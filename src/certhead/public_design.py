"""Fit an optional score adapter and a partition from independent public data.

The fitted object is numeric JSON. Loading and applying it needs no estimator
library. All observations consumed here, including reference labels in A,
must be public or separately authorized for unrestricted use.
"""
from hashlib import sha256
from math import fsum, isfinite
from .tree import PublicTree, _integer, _items, _midpoint, _number, _vector

FORMAT = 'certhead-public-map-1.4'
# Breadth-first priorities, expressed as percentages. These are split design
# preferences, never claims about expected or achieved assessment performance.
_RECALL = (85, 95, 70, 98, 90, 80, 55)
_TAIL = (20, 40, 10, 60, 30, 15, 5)


def _require(ok, message='Invalid public map'):
    if not ok:
        raise ValueError(message)


def _split(y, n):
    """Deterministically hold out every fourth position in a hashed ordering."""
    fit, cal = [], []
    for label in ((0,1) if y is not None else (None,)):
        indices = [i for i in range(n) if label is None or y[i]==label]
        _require(len(indices)>=2,'Public A needs at least two records of each class')
        indices.sort(key=lambda i: sha256(('ch14-public/'+str(i)).encode()).digest())
        for j,i in enumerate(indices):
            (cal if j%4==0 else fit).append(i)
    return sorted(fit), sorted(cal)


def _supervised(x, y):
    from sklearn.ensemble import HistGradientBoostingClassifier
    from threadpoolctl import threadpool_limits
    # Restrict native thread counts for a reproducible public build.
    with threadpool_limits(limits=1):
        est = HistGradientBoostingClassifier(
            max_iter=140,learning_rate=.08,max_leaf_nodes=15,l2_regularization=1.,
            min_samples_leaf=max(1,min(16,len(x)//40)),early_stopping=False,
            random_state=14).fit(x,y)
    forest=[]
    for trees in est._predictors:
        _require(len(trees)==1, 'Expected a binary logit')
        forest.append([[float(node['value'])] if node['is_leaf'] else
                       [int(node['feature_idx']),float(node['num_threshold']),
                        int(node['left']),int(node['right'])]
                       for node in trees[0].nodes])
    model = dict(offset=float(est._baseline_prediction[0,0]),forest=forest)
    return model,est


def _unsupervised(x):
    """Robust scale, clip, then downweight the dominant covariance directions."""
    import numpy as np
    from threadpoolctl import threadpool_limits
    with threadpool_limits(limits=1), np.errstate(over='raise',invalid='raise',divide='raise'):
        q10, median, q90 = np.percentile(x,[10,50,90],axis=0)
        width = np.maximum((q90-q10)/2.563, .1*x.std(axis=0))
        width = np.where(width>0,width,1.)
        z = np.clip((x-median)/width, -12.,12.)
        center = z.mean(axis=0)
        z -= center
        axes = []
        # Avoid a quadratic covariance allocation for long feature vectors.
        if x.shape[1]<=2048 and x.shape[1]>1:
            eigen,vectors = np.linalg.eigh((z.T@z)/len(z))
            ridge = float(max(0.,eigen.mean()))
            for j in range(1,min(len(eigen),13)):
                if eigen[-j] <= 2*ridge or ridge==0:
                    break
                v = vectors[:,-j]
                if v[np.argmax(np.abs(v))]<0:
                    v=-v
                axes.append([float(1-ridge/eigen[-j]),v.tolist()])
    return dict(median=median.tolist(),width=width.tolist(),center=center.tolist(),axes=axes)


def _score(x, regime, model):
    if regime=='A':
        result = model['offset']
        for tree in model['forest']:
            node = tree[0]
            while len(node)>1:
                j,t,left,right=node
                node=tree[left if x[j]<=t else right]
            result+=node[0]
        return result
    z = tuple(min(12.,max(-12.,(a-b)/s))-mu
              for a,b,s,mu in zip(x,model['median'],model['width'],model['center']))
    energy = fsum(a*a for a in z)
    correction = fsum(weight*fsum(a*b for a,b in zip(z,v))**2
                      for weight,v in model['axes'])
    return max(0.,energy-correction)


def _depth(cap, support, levels):
    # Always provide a two-leaf public tree, including for a constant score.
    # Each optional refinement needs enough calibration support and levels.
    depth=1
    while depth<cap and levels>=2**(depth+1) and support>=8*2**(depth+1):
        depth+=1
    return depth


def _partition(scores, labels, depth):
    # A split must never separate calibration points with the same score.
    order=sorted(range(len(scores)),key=scores.__getitem__)
    candidates=[]
    count=0
    for i,idx in enumerate(order[:-1],1):
        count+=1 if labels is None else labels[idx]
        a,b=scores[idx],scores[order[i]]
        if a<b:
            candidates.append((count,i,_midpoint(a,b)))
    if not candidates:
        return PublicTree(1,[(0,scores[0])])
    mass=len(order) if labels is None else sum(labels)
    cuts=[]
    for goal in (_TAIL if labels is None else _RECALL)[:2**depth-1]:
        # Aim for a specified upper-tail share of examples or of positives.
        # At equal positive mass choose the more selective boundary.
        choice=min(candidates,key=lambda item:(abs(100*item[0]-(100-goal)*mass),-item[1]))
        candidates.remove(choice)
        cuts.append(choice[2])
    cuts.sort()
    # Lay out the sorted scalar cuts as a complete binary search tree.
    splits=[]
    for level in range(depth):
        stride=2**(depth-level-1)
        splits.extend((0,cuts[j-1]) for j in range(stride,len(cuts)+1,2*stride))
    return PublicTree(1,splits)


def design(embeddings, targets=None, *, max_depth=3):
    """Build a public map. Passing targets selects A, omitting them selects B."""
    cap=_integer(max_depth,'max_depth')
    _require(1<=cap<=3,'Expected a depth limit from 1 to 3')
    rows=[_vector(x) for x in _items(embeddings,'embeddings')]
    _require(len(rows)>=4 and rows[0] and all(len(x)==len(rows[0]) for x in rows),
             'Expected at least four public vectors with one fixed positive dimension')
    y=None
    if targets is not None:
        labels=[_number(t) for t in _items(targets,'targets')]
        _require(len(labels)==len(rows) and all(t in (0.,1.) for t in labels),
                 'Provide one public binary target for each reference embedding')
        y=list(map(int,labels))
    train,cal=_split(y,len(rows))
    import numpy as np
    x=np.asarray([rows[i] for i in train],dtype=np.float64)
    if y is not None:
        regime='A'
        model,est=_supervised(x,[y[i] for i in train])
    else:
        regime='B'
        model=_unsupervised(x)
    scores=[_score(rows[i],regime,model) for i in cal]
    _require(all(map(isfinite,scores)), 'Invalid public calibration score')
    if y is not None:
        from threadpoolctl import threadpool_limits
        with threadpool_limits(limits=1):
            native=est.decision_function(np.asarray([rows[i] for i in cal]))
        _require(np.allclose(native,scores,atol=1e-10,rtol=1e-12),'Public logit export disagrees')
    labels=None if y is None else [y[i] for i in cal]
    support=len(cal) if labels is None else min(sum(labels),len(labels)-sum(labels))
    levels=len(set(scores))
    tree=_partition(scores,labels,_depth(cap,support,levels))
    spec=dict(format=FORMAT,regime=regime,dimension=len(rows[0]),max_depth=cap,
              model=model,tree=tree.to_dict(),diagnostics=dict(n_public=len(rows),
              n_fit=len(train),n_calibration=len(cal),support=support,score_levels=levels))
    PublicMap(spec)
    return spec


def _real(x):
    _require(type(x) in (int,float) and isfinite(_number(x)))
    return float(x)


def _array(values,n):
    _require(type(values) is list and len(values)==n)
    return tuple(map(_real,values))


def _boost_model(model,d):
    _require(type(model) is dict and set(model)=={'offset','forest'})
    _require(type(model['forest']) is list and len(model['forest'])==140)
    trees=[]
    for nodes in model['forest']:
        _require(type(nodes) is list and 1<=len(nodes)<=29)
        tree=[]
        used=set()
        for i,row in enumerate(nodes):
            _require(type(row) is list and len(row) in (1,4))
            if len(row)==1:
                tree.append((_real(row[0]),))
            else:
                j,t,l,r=row
                _require(type(j) is int and 0<=j<d and type(l) is int and type(r) is int)
                _require(i<l<len(nodes) and i<r<len(nodes) and l!=r and l not in used and r not in used)
                used.update((l,r))
                tree.append((j,_real(t),l,r))
        _require(len(used)==len(nodes)-1)
        trees.append(tuple(tree))
    return dict(offset=_real(model['offset']),forest=tuple(trees))


def _novelty_model(model,d):
    _require(type(model) is dict and set(model)=={'median','width','center','axes'})
    result={k:_array(model[k],d) for k in ('median','width','center')}
    _require(min(result['width'])>0 and all(abs(mu)<=12 for mu in result['center']))
    axes=model['axes']
    _require(type(axes) is list and len(axes)<=min(d-1,12))
    checked=[]
    for pair in axes:
        _require(type(pair) is list and len(pair)==2)
        weight,v=_real(pair[0]),_array(pair[1],d)
        _require(.5<=weight<=1 and abs(fsum(x*x for x in v)-1)<1e-8)
        _require(all(abs(fsum(a*b for a,b in zip(earlier,v)))<1e-8 for _,earlier in checked))
        checked.append((weight,v))
    result['axes']=tuple(checked)
    return result


class PublicMap:
    """Apply a frozen numeric score to one embedding. The output is a 1-tuple."""
    def __init__(self,spec):
        _require(type(spec) is dict and set(spec)=={'format','regime','dimension','max_depth',
                                                   'model','tree','diagnostics'})
        _require(spec['format']==FORMAT and spec['regime'] in ('A','B'))
        d,cap=spec['dimension'],spec['max_depth']
        _require(type(d) is int and d>0 and type(cap) is int and 1<=cap<=3)
        meta=spec['diagnostics']
        _require(type(meta) is dict and set(meta)=={'n_public','n_fit','n_calibration','support','score_levels'})
        _require(all(type(v) is int and v>0 for v in meta.values()))
        n,m=meta['n_public'],meta['n_calibration']
        _require(n>=4 and n==meta['n_fit']+m and meta['score_levels']<=m)
        if spec['regime']=='A':
            _require((n+3)//4<=m<=(n+3)//4+1 and meta['support']<=m//2)
        else:
            _require(m==(n+3)//4 and meta['support']==m)
        tree=PublicTree.from_dict(spec['tree'])
        _require(tree.dimension==1 and tree.depth==_depth(cap,meta['support'],meta['score_levels']))
        def ordered(i,lo,hi):
            if i>=len(tree.splits):
                return
            t=tree.splits[i][1]
            _require(lo<t<hi)
            ordered(2*i+1,lo,t)
            ordered(2*i+2,t,hi)
        ordered(0,float('-inf'),float('inf'))
        self.dimension=d
        self.tree=tree
        self.regime=spec['regime']
        self._model=(_boost_model if self.regime=='A' else _novelty_model)(spec['model'],d)

    def __call__(self,embedding):
        x=_vector(embedding)
        _require(len(x)==self.dimension,'Embedding dimension changed')
        score=_score(x,self.regime,self._model)
        _require(isfinite(score),'Invalid public score')
        return (score,)
