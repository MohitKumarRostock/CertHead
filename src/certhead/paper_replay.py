"""Deterministic arithmetic audit of Tables 1–6, arXiv:2612.36569v1.

Run from an extracted source tree. No training data, new samples, or noise draws.
The reference optimizer below lists pruning shapes and uses direct response losses.
"""
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product, combinations_with_replacement
import json
from math import isqrt
from pathlib import Path


PIN = 'a226ffd1658ec82a7e69646fc3574194b48de9bf6e10d3ae46f34180b6adc789'
UNIT = 42000  # multiple of 100(k+3) for 1 <= k <= 4
H = F(1,400)


def _check(ok,what):
    if not ok:
        raise ArithmeticError('Paper replay mismatch: '+what)


def _source(path):
    raw=path.read_bytes()
    _check(sha256(raw).hexdigest()==PIN,'released fixture')
    return json.loads(raw)


def _exp(x,k=96):
    term=value=F(1)
    for i in range(1,k+1):
        term*=F(x,i)
        value+=term
    return value


def _noise(b,p,t,delta):
    _check(2*p*b**(t+1) <= delta*(1+b),'geometric tail')


def _catalog(step=1,outputs=4):
    return [b for k in range(1,outputs+1)
            for b in combinations_with_replacement(range(0,11,step),k)]


@lru_cache(None)
def _cases(book):
    return tuple(tuple(sum((4 if j==z else 1)*(v-10*y)**2
                           for z,v in enumerate(book))*(UNIT//(100*(3+len(book))))
                       for y in (0,1)) for j in range(len(book)))


def _prunings(v=1):
    yield (v,)
    if v<8:
        for a in _prunings(v*2):
            for b in _prunings(v*2+1):
                if len(a+b)<=4:
                    yield a+b


SHAPES=tuple(sorted(_prunings(),key=len))
CELLS={v:range((v*8)//(1<<(v.bit_length()-1))-8,((v+1)*8)//(1<<(v.bit_length()-1))-8)
       for v in range(1,16)}


def _aggregate(pairs):
    return [tuple(sum(pairs[i][y] for i in CELLS[v]) for y in (0,1)) for v in range(1,16)]


def _finite():
    from .optimizer import optimize
    books=_catalog(2)+[(5,)]
    pairs=[(1,0),(1,0),(0,2),(0,0),(2,0),(0,0),(0,1),(0,1)]
    nodes=[None]+_aggregate(pairs)
    count=0
    best=[10*UNIT]*4
    perturbed=[]
    for book in books:
        loss=_cases(book)
        costs=[None]+[[a*x+b*y for x,y in loss] for a,b in nodes[1:]]
        for vs in SHAPES:
            s=len(vs)
            for indices in product(range(len(book)),repeat=s):
                val=sum(costs[v][j] for v,j in zip(vs,indices))
                count+=1
                best[s-1]=min(best[s-1],val)
                if s==2:
                    perturbed.append(val+loss[indices[0]][1]-UNIT)
    risks=[F(min(best[:i]),8*UNIT) for i in range(1,5)]
    _check(risks==[F(1,4),F(1,4),F(57,250),F(4,25)] and count==208509,'Table 1')
    for i,expected in enumerate(risks,1):
        val=optimize(pairs,i,10,4,4,catalog=books)['objective']
        _check(F(val)==8*expected,'finite-law optimizer')
    common=F(min(perturbed),8*UNIT)
    different=common+F(1,8)
    _check(common==F(31,200) and different==F(7,25) and common<risks[0]<different,'shared second moment')
    return dict(descriptions=count,minimum_risks=list(map(str,risks)),
                perturbed_T_shared=str(common),perturbed_T_incorrect=str(different))


def _work():
    books=_catalog(2)+[(5,)]
    results=[]
    for depth,cap in [(3,4),(10,4),(10,16)]:
        shapes={1:1}
        pairs=1<<depth
        alloc=0
        for level in range(1,depth+1):
            tmp={1:1}
            for i in shapes:
                for j in shapes:
                    if i+j<=cap:
                        alloc+=1<<(depth-level)
                        tmp[i+j]=tmp.get(i+j,0)+shapes[i]*shapes[j]
            shapes=tmp
            pairs+=len(tmp)<<(depth-level)
        descriptions=sum(shapes[i]*len(book)**i for i in shapes for book in books)
        results.append([((2<<depth)-1)*sum(map(len,books)),alloc*len(books),pairs,descriptions])
    _check(results==[[10815,3780,28,208509],[1475887,643860,4092,208509],
                     [1475887,3200400,6128,4233919546631910653]],'Table 2')
    s,t,r,z=F(35,4096),F(9,2048),F(11,2048),F(729,131072)
    _check(_exp(2*131072*s*s)>=2*208500*250 and _exp(2*131072*r*r)>=500,
           'Eq. 40 sampling')
    _check(_exp(t*131072/64)>=30*250 and _exp(z*131072/81)>=31*250,'Eq. 40 noise')
    upper=F(4,25)+F(1,100)+2*(s+t+r+z)
    _check(upper==F(356753,1638400) and upper<F(22,100),'Eq. 41')
    _noise(F(15,16),31,160,F(1,200))
    _check(_exp(F(2*10**6,320**2))>=2*208509*200,'integer sampling')
    err=F(1,320)+F(9*160,10**6)
    _check(err==F(913,200000),'integer error')
    return dict(work=results,eq41=str(upper),integer_error=str(err))


def _kernel():
    a,b=F(3,2),F(1,2**49)
    values=[]
    for i in range(15):
        x=F(2)**(7*i-49)
        w0=(a-b*x)/(a*a-b*b)
        w1=(a*x-b)/(a*a-b*b)
        y=7*w1/(w0+w1)
        _check(w0+w1>0 and y==7*(a*x-b)/((a-b)*(1+x)),'Eq. 49')
        values.append(y)
    for i in range(0,15,2):
        for j in range(1,15,2):
            _check((i<=j)==(values[i]<=values[j]),'reconstructed split')
    return dict(matrix_identities=15,predicates=56)


def _sim(data):
    # Coefficients have denominator 500. Preserve book-first order of the simulation.
    desc=[]
    for b in _catalog(outputs=2):
        costs=[(x//84,y//84) for x,y in _cases(b)]
        for v in costs:
            desc.append(v+v)
        for v,w in product(costs,repeat=2):
            desc.append(v+w)
    _check(len(desc)==418,'synthetic family size')
    costs=list(dict.fromkeys(desc))
    def scores(a,b,c,d):
        return [a*i+b*j+c*k+d*l for i,j,k,l in costs]
    risk=scores(32500,17500,17500,32500)
    weak=costs.index((125,)*4)
    strong=risk.index(min(risk))
    _check(F(risk[strong],50000000)==F('0.242'),'synthetic optimum')
    dist=[[sum(abs(x-y) for x,y in zip(c,d)) for d in costs] for c in costs]
    _noise(F(2,3),4,15,F(1,100))
    _check(_exp(F(53,10))>200,'sampling log')
    rows=[]
    for n in (50,200,1000,5000,20000,50000):
        x=F((100001-n)*53*10**12,100000*20*n)
        s=isqrt(x.numerator//x.denominator)
        s+=int(s*s<x)
        omega=15*10**6+n*s
        T=500*n*10**6//400
        def bound(i,vals):
            return max((vals[i]-v)*10**6+omega*d for v,d in zip(vals,dist[i]))
        va=[]
        train=[0,0,0]
        for mixed in data[str(n)]:
            ass=scores(*mixed[:4])
            tr=scores(*mixed[4:])
            fit=ass.index(min(ass))
            _check(risk[tr.index(min(tr))]==risk[strong],'synthetic training')
            b0,b1,b2=[bound(i,ass) for i in (weak,strong,fit)]
            _check((min(b0,b2)>=T)==(min(b1,b2)>=T),'two-anchor branches')
            for h,B in enumerate((b0,b1)):
                selected=(weak,strong)[h] if B<=b2 else fit
                _check(min(B,b2)>=T or risk[selected]==risk[strong],'rule 2 risk')
            train[0]+=int(b0>=T)
            train[1]+=int(b1>=T)
            train[2]+=int(min(b0,b2)>=T)
            va.append(risk[fit])
        _check(len(va)==1000,'synthetic replicates')
        mean=F(sum(va),1000*50000000)
        se2=F(1000*sum(i*i for i in va)-sum(va)**2,1000**2*999*50000000**2)
        scaled=se2*10**16
        root=isqrt(scaled.numerator//scaled.denominator)
        se=root+int(4*scaled>=(2*root+1)**2)
        rows.append([n,round(mean*10**6),se,*train,n+(100000-n)*train[2]//1000])
    _check(rows==[[50,259166,70694,1000,1000,1000,100000],[200,244594,10560,1000,1000,1000,100000],
                  [1000,242094,1948,1000,1000,1000,100000],[5000,242000,0,1000,127,127,17065],
                  [20000,242000,0,1000,0,0,20000],[50000,242000,0,1000,0,0,50000]],'Table 3')
    return dict(paired_replicates=6000,columns=['n','mean_ppm','se_1e8','rule0_weak_runs',
                    'rule0_strong_runs','rule2_runs','mean_records'],rows=rows)


def _best(nodes,objective):
    # Explicitly compare every shape, choosing independent actions on its nodes.
    winners={}
    for book in _catalog():
        costs=_cases(book)
        choices=[None]+[min((objective(v,a,b,x,y),j) for j,(x,y) in enumerate(costs))
                        for v,(a,b) in enumerate(nodes,1)]
        for shape in SHAPES:
            cap=1 if len(shape)==1 else 2 if len(shape)==2 else 4
            value=sum(choices[v][0] for v in shape)
            rank=(value,len(shape),len(book),book)
            if cap not in winners or rank<winners[cap][0]:
                winners[cap]=(rank,[(v,choices[v][1]) for v in shape])
    return {cap:min(winners[k] for k in winners if k<=cap) for cap in (1,2,4)}


def _fit(rows):
    return _best(rows if len(rows)==15 else _aggregate(rows),
                 lambda v,a,b,x,y:a*x+b*(y-UNIT if len(rows)==15 else y))


def _rows(fit):
    return [_cases(fit[0][3])[j] for v,j in fit[1] for _ in CELLS[v]]


def _law(fit):
    book=fit[0][3]
    return [tuple((t,F(book.count(t)+3*(book[j]==t),len(book)+3)) for t in sorted(set(book)))
            for v,j in fit[1] for _ in CELLS[v]]


def _public(fit):
    return dict(ticks=list(fit[0][3]),segments=[[CELLS[v].start,CELLS[v].stop,j] for v,j in fit[1]])


def _eight(val):
    x=F(val)*10**8
    _check(x.denominator==1,'exact eight-place endpoint')
    return f'{int(x)//10**8}.{int(x)%10**8:08d}'


def _covertype(data,anchors):
    from .statistics import solve
    _noise(F(8,9),32,74,F(1,200))
    _noise(F(32,33),60,305,F(1,200))
    _check(_exp(400000*F(70185,16777216)**2)>=900,'population sampling tail')
    rows=[]
    leaves=[]
    for i in (0,1):
        runs=[]
        all_fits=[]
        for mode,delta in [('all_nodes',9*305),('finest',8*74)]:
            train=data['training_'+mode][i]
            test=data['assessment_'+mode][i]
            fit=_fit(train)
            reference=_fit(test)
            all_fits.append(fit)
            for cap in (1,2,4):
                _check(_law(fit[cap])==_law(anchors[i][cap]),'Table 5 decoded laws')
            node=mode=='all_nodes'
            raw=solve(dict(n=200000,pairs=train,T=None),leaves=8,Q=1,layout='nodes' if node else 'leaves',
                      leaf_cap=4,grid=10,outputs=4,ratio=4)
            tr_center=0 if node else sum(b for a,b in train)
            _check(F(raw['objective'])*200000+tr_center==F(fit[4][0][0],UNIT),'Covertype fit')
            base=data['assessment_all_nodes'][0][0][1]*UNIT if node else 0
            if node:
                loss=base+sum(test[v-1][0]*_cases(fit[4][0][3])[j][0]+
                              test[v-1][1]*(_cases(fit[4][0][3])[j][1]-UNIT) for v,j in fit[4][1])
            else:
                loss=sum(a*x+b*y for (a,b),(x,y) in zip(test,_rows(fit[4])))
            runs.append([_eight(F(center+sign*delta*UNIT,200000*UNIT))
                         for center in (loss,base+reference[4][0][0]) for sign in (-1,1)])
        refined=[]
        for sign in (-1,1):
            shifted=[(a+sign*74,b+sign*74) for a,b in test]
            optimal=_fit(shifted)
            loss=sum(a*x+b*y for (a,b),(x,y) in zip(shifted,_rows(fit[4])))
            _check(loss==optimal[4][0][0],'Table 4 shifted minimum')
            refined.append(_eight(F(loss,200000*UNIT)))
            if i==1 and sign==-1:
                _check(_eight(F(optimal[2][0][0],200000*UNIT))=='0.23949340','Appendix B.1')
        runs.append(refined*2)
        rows.append(runs)
        leaves.extend([[len(fits[k][1]) for fits in [anchors[i],all_fits[1],all_fits[0]]]
                       for k in (1,2,4)])
    _check(leaves==[[1,1,1],[2,2,2],[2,2,4],[1,1,1],[2,2,2],[3,3,4]],'Table 5')
    for row,ref in zip(rows[0]+rows[1],[
        '21399801 24144801','22476178 23068178','22609378 22934978',
        '21900930 24645930 21862905 24607905','22951052 23543052','23081588 23412516']):
        expected=['0.'+x for x in ref.split()]
        _check(row==expected*(4//len(expected)),'Table 4')
    return rows,leaves


def _prospective(data,anchors):
    from .paired import paired_rules
    _noise(F(4,5),32,36,F(1,100))
    _check(_exp(200000*F(187,50000)**2/F(61013,161012),15)>1600,'Serfling tail')
    target=[]
    # Published paired upper endpoints on the grid, in 10^-8 units.
    expected={0:{36:(0,0,0),410:(0,237996,353608)},1:{36:(0,0,0),410:(0,384054,436218)}}
    expected_sep={0:{36:(538000,566800,566800),410:(3530000,3858000,3858000)},
                  1:{36:(538000,549520,571984),410:(3530000,3666738,3917040)}}
    for tree,counts in enumerate(data['prospective']):
        trained=_fit(counts)
        for cap in (1,2,4):
            _check(_law(trained[cap])==_law(anchors[tree][cap]),'Section 9.7 decoded laws')
        for width in (36,410):
            shifted=_fit([(a-width,b-width) for a,b in counts])
            for cap in (1,2,4):
                public=anchors[tree][cap]
                anchor=_rows(public)
                # Compare coefficient differences at each original cell before summing.
                def maximum(direction):
                    def obj(v,a,b,x,y):
                        return sum((x-anchor[l][0])*counts[l][0]+(y-anchor[l][1])*counts[l][1]-
                                   direction*width*(abs(x-anchor[l][0])+abs(y-anchor[l][1]))
                                   for l in CELLS[v])
                    return _best(_aggregate(counts),obj)[cap]
                # Clipped lower endpoint is zero because this empirical optimum
                # has identical loss coefficients and the anchor itself is eligible.
                winner=maximum(1)
                best=F(-winner[0][0],100000*UNIT)
                _check(best>=0 and trained[cap][0][0]==sum(x*a+y*b for (x,y),(a,b) in zip(anchor,counts)),
                       'prospective optimal anchor')
                intervals=[_eight(F(sum(x*(a+sign*width)+y*(b+sign*width)
                    for (x,y),(a,b) in zip(anchor,counts)),100000*UNIT)) for sign in (-1,1)]
                separate=F(intervals[1])-F(shifted[cap][0][0],100000*UNIT)+H
                idx=(1,2,4).index(cap)
                _check(best*10**8==expected[tree][width][idx] and
                       separate*10**8==expected_sep[tree][width][idx],'all prospective endpoints')
                rules=paired_rules(counts,100000,width,cap,10,4,4,_public(public),F(1,100),H)
                _check(all(F(rules[name]['upper'])==best and F(rules[name]['lower'])==0
                           for name in ('public','assessment')) and
                       rules['rule0']==rules['rule2'] and not rules['rule0']['train']
                       and rules['rule2']['anchor']=='public','Theorem 6.1, Proposition 6.2')
                if tree==0 and cap==4:
                    if width==410:
                        other=_rows(winner)
                        norm=F(sum(abs(x-u)+abs(y-v) for (x,y),(u,v) in zip(anchor,other)),UNIT)
                        _check(norm==F('1.56') and best-norm*F(410,100000)==F('-0.00285992'),
                               'maximizing witness')
                    target.append(intervals+[_eight(best+H),_eight(separate)])
    _check(target==[['0.22561958','0.22878758','0.00250000','0.00566800'],
                    ['0.20916358','0.24524358','0.00603608','0.03858000']],'Table 6')
    return dict(columns=['risk_lower','risk_upper','paired','separate'],sample=target[0],pool=target[1],
                full_pool_coverage='19/20',train=False,reserve_untouched=61012,requested_gain='0.01')


def replay(path):
    data=_source(Path(path))
    anchors=[_fit(x) for x in data['public']]
    table4,table5=_covertype(data,anchors)
    return dict(source=data['source'],fixture_sha256=PIN,table1=_finite(),table2=_work(),
                table3=_sim(data['synthetic']),table4=table4,table5=table5,
                table6=_prospective(data,anchors),appendix_D=_kernel(),new_private_releases=0)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('fixture',help='Authorized copy of the v2.0 paper_counts.json')
    print(json.dumps(replay(parser.parse_args().fixture),indent=2))
