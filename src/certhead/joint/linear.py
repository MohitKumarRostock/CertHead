"""Exact linear optimization for small bounded models. Apache-2.0, CertHead Phase 12.39.
maximize c'x under Ax<=b, x>=0. A feasible optimum includes primal and dual
witnesses. The verification procedure uses only matrix-vector products.
"""
import re
from fractions import Fraction as F

def require(ok,why):
    if not ok: raise ValueError(why)

def dot(a,b):
    return sum((x*y for x,y in zip(a,b,strict=True) if x and y),F(0))

def check(A,b,c,x,y):
    require(len(x)==len(c) and len(y)==len(b)==len(A),"Witness dimensions")
    require(all(v>=0 for v in x+y),"Witness sign")
    require(all(dot(r,x)<=v for r,v in zip(A,b)),"Primal constraints")
    require(all(dot(col,y)>=v for col,v in zip(zip(*A),c,strict=True)),"Dual constraints")
    value=dot(c,x)
    require(value==dot(y,b),"Duality gap")
    return value

def maximize(A,b,c):
    """One artificial column, followed by Bland's rule. None signals infeasibility."""
    m,n=len(b),len(c)
    require(m and n and len(A)==m and all(len(r)==n for r in A),"Matrix shape")
    a=n+m
    base=list(range(n,n+m))
    free=list(range(n))+[a]
    rows=[list(map(F,r))+[F(-1),F(d)] for r,d in zip(A,b)]
    rows+=[[-F(t) for t in c]+[F(0),F(0)],[F(0)]*n+[F(1),F(0)]]
    def pivot(i,j):
        d=rows[i][j]
        t=rows[i]=[v/d for v in rows[i]]
        t[j]=1/d
        active=[(k,v) for k,v in enumerate(t) if v and k!=j]
        for l,r in enumerate(rows):
            if l==i or not r[j]:continue
            u=r[j]
            for k,v in active:r[k]-=u*v
            r[j]=-u*t[j]
        base[i],free[j]=free[j],base[i]
    def phase(o):
        while True:
            j=min((j for j,v in enumerate(free) if v!=a and rows[o][j]<0),
                  key=lambda j:free[j],default=None)
            if j is None:return
            i=min((i for i in range(m) if rows[i][j]>0),
                  key=lambda i:(rows[i][-1]/rows[i][j],base[i]),default=None)
            require(i is not None,"Unbounded optimization")
            pivot(i,j)
    i=min(range(m),key=lambda i:rows[i][-1])
    if rows[i][-1]<0:
        pivot(i,n)
        phase(m+1)
        if rows[m+1][-1]<0:return None
        require(rows[m+1][-1]==0,"Auxiliary objective")
        if a in base:
            i=base.index(a)
            j=min((j for j in range(n+1) if rows[i][j]),key=lambda j:free[j],default=None)
            if j is not None:pivot(i,j)
    phase(m)
    x,y=[F()]*n,[F()]*m
    for i,k in enumerate(base):
        if k<n:x[k]=rows[i][-1]
    for j,k in enumerate(free):
        if n<=k<a:y[k-n]=rows[m][j]
    require(check(A,b,c,x,y)==rows[m][-1],"Objective")
    return x,y

class Form(tuple):
    """Coefficients followed by a constant."""
    def __add__(self,other):
        if isinstance(other,Form):return Form(a+b for a,b in zip(self,other,strict=True))
        return Form((*self[:-1],self[-1]+other))
    __radd__=__add__
    def __neg__(self):return Form(-a for a in self)
    def __sub__(self,other):return self+(-other)
    def __rsub__(self,other):return (-self)+other
    def __mul__(self,k):return Form(a*k for a in self)
    __rmul__=__mul__
    def __truediv__(self,k):return self*F(1,k)
    def at(self,x):return dot(self[:-1],x)+self[-1]

class Program:
    def __init__(self,n):
        self.n=n
        self.var=[Form(F(i==j) for i in range(n+1)) for j in range(n)]
        self.zero=self.var[0]*0
        self.A,self.b,self.names=[],[],[]
    def le(self,value,bound,name):
        row=self.zero+value-bound
        self.A.append(row[:-1])
        self.b.append(-row[-1])
        self.names.append(name)
    def maximize(self,obj,witness=None):
        goal=self.zero+obj
        c=goal[:-1]
        if witness is None:
            pair=maximize(self.A,self.b,c)
            if pair is None:return None
            x,y=pair
        else:
            require(type(witness) is dict and type(witness.get('dual')) is dict and type(witness.get('primal')) is list,"Malformed witness")
            def exact(s):
                require(type(s) is str and 1<=len(s)<=4096 and re.fullmatch(r"[0-9]+(?:/[1-9][0-9]*)?",s),"Witness number")
                v=F(s)
                require(str(v)==s,"Noncanonical witness")
                return v
            x=list(map(exact,witness['primal']))
            y=[exact(witness['dual'].get(key,'0')) for key in self.names]
        value=check(self.A,self.b,c,x,y)+goal[-1]
        return value,x,dict(primal=list(map(str,x)),dual={k:str(v) for k,v in zip(self.names,y) if v})
