"""Public feature selection and automatic design for a fixed numeric encoder."""
from fractions import Fraction as F
from .adapters import IdentityEncoder
from .assurance import Requirements
from .design import AutoDesigner,bit_partition,family_menu
from .privacy import rr_ratio
from .tree import PublicTree


def _best_axes(rows,width):
    """Fit public one-feature stumps. Choose a second feature by residual Brier loss."""
    if not rows or width<1 or any(len(h)!=width or y not in (0,1) for _,h,y in rows):
        raise ValueError('Expected nonempty public binary examples with matching width')
    cuts=[]
    for j in range(width):
        stump=PublicTree.from_public([(h[j],) for _,h,y in rows],1,targets=[y for _,h,y in rows])
        cuts.append(stump.splits[0][1])
    def objective(subset):
        table={}
        for _,h,y in rows:
            key=tuple(h[j]>cuts[j] for j in subset)
            table.setdefault(key,[0,0])[int(y)]+=1
        return sum(F(a*b,a+b) for a,b in table.values())
    axes=[]
    for _ in range(min(width,2)):
        axes.append(min((j for j in range(width) if j not in axes),key=lambda j:(objective(axes+[j]),j)))
    return axes,cuts


def fit_numeric(public,train,assessment,*,features,name,encoder_id,requirements,
                ledger,cohort='shared',central_limit=None,central_max=None,local_max=None,
                confidence='0.95'):
    """Choose the public tests and family menu. Read protected rows only after reservation."""
    req=requirements if isinstance(requirements,Requirements) else Requirements(**requirements)
    features=tuple(features)
    if (len(features)!=len(set(features)) or not all(isinstance(x,str) and 0<len(x)<=100 for x in features)):
        raise ValueError('Public feature names must be distinct and short')
    rows=list(public)
    keys={k for k,_,_ in rows}
    if len(keys)!=len(rows) or not all(isinstance(k,str) and k.strip() for k in keys):
        raise ValueError('Public row IDs must be distinct')
    axes,cuts=_best_axes(rows,len(features))
    tree,summaries=bit_partition([cuts[j] for j in axes],[features[j] for j in axes])
    actual=PublicTree(len(features),[(axes[j],t) for j,t in tree.splits])
    local=F(req.local[4:-1]) if isinstance(req.local,str) else rr_ratio(min(F(18),req.local))
    if local_max is not None:
        if not 0<=F(str(local_max))<=20:
            raise ValueError('Local budget out of range')
        local=min(local,rr_ratio(F(str(local_max))))
    ratios=[r for r in (1,2,3,5,7,local) if r<=local]
    eps=min(req.central,F(str(central_max))) if central_max is not None else req.central
    if not F('0.01')<=eps<=20:
        raise ValueError('Central ceiling out of range')
    budgets=[a for a in (F(1,4),F(1,2),F(3,4),1,eps) if a<=eps]
    menu=family_menu(actual,summaries,caps=(2,3,4),grids=(5,10),ratios=ratios)
    designer=AutoDesigner(encoder_id=encoder_id,name=name,tree=actual,families=menu,requirements=req,
        central_options=budgets,confidence=confidence,provenance='Public feature selection followed by disjoint training and assessment.',
        note='The selected tree uses public thresholds. Feature order is fixed. The risk interval concerns these assessment records only.')
    def checked(data):
        for k,x,y in data:
            if k in keys:
                raise ValueError('A public record was repeated in a protected role')
            yield k,x,y
    return designer.fit(checked(train),checked(assessment),encoder=IdentityEncoder(encoder_id),
                        ledger=ledger,cohort=cohort,central_limit=central_limit)
