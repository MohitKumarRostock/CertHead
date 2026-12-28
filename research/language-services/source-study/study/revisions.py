"""Exploratory comparison of published sources with a common model number."""
import re,sys,itertools,csv
from pathlib import Path
from collections import Counter
from functools import lru_cache
from dataclasses import replace
from lxml import html
sys.path.insert(0,str(Path(__file__).resolve().parent))
from frame import cases,manuals
from service import Index,normal
@lru_cache(None)
def panel(raw):
    return normal(html.fromstring(raw.decode('utf-8')))
def compare(folder):
    books=[]
    for m,z in manuals(folder):
        models=set(re.findall(r'Model No\. ([^| ]+?)-Serial',m['models']))
        assert models and len(models)==len(m['models'].split('|'))
        items={t:(j,{v for k,v in rows},s,ok) for j,(t,rows,i,s,ok) in enumerate(cases(z),1)}
        books.append((models,Index(m,z),items))
    for (a,x,X),(b,y,Y) in itertools.combinations(books,2):
        if not a&b:continue
        C=Counter()
        for t in sorted(X.keys()&Y.keys()):
            C['shared']+=1
            i,I,S,ok=X[t];j,J,T,valid=Y[t]
            if I!=J:
                C['interval_change']+=1
                continue
            if not (ok and valid):
                C['incomplete']+=1
                continue
            C['eligible']+=1
            g=x.propose(t);h=y.propose(t)
            assert g and h
            key=y.doc,y.rev,y.scope,t
            assert y.accept(*key,h) and not y.accept(*key,g)
            C['stale_rejected']+=1
            if tuple(panel(v[-1]) for v in S)!=tuple(panel(v[-1]) for v in T):
                C['text_change']+=1
                # Also substitute the first side's payloads while keeping the second key.
                if len(S)==len(T):
                    r=replace(h,panels=tuple(replace(p,payload=s[-1]) for s,p in zip(S,h.panels)))
                    assert not y.accept(*key,r)
                    C['swap_rejected']+=1
        yield {'id1':x.doc,'id2':y.doc,'models_shared':len(a&b),**{k:C[k] for k in 'shared interval_change incomplete eligible text_change stale_rejected swap_rejected'.split()}}
if __name__=='__main__':
    rows=list(compare(sys.argv[1]))
    writer=csv.DictWriter(sys.stdout,fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
