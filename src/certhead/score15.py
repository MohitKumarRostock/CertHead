"""Learn pointwise score transformations solely from authorized public reference groups."""
from hashlib import sha256
from math import isfinite
from .industrial import _string, _checked, _verify_encoder
from .core import _digest
from .public_design import _supervised, _boost_model, _score
from .tree import _vector

# Every score is computed from the same raw frozen vector.
VIEWS = {
    'Boosted trees': ('trees',),
    'Dense network': ('dense',),
    'Root network': ('root',),
    'Two networks': ('dense','root'),
    'Three scores': ('trees','dense','root'),
    'Quadratic blend': ('trees','dense','root','quadratic'),
}
SEEDS = (15, 150, 1500)


def folds(groups):
    """Hold each acquisition group out of its own score fitting fold."""
    import numpy as np
    ids=[_string(g) for g in groups]
    order=sorted(set(ids),key=lambda group:(sha256(('certhead15/'+group).encode()).digest(),group))
    if len(order)<5:
        raise ValueError('At least five independent public groups required')
    lookup={g:i%5 for i,g in enumerate(order)}
    return np.array([lookup[g] for g in ids],dtype=np.int32)


def _transform(x, kind):
    import numpy as np
    return np.sign(x)*np.sqrt(np.abs(x)) if kind=='root' else x


def fit_component(x,y,kind):
    """Each exported scorer consists of ordinary finite numeric values."""
    import numpy as np
    import warnings
    from sklearn.exceptions import ConvergenceWarning
    from sklearn.neural_network import MLPClassifier
    from threadpoolctl import threadpool_limits
    if kind=='trees':
        return _supervised(x,y)[0]
    if kind not in ('dense','root','quadratic'):
        raise ValueError('Unknown public view')
    x=_transform(x,kind)
    center=x.mean(axis=0)
    scale=x.std(axis=0)
    scale[scale<1e-8]=1
    z=np.clip((x-center)/scale,-6.,6.)
    if kind=='quadratic':
        from sklearn.svm import SVC
        if x.shape[1]>2048:
            raise ValueError('Limit the quadratic sweep to 2048 frozen features')
        z=z/np.maximum(1e-8,np.linalg.norm(z,axis=1))[:,None]
        # Expand the fitted polynomial into aggregate coefficients, so individual
        # public vectors never need to be retained in the released scorer.
        svc=SVC(C=4.,kernel='poly',degree=2,coef0=.5,gamma=1.,cache_size=192).fit(z,y)
        u=svc.support_vectors_
        a=svc.dual_coef_[0]
        quadratic=u.T@(a[:,None]*u)
        linear=a@u
        base=float(svc.intercept_[0]+.25*a.sum())
        expected=svc.decision_function(z[:32])
        actual=np.einsum('ij,ij->i',z[:32]@quadratic,z[:32])+z[:32]@linear+base
        if not np.allclose(expected,actual,atol=1e-7,rtol=1e-7):
            raise ValueError('Polynomial export disagrees')
        return dict(center=center.tolist(),scale=scale.tolist(),matrix=quadratic.tolist(),
                    linear=linear.tolist(),offset=base)
    nets=[]
    with threadpool_limits(limits=1), warnings.catch_warnings():
        # Fixed epoch budget is deliberate. Never fit or stop using assessment data.
        warnings.simplefilter('ignore',ConvergenceWarning)
        for seed in SEEDS:
            learner=MLPClassifier(hidden_layer_sizes=(96,32),batch_size=min(192,len(y)),
                activation='relu',learning_rate_init=.0015,alpha=.01,max_iter=24,
                early_stopping=False,n_iter_no_change=25,random_state=seed).fit(z,y)
            nets.append([dict(w=mat.tolist(),b=bias.tolist())
                         for mat,bias in zip(learner.coefs_,learner.intercepts_)])
    return dict(center=center.tolist(),scale=scale.tolist(),nets=nets)


def _finite(x,shape):
    import numpy as np
    a=np.asarray(x,dtype=np.float64)
    if a.shape!=shape or not np.isfinite(a).all():
        raise ValueError('Invalid numerical scorer')
    return a


def component(kind,obj,width):
    """Reconstruct pointwise logit inference without scikit-learn or pickle."""
    if kind=='trees':
        model=_boost_model(obj,width)
        return lambda a:_score(a,'A',model)
    import numpy as np
    if kind=='quadratic':
        center=_finite(obj['center'],(width,))
        scale=_finite(obj['scale'],(width,))
        mat=_finite(obj['matrix'],(width,width))
        linear=_finite(obj['linear'],(width,))
        base=float(obj['offset'])
        if not isfinite(base) or np.any(scale<=0):
            raise ValueError('Invalid quadratic score')
        def quadratic(row):
            v=np.clip((np.asarray(row)-center)/scale,-6.,6.)
            v/=max(1e-8,float(np.linalg.norm(v)))
            return 30.*float(np.einsum('i,ij,j',v,mat,v,optimize=False)+v@linear+base)
        return quadratic
    if kind not in ('dense','root') or set(obj)!={'nets','center','scale'} or len(obj['nets'])!=len(SEEDS):
        raise ValueError('Unexpected network specification')
    center=_finite(obj['center'],(width,))
    scale=_finite(obj['scale'],(width,))
    if np.any(scale<=0):
        raise ValueError('Nonpositive public scale')
    layers=(width,96,32,1)
    networks=[]
    for net in obj['nets']:
        if len(net)!=3:
            raise ValueError('Invalid layer count')
        networks.append([(_finite(layer['w'],(layers[i],layers[i+1])),
                          _finite(layer['b'],(layers[i+1],))) for i,layer in enumerate(net)])
    def score(row):
        x=np.array(row,dtype=np.float64)
        z=np.clip((_transform(x,kind)-center)/scale,-6.,6.)
        total=0.
        for net in networks:
            v=z
            for i,(w,b) in enumerate(net):
                # Fixed summation order also works for single records on many-core devices.
                v=np.einsum('i,ij->j',v,w,optimize=False)+b
                if i<2:
                    v=np.maximum(v,0.)
            total+=float(v[0])
        return total/len(networks)
    return score


def combine(parts):
    return round(sum(parts)/len(parts),8)


def score_fold(x,y,assign,i):
    import numpy as np
    from threadpoolctl import threadpool_limits
    train=assign!=i
    if set(y[train])!={0,1}:
        raise ValueError('Every public training fold needs both classes')
    test=x[~train]
    vals={}
    with threadpool_limits(limits=1):
        for k in ('trees','dense','root','quadratic'):
            f=component(k,fit_component(x[train],y[train],k),x.shape[1])
            vals[k]=[f(v) for v in test]
    return np.asarray([[combine([vals[k][j] for k in parts]) for parts in VIEWS.values()]
                       for j in range(len(test))])


def crossfit(x,y,groups,*,workers=1):
    import numpy as np
    from joblib import Parallel,delayed,parallel_config
    from threadpoolctl import threadpool_limits
    a=folds(groups)
    if type(workers) is not int or not 1<=workers<=5:
        raise ValueError('Choose one to five public workers')
    if x.ndim!=2 or len(x)!=len(a) or y.shape!=a.shape or not np.isfinite(x).all():
        raise ValueError('Invalid public matrix')
    with threadpool_limits(limits=1),parallel_config(backend='loky',inner_max_num_threads=1):
        parts=Parallel(n_jobs=workers)(delayed(score_fold)(x,y,a,i) for i in range(5))
    values=np.empty((len(y),len(VIEWS)))
    for i,v in enumerate(parts):
        values[a==i]=v
    if not np.isfinite(values).all():
        raise ValueError('Nonfinite validation score')
    return values


class RefinedEncoder:
    """Run the same encoder then apply one locked public score. Never refit."""
    def __init__(self,base,spec):
        eid=spec['encoder_id']
        _verify_encoder(base,_string(eid))
        self._base=base
        self._eid=eid
        self.encoder_id='certhead15-'+_digest(spec)
        self._d=spec['dimension']
        self._parts=[]
        keys=VIEWS[spec['view']]
        _checked(sorted(keys),sorted(spec['components']),'required public components')
        for k in keys:
            self._parts.append(component(k,spec['components'][k],self._d))

    def __call__(self,x):
        _verify_encoder(self._base,self._eid)
        z=_vector(self._base(x))
        _verify_encoder(self._base,self._eid)
        if len(z)!=self._d:
            raise ValueError('Changed frozen embedding width')
        score=combine([f(z) for f in self._parts])
        if not isfinite(score):
            raise ValueError('Unexpected score')
        return (score,)
