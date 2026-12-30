"""Convert a public census using the unchanged optimizer for fitted scores."""
from fractions import Fraction as F
from .linear import require
from .robust import fields,pair,prob,parse

def make(req,mode,cap=None):
    fields(req,'format data')
    require(req['format']=='certhead.aggregate.request/1','Expected an aggregate request')
    d=req['data']
    fields(d,'source public form counts parameters delay decoder schedule')
    require(d['form']=='census' and d['public'] is True and d['source']=='public_aggregate','Public census required')
    par=d['parameters']
    fields(par,'miss common_max')
    m,g=map(prob,[par['miss'],par['common_max']])
    lower=max(F(),2*m-1)
    require(lower<=g<=m,'Incompatible absence bounds')
    require(mode in ('joint','separate','marginal','bounded'),'Dependence must be specified')
    require((mode=='bounded')==(cap is not None),'Provide a covariance cap only in bounded mode')
    delta=prob(cap,4096) if mode=='bounded' else F(mode=='marginal')
    groups=[]
    for row in pair(d['counts']):
        n,x=pair(row)
        require(type(n) is int and type(x) is int and 0<=x<=n<=10_000_000 and n>0,'Count range')
        e=F(x,n)
        interval=[str(max(F(),e*m-delta)),str(min(F(1),e*m+delta))]
        groups.append(dict(error=str(e),ws=interval,wt=list(interval),st=[str(lower),str(g)],
                           ratio=['1','1'] if mode=='joint' else ['0',None]))
    decoder=d['decoder']
    require(type(decoder) is dict,'Decoder object')
    if 'fit' in decoder:
        fields(decoder,'fit')
        from .aggregate._service import _decoder
        ticks, _ = _decoder(decoder)
    else:
        fields(decoder,'ticks')
        ticks=decoder['ticks']
    out=dict(groups=groups,miss=par['miss'],schedule=d['schedule'],ticks=ticks,
             timing=dict(kind='pooled',delay=d['delay']))
    parse(out,dict(observer='instruction_only',max_factor='1',per_request='0',per_call='0'))
    return out
