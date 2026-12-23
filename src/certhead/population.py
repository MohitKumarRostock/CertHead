"""Independent i.i.d. training and assessment. Equations 12-25 and Section 7."""
from fractions import Fraction as F
from . import statistics as st
from .bounds import clip, family_size, optimum_record, sampling, release_radius
from .core import VERSION, _finish, _loss_info, _model, _read, _stats_check
from .optimizer import optimize
from .comparison import compare, class_widths, gain_widths

def fit(encoder,tree,train,assessment,spec):
    spec.check_size(tree)
    seen=set()
    def privatize(rows, is_test):
        return st.release(_read(rows,encoder,tree,spec,seen),leaves=tree.leaves,Q=spec.scale,
                          budget=spec.assessment_epsilon if is_test else spec.train_epsilon,
                          assessment=is_test,layout=spec.layout,mechanism=spec.mechanism)
    tr=privatize(train,False)
    # Fix the head before reading even the first assessment record.
    result=_solve(tr,spec,tree)
    test=privatize(assessment,True)
    evidence=dict(version=VERSION,scope="population",contract=spec.to_dict(),tree=tree.to_dict(),
                  training=tr,assessment=test)
    return replay(evidence,spec,tree,result)


def _solve(stats,spec,tree):
    return st.solve(stats,leaves=tree.leaves,Q=spec.scale,layout=spec.layout,
                    leaf_cap=spec.max_leaves,grid=spec.grid,outputs=spec.max_outputs,ratio=spec.ratio,catalog=spec.catalog)


def _error(spec,tree,stats,assessment,delta):
    p=st.parameters(tree.leaves,spec.scale,
                    spec.assessment_epsilon if assessment else spec.train_epsilon,
                    assessment,spec.layout,spec.mechanism)
    t=release_radius(p,delta)
    normalized=F(t, stats["n"]*spec.scale**2)
    if spec.layout=="nodes":
        multiplier=2*spec.max_leaves+int(assessment)
    elif spec.scale==1 and assessment:
        multiplier=tree.leaves  # Proposition B.1, T from the same counts
    else:
        multiplier=2*tree.leaves+int(assessment)
    return t,multiplier*normalized


def replay(e,spec,tree,fitted=None):
    if set(e)!={"version","scope","tree","contract","training","assessment"}:
        raise ValueError("Malformed population evidence")
    tr,ass=e["training"],e["assessment"]
    _stats_check(tr,tree.leaves,spec,False)
    _stats_check(ass,tree.leaves,spec,True)
    trained=_solve(tr,spec,tree) if fitted is None else fitted
    model=_model(spec,tree,trained)
    assessed=_solve(ass,spec,tree)
    q=spec.scale
    total=st.second(ass,Q=q,layout=spec.layout)
    fit_est=total+st.evaluate(ass,model,leaves=tree.leaves,Q=q,layout=spec.layout)
    best_est=total+F(assessed["objective"])
    if best_est>fit_est:
        raise ArithmeticError("Assessment minimization failed")
    size=family_size(tree.depth,spec.max_leaves,spec.grid,spec.max_outputs,catalog=spec.catalog)
    M=size["catalan_upper"]
    # All reported endpoints share one preallocated family of events.
    names=("training_uniform","training_noise","assessment_noise","family_lower",
           "fit_upper","fit_lower","assessment_uniform")
    d=(1-spec.confidence)/len(names)
    failure={k:str(d) for k in names}
    t_tr,eta_tr=_error(spec,tree,tr,False,d)
    t_as,eta_as=_error(spec,tree,ass,True,d)
    sigma_tr=sampling(tr["n"],2*M,d)
    sigma_as=sampling(ass["n"],2*M,d)
    rho=sampling(ass["n"],1,d)
    hy=F(1,2*q) if spec.mode=="regression" and spec.mechanism=="geometric" else F(0)
    by=2*hy-hy*hy
    # Selection uses only the reduced objective (T cancels). F.3 controls
    # the loss difference without doubling the single-risk correction.
    training_upper=2*(sigma_tr+eta_tr)+2*hy
    class_lo=clip(best_est-eta_as-rho-by)
    class_hi=clip(best_est+eta_as+sigma_as+by)
    fit_lo=clip(fit_est-eta_as-rho-by)
    fit_hi=clip(fit_est+eta_as+rho+by)
    deriv=dict(failure=failure,descriptions=size,training_noise_radius=t_tr,
               assessment_noise_radius=t_as,training_sigma=str(sigma_tr),training_eta=str(eta_tr),
               training_e=str(sigma_tr+eta_tr),optimization_tolerance="0",
               training_reduced_objective=trained["objective"],
               training_upper_unclipped=str(training_upper),
               shared_second_moment=str(total),fitted_noisy_risk=str(fit_est),
               minimum_noisy_risk=str(best_est),assessment_minimizer=assessed,
               assessment_eta=str(eta_as),assessment_sigma=str(sigma_as),
               rho=str(rho),target_rounding=str(hy),single_risk_correction=str(by),
               family_lower_eq23=str(class_lo),fitted_upper_eq23=str(fit_hi))
    if spec.layout=="leaves" and q==1:
        # Appendix B.4. Shift every signed count on the same simultaneous
        # noise event before optimizing. No further access or failure budget.
        shifted=[]
        for sign in (-1,1):
            table=[[a+sign*t_as,b+sign*t_as] for a,b in ass["pairs"]]
            best=optimize(table,spec.max_leaves,spec.grid,spec.max_outputs,spec.ratio,catalog=spec.catalog)
            shifted.append(F(best["objective"])/ass["n"])
        moments,_,_=_loss_info(model)
        rad=sum(1-2*mu+2*nu for mu,nu in moments)*F(t_as,ass["n"])
        fit_hi=min(fit_hi,clip(fit_est+rad+rho+by))
        fit_lo=max(fit_lo,clip(fit_est-rad-rho-by))
        class_lo=max(class_lo,clip(shifted[0]-rho-by))
        class_hi=min(class_hi,clip(shifted[1]+sigma_as+by))
        deriv["refinement"]={"fitted_error":str(rad),"shifted_minima":list(map(str,shifted))}
    # The attainable range is public given the fitted head. Projection can
    # tighten the endpoints without any new confidence allocation.
    _,a,b=_loss_info(model)
    fit_lo=min(b,max(a,fit_lo,class_lo))
    fit_hi=max(a,min(b,fit_hi))
    class_hi=min(class_hi,fit_hi)
    if class_lo>class_hi or fit_lo>fit_hi:
        # Inconsistent projected intervals can only occur outside the joint event.
        # Preserve a conservative fallback rather than publishing an empty interval.
        class_lo,class_hi,fit_lo,fit_hi=F(0),b,a,b
        deriv["fallback"]="Conflicting endpoints. Using deterministic risk range."
    opt=optimum_record(spec,class_lo,class_hi,fit_hi,training_upper)
    opt["separate_upper"]=str(clip(fit_hi-class_lo))
    if spec.gain is not None:
        # The root-only family is a predeclared subset. Reuse the uniform
        # event for both baseline endpoints, with no extra data access.
        root=st.solve(ass,leaves=tree.leaves,Q=q,layout=spec.layout,leaf_cap=1,
                      grid=spec.grid,outputs=spec.max_outputs,ratio=spec.ratio,catalog=spec.catalog)
        root_est=total+F(root["objective"])
        error=sigma_as+eta_as+by
        lb,ub=clip(root_est-error),clip(root_est+error)
        # Width guarantees are conditional on the same joint event.
        widths=None
        if "fallback" not in deriv:
            w=class_widths(sigma=sigma_as,eta=eta_as+by,rho=rho)
            widths=gain_widths(baseline_minus=2*error,baseline_plus=2*error,
                               candidate_minus=w["minus"],fitted_plus=w["minus"],
                               train_excess=training_upper)
        comparison=compare(baseline_lower=lb,baseline_upper=ub,candidate_lower=class_lo,
                           fitted_upper=fit_hi,gain=spec.gain,failure=1-spec.confidence,widths=widths)
        opt["baseline"]=dict(comparison,name="Best one-leaf predictor in the catalog",
                             lower=str(lb),upper=str(ub),benchmark="finite")
        deriv["baseline_noisy_minimum"]=str(root_est)
    return _finish(spec,tree,model,e,fit_lo,fit_hi,fit_est,opt,deriv)
