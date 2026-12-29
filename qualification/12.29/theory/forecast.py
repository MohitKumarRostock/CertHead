"""Exact prediction of the eight internal challenges using the published equations only.

This file never imports or opens a CertHead package, a software result or a held exercise.
Usage: python -ISB forecast.py   (reads cases.json next to this file)
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb, prod
from pathlib import Path
import json


def require(value):
    if not value:
        raise ValueError("Scope or consistency condition failed")


def vectors(n):
    return product((0, 1), repeat=n)


def tickets(z, fixed):
    """Instruction probability numerators out of 10,240."""
    row0 = [1024 if fixed else 781, 499, 376, 304, 256]
    row1 = [3124, 1996, 1504, 1216, 1024]
    return tuple((row0, row1)[t][sum(z)-t] for t in z)


def actions(z):
    if len(z) == 5:
        pick = tickets(z, False)
    else:
        # Batch selection cancels the factor two in the within-batch draw.
        pick = tickets(z[:5], True) + tickets(z[5:], True)
    require(sum(pick) <= (5120 if len(z) == 5 else 10240))
    require(len(z) == 5 or sum(pick) == 10240)
    return pick + (10240 - sum(pick),)


def flip(z, i):
    return z[:i] + (1-z[i],) + z[i+1:]


def privacy(n):
    table = {z:actions(z) for z in vectors(n)}
    count = zeros = tight = 0
    for z, left in table.items():
        for j in range(n):
            for a,b in zip(left,table[flip(z,j)],strict=True):
                require(a <= 4*b)
                count += 1
                zeros += int(a == b == 0)
                tight += int(0 < a == 4*b)
    require(tight > 0)
    return dict(ordered_inequalities=count,both_zero=zeros,tight_positive=tight,max_ratio=4)


def message_privacy():
    # Report numerators over 5**5. A shared instruction mass cancels for each report.
    law = {(x,z):4**sum(a==b for a,b in zip(x,z,strict=True)) for x in vectors(5) for z in vectors(5)}
    count = tight = 0
    for (x,z),mass in law.items():
        for i in range(5):
            other=law[flip(x,i),z]
            require(mass <= 4*other)
            count += 1
            tight += int(mass == 4*other)
    require(tight > 0)
    return dict(ordered_report_inequalities=count,tight_positive=tight,max_ratio=4)


def region(row):
    if len(row) == 2:
        return [row[1]]
    N,n,r = row
    # Enumerate every feasible total using an integer tail comparison.
    return [k for k in range(r,N-n+r+1)
            if 40*sum(comb(k,j)*comb(N-k,n-j) for j in range(r+1))>comb(N,n)]


@lru_cache(None)
def transitions(m, fixed):
    """Average exact report-vector probabilities over latent companion access bits."""
    out = {}
    for absent in (0,1):
        for z in vectors(5):
            mass = F(0)
            for rest in vectors(4):
                state = (absent,) + rest
                n = sum(rest)
                likelihood = prod(4 if a==b else 1 for a,b in zip(state,z,strict=True))
                mass += m**n*(1-m)**(4-n)*F(likelihood,5**5)
            selection = F(tickets(z,fixed)[0],10240)
            for call,prob in enumerate((1-selection,selection)):
                key = (absent,z[0],call)
                out[key] = out.get(key,0) + mass*prob
    for i in (0,1):
        require(sum(v for (a,_,_),v in out.items() if a==i)==1)
    return out


@lru_cache(None)
def position(e,m,g,score,fixed):
    """Per-position mean of primary failure, loss, calls, uncalled failure, correction, harm."""
    vals = [F(0)]*6
    pairs = {(1,1):g,(0,1):m-g,(1,0):m-g,(0,0):1-2*m+g}
    for (absent,report,call),weight in transitions(m,fixed).items():
        for backup,error in vectors(2):
            mass = pairs[absent,backup]*weight*(e if error else 1-e)
            y,w = (absent or error),(backup or error)
            change = report*call*(y-w)
            atom = [y,(score[report]-y)**2,call,(1-call)*y,max(0,change),max(0,-change)]
            vals=[t+mass*a for t,a in zip(vals,atom,strict=True)]
    return tuple(vals)


def measure(data,counts):
    m = F(data['parameters']['miss'])
    g = F(data['parameters']['common_max'])
    eta = F(data['delay'])
    t = tuple(F(q,4) for q in data['decoder']['ticks'])
    sites = [position(F(k,row[0]),m,g,t,data['schedule']=='blocks')
             for k,row in zip(counts,data['counts'],strict=True)]
    margins = []
    for s in (F(1,4), F(3,4)):
        p,loss,c,x,correction,harm = [(1-s)*a+s*b for a,b in zip(*sites,strict=True)]
        # Verify that delaying all allowed call mass cannot exhaust corrections even at
        # the least favorable common-missing corner. This makes all tested objectives
        # affine in the group share at that corner for these eight cases.
        require(0 < c <= F(1,10) and correction > c*eta)
        final = p-correction+harm+eta*c
        for price in (0,1):
            primary = p+F(price,100)
            alternative = p+F(price,50)
            deployed = final+F(1,250)+F(price,100)+c*F(price,50)
            margins.append(dict(loss=F(1,5)-loss,uncalled=(1-c)/5-x,call=c,
                                primary=primary-deployed,alternative=alternative-deployed,
                                overall=F(1,5)-final,gross=p-final))
    return {key:min(m[key] for m in margins) for key in margins[0]}


def passes(key,val):
    return val>=0 if key=='loss' else val>0


def forecast(data):
    ranges = [region(row) for row in data['counts']]
    totals = [measure(data,counts) for counts in product(*ranges)]
    keys = ['loss','uncalled','primary','alternative','overall']
    all_per = [all(passes(k,t[k]) for t in totals) for k in keys]
    none_per = [not any(passes(k,t[k]) for t in totals) for k in keys]
    supported = sum(all(passes(k,t[k]) for k in keys) for t in totals)
    base = 'supported' if all(all_per) else 'violated' if any(none_per) else 'unresolved'
    joint = 'all' if supported==len(totals) else 'some' if supported else 'none'
    return dict(decision=base,status=joint,qualifying=supported,total=len(totals),
                regions=[[v[0],v[-1]] for v in ranges],low=totals[0],high=totals[-1])


def run():
    cases = json.loads(Path(__file__).with_name("cases.json").read_text("utf-8"))
    return dict(results={name:forecast(case['data']) for name,case in cases.items()},
                privacy=dict(ordinary=privacy(5),blocks=privacy(10),reports=message_privacy()),
                external_replication=False,operating_permission=False,field_validation=False)


if __name__=='__main__':
    print(json.dumps(run(),indent=2,sort_keys=True,default=str))
