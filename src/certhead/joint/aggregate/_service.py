# Modified by the CertHead project for aggregate evaluation, Phase 12.37. See NOTICE.
from fractions import Fraction as F
from . import _direct, _envelope as env
from ._margins import check, fields, array, integer, rational, digest


def _decoder(data):
    fields(data,("ticks",) if type(data) is dict and "ticks" in data else ("fit",))
    if "ticks" in data:
        a,b = array(data["ticks"],2)
        check(integer(a,0,4)<integer(b,0,4),"Increasing ticks required")
        return [a,b],dict(origin="supplied",ticks=[a,b])
    from ...optimizer import optimize
    for row in array(data["fit"],2):
        for count in array(row,2):
            integer(count,0,10000000)
        check(sum(row)>0,"Empty fit cell")
    model = optimize(data["fit"],2,4,2,4)
    check(model["segments"]==[[0,1,0],[1,2,1]] and model["ticks"][0]<model["ticks"][1],
          "The stable optimum does not give the two ordered scores required by this rule")
    return model["ticks"],dict(origin="embedded certhead-ai 2.1.0 optimizer",fit=data["fit"],**model)


def _validate(data):
    fields(data,("source","public","form","counts","parameters","schedule","delay","decoder"))
    check(data["public"] is True and data["source"]=="public_aggregate","Public aggregates required")
    check(data["schedule"] in ("blocks","expected"),"Unknown call schedule")
    delay = rational(data["delay"])
    check(0<=delay<=1,"Delay allowance outside [0,1]")
    form = data["form"]
    check(form in ("signal","paired","sample","census"),"Unknown count form")
    par = data["parameters"]
    if form=="signal":
        fields(par,())
    else:
        fields(par,("miss","common_max"))
        m,g = rational(par["miss"]),rational(par["common_max"])
        check(0<=m<=1 and max(0,2*m-1)<=g<=m,"Infeasible joint missingness")
    for group in array(data["counts"],2):
        if form in ("paired","signal"):
            rows = [group] if form=="paired" else array(group,2)
            for row in rows:
                for cell in array(row,4):
                    integer(cell,0,10000000)
            check(sum(map(sum,rows))>0,"Empty group")
        elif form=="sample":
            N,n,x = array(group,3)
            integer(N,1,5000)
            integer(n,0,N)
            integer(x,0,n)
        else:
            N,x = array(group,2)
            integer(N,1,10000000)
            integer(x,0,N)
    return delay


def evaluate(data):
    delay = _validate(data)
    ticks,model = _decoder(data["decoder"])
    # Fixed Phase 12.22 mechanism coefficients for 1 through 5 positive reports.
    weights = (781, 499, 376, 304, 256)
    p = ["0"] + [str(F(k,2560)) for k in weights]
    q = [str(F(k,10240)) for k in weights] + ["0"]
    blocked = data["schedule"]=="blocks"
    rule = dict(bits=[0,1],mask=[0,1],p=list(p),q=list(q),ticks=ticks)
    if blocked:
        rule["q"][0] = "1/10"
    checks = _direct.check_law(rule,blocked)
    form,counts,par = data["form"],data["counts"],data["parameters"]
    if form=="signal":
        out = env.signal(rule,counts,blocked,delay)
    else:
        out = env.access(rule,counts,form,blocked,delay,F(par["miss"]),F(par["common_max"]))
    check(out["call_rate"][1]<=F(1,10),"Capacity exceeded")
    status,reason = env.decision(out["bounds"])
    privacy = dict(factor="4",epsilon="log(4)",adjacency="One assigned binary input changes.",
                   observed="All randomized bits and the resulting position or skip.",
                   instruction_factor="4",**checks)
    out.update(form=form,counts=counts,parameters=par,delay=delay,schedule=data["schedule"],
               decoder=model,rule=rule,privacy=privacy,fixed_rule_sha256=digest(rule),
               share=["1/4","3/4"],capacity=("One call per precommitted aligned block of ten."
                 if blocked else "At most one call per five, at most one tenth in expectation."))
    return status,reason,env.dump(out)
