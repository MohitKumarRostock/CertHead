"""Section 6. Assess a fixed pool before reading the reserved records."""
from fractions import Fraction as F
import secrets

from .bounds import clip, grid_allowance, optimum_record, release_radius, sampling
from .core import VERSION, _finish, _loss_info, _model, _read, _stats_check
from .optimizer import optimize
from .comparison import compare
from .paired import paired_bounds, paired_rules, validate_anchor
from . import statistics as st


def _check(spec,tree,M,n,public,rule,benchmark):
    spec.check_size(tree)
    if spec.mode not in ("probability","classification") or spec.layout!="leaves":
        raise ValueError("Section 6 requires binary targets and layout='leaves'")
    if spec.gain is None or type(rule) is not int or rule not in (0,2):
        raise ValueError("Set a positive requested gain and select rule 0 or 2")
    if benchmark not in ("finite","summaries"):
        raise ValueError("Select finite or summaries")
    if benchmark=="summaries" and grid_allowance(spec) is None:
        raise ValueError("Decoder catalog is too short for Prop. 4.2")
    if type(M) is not int or type(n) is not int or not 1<=n<M:
        raise ValueError("Require a nonempty assessment and nonempty reserve")
    validate_anchor(public,tree.leaves,spec.max_leaves,spec.grid,spec.max_outputs,catalog=spec.catalog)
    if set(public)!={"ticks","segments"}:
        raise ValueError("Supply only public ticks and segments in the declared family")


def _decision(e,spec,tree):
    M,n=e["pool_size"],e["assessment"]["n"]
    # Split 4:1 as in Section 9.6. All pairwise and absolute bounds
    # are consequences of the SAME event on the assessment coordinates.
    dz=(1-spec.confidence)/5
    ds=4*dz
    p=st.parameters(tree.leaves,1,spec.assessment_epsilon,True,"leaves",spec.mechanism)
    t=release_radius(p,dz)
    s=sampling(n,2*p["coordinates"],ds,F(M-n+1,M))
    width=F(t)+n*s
    h=grid_allowance(spec) if e["benchmark"]=="summaries" else F(0)
    rules=paired_rules(e["assessment"]["pairs"],n,width,spec.max_leaves,
                       spec.grid,spec.max_outputs,spec.ratio,e["public"],spec.gain,h,catalog=spec.catalog)
    return dict(failure={"partition":str(ds),"assessment_noise":str(dz)},
                sampling_radius=str(s),noise_radius=t,omega=str(width),
                allowance=str(h),rules=rules,rule=e["rule"])


def fit_pool(*, encoder, tree, contract, pool_size, assessment_size, read_record,
             public, rule=2, benchmark="finite"):
    """Take a uniform random subset of integer indices from range(pool_size).

    read_record(i) must fetch only entry i -> (stable_id, input, binary_target).
    It is called on the reserve only when the declared rule triggers training.
    """
    spec=contract
    _check(spec,tree,pool_size,assessment_size,public,rule,benchmark)
    frozen={"ticks":list(public["ticks"]),"segments":[list(a) for a in public["segments"]]}
    if not callable(read_record):
        raise ValueError("An indexed record reader is required")
    chosen=secrets.SystemRandom().sample(range(pool_size),assessment_size)
    seen=set()
    def access(indices,assess):
        rows=(read_record(i) for i in indices)
        return st.release(_read(rows,encoder,tree,spec,seen),leaves=tree.leaves,Q=1,
                          budget=spec.assessment_epsilon if assess else spec.train_epsilon,
                          assessment=assess,layout="leaves",mechanism=spec.mechanism)
    evidence=dict(version=VERSION,scope="fixed_pool",contract=spec.to_dict(),
                  tree=tree.to_dict(),pool_size=pool_size,public=frozen,rule=rule,
                  benchmark=benchmark,assessment=access(chosen,True),training=None)
    plan=_decision(evidence,spec,tree)
    if plan["rules"]["rule"+str(rule)]["train"]:
        taken=set(chosen)
        evidence["training"]=access((i for i in range(pool_size) if i not in taken),False)
    return replay(evidence,spec,tree,plan)


def _class_bounds(pairs,n,width,spec):
    bounds=[]
    for sign in (-1,1):
        scaled=[[x*width.denominator+sign*width.numerator for x in row] for row in pairs]
        opt=optimize(scaled,spec.max_leaves,spec.grid,spec.max_outputs,spec.ratio,catalog=spec.catalog)
        bounds.append(clip(F(opt["objective"])/(width.denominator*n)))
    return bounds


def replay(e,spec,tree,plan=None):
    keys={"version","scope","contract","tree","assessment","training","pool_size","public","rule","benchmark"}
    if set(e)!=keys:
        raise ValueError("Malformed fixed-pool evidence")
    ass=e["assessment"]
    _stats_check(ass,tree.leaves,spec,True)
    n,M,pairs=ass["n"],e["pool_size"],ass["pairs"]
    _check(spec,tree,M,n,e["public"],e["rule"],e["benchmark"])
    plan=_decision(e,spec,tree) if plan is None else plan
    rules=plan["rules"]
    decision=rules["rule"+str(e["rule"])]
    width=F(plan["omega"])
    if decision["train"]:
        stats=e["training"]
        _stats_check(stats,tree.leaves,spec,False)
        if stats["n"]!=M-n:
            raise ValueError("Expected one release on the complete complement")
        head=optimize(stats["pairs"],spec.max_leaves,spec.grid,spec.max_outputs,spec.ratio,catalog=spec.catalog)
        returned="training"
        bounds=paired_bounds(pairs,n,width,spec.max_leaves,spec.grid,spec.max_outputs,spec.ratio,head,catalog=spec.catalog)
    else:
        if e["training"] is not None:
            raise ValueError("Skip branch must not contain a training release")
        returned=decision["anchor"]
        head=e["public"] if returned=="public" else rules["fit"]
        bounds=rules[returned]
    model=_model(spec,tree,head)
    table,lo,hi=_loss_info(model)
    estimate=F(0)
    penalty=F(0)
    for (mu,nu),(a,b) in zip(table,pairs):
        c0,c1=nu,1-2*mu+nu
        estimate+=c0*a+c1*b
        penalty+=width*(c0+c1)
    estimate/=n
    penalty/=n
    lower=min(hi,max(lo,estimate-penalty))
    upper=max(lo,min(hi,estimate+penalty))
    cl,ch=_class_bounds(pairs,n,width,spec)
    if cl>upper:
        cl=F(0)
        plan["fallback"]="Class lower and fitted upper conflict. Using zero as class lower."
    ch=min(ch,upper)
    opt=optimum_record(spec,cl,ch,upper,paired=F(bounds["upper"]),benchmark=e["benchmark"])
    opt.update(paired_grid_lower=bounds["lower"],paired_grid_upper=bounds["upper"],
               separate_upper=str(clip(upper-cl)))
    # The public baseline is a singleton. Its endpoints and the fitted
    # predictor's endpoints use the same simultaneous cell event.
    ref,ref_lo,ref_hi=_loss_info(_model(spec,tree,e["public"]))
    delta_l=delta_u=F(0)
    for (mu,nu),(a,b) in zip(ref,pairs):
        z=1-2*mu+nu
        delta_l+=nu*(a-width)+z*(b-width)
        delta_u+=nu*(a+width)+z*(b+width)
    lb=min(ref_hi,max(ref_lo,delta_l/n))
    ub=min(ref_hi,max(ref_lo,delta_u/n))
    lc=cl if e["benchmark"]=="finite" else F(opt["summary_optimum_lower"])
    comparison=compare(baseline_lower=lb,baseline_upper=ub,candidate_lower=lc,fitted_upper=upper,
                       gain=spec.gain,failure=1-spec.confidence)
    opt["baseline"]=dict(comparison,name="Public predictor",lower=str(lb),
                         upper=str(ub),benchmark=e["benchmark"])
    plan.update(returned=returned,returned_bounds=bounds,decision=decision,
                reserved_size=M-n,reserved_accessed=M-n if decision["train"] else 0)
    return _finish(spec,tree,model,e,lower,upper,estimate,opt,plan)
