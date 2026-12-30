"""Exact sensitivity to an additional, common absolute covariance cap."""
from fractions import Fraction as F
from .linear import Program,require
from .robust import parse,cells,mix,measures,privacy,show,SHARES,STRICT,FLAGS,key

def radius(case,terms):
    p=parse(case,terms)
    obs=privacy(p)
    summary=dict(format='certhead.dependence.radius/1',case_sha256=key(case),terms_sha256=key(terms),
       scope='Intersect the supplied moment intervals with both absolute covariance constraints in each group.',
       factor=obs['factor'],**FLAGS)
    trials=[]
    for s in SHARES:
        lp=Program(9)
        d=lp.var[8]
        lp.le(d,1,'unit')
        rows=cells(p,lp,(F(1),F(1)),radius=d)
        centered=lp.maximize(-d)
        require(centered is not None and centered[0]==0,'The supplied domain must admit a centered completion')
        margins,_,_=measures(p,mix(rows,s))
        for k in ('loss',)+STRICT:
            # All tests pass iff the affine system passes. The linear pooled
            # arm can be used here even though its negative values are not
            # always the physical margins. Scope is joint qualification only.
            maximum=lp.maximize(-margins[k])[0]
            if maximum<0 or (maximum==0 and k=='loss'):continue
            cut=Program(9)
            cut.le(cut.var[8],1,'unit')
            alt=cells(p,cut,(F(1),F(1)),radius=cut.var[8])
            affine=measures(p,mix(alt,s))[0][k]
            cut.le(affine,0,'boundary')
            obj,x,cert=cut.maximize(-cut.var[8])
            trials.append(dict(limit=-obj,share=s,condition=k,strict=k!='loss',
                boundary_margin=affine.at(x),tables=[[v.at(x) for v in row] for row in alt],proof=cert))
    if obs['factor']=='infinity' or F(obs['factor'])>p['ceiling']:
        return show(dict(summary,state='no_support',reason='privacy',limit=None))
    if not trials:
        return show(dict(summary,state='entire_domain',limit='1',inclusive=True))
    d=min(v['limit'] for v in trials)
    active=[t for t in trials if t['limit']==d]
    through=all(not t['strict'] and t['boundary_margin']==0 for t in active)
    state='no_support' if d==0 and not through else 'bounded'
    return show(dict(summary,state=state,limit=d,inclusive=through,binding=active,
        interpretation='Diagnostic. A finite zero with inclusive=false means failure at the center. Reissue the certificate at the intended constraints.'))
