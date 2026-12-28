from pathlib import Path
from hashlib import sha256
import csv,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'reference'))
from parse import parse
def manuals(folder):
    with (ROOT/'sources/sources.csv').open(encoding='utf-8') as f:
        rows=sorted(csv.DictReader(f),key=lambda r:r['id'])
    assert len(rows)==61
    for m in rows:
        z=(Path(folder)/(m['id']+'.html')).read_bytes()
        assert sha256(z).hexdigest()==m['sha256']
        yield m,z
def cases(z):
    summary,panels=parse(z)
    L=z.split(b'\n')
    def block(a,b):return b'\n'.join(L[a-1:b])+(b'\n' if b<len(L) else b'')
    sec=[(a,b,h,block(a,b)) for h,a,b,_ in panels]
    items={}
    for j,(v,t) in enumerate(summary,1):items.setdefault(t,[]).append((j,v))
    answers=[]
    for t,rows in items.items():
        ids=[];values=set()
        for i,(_,a,b,pairs) in enumerate(panels):
            intervals={v for v,key in pairs if key==t}
            if intervals:ids.append(i);values.update(intervals)
        ok=values==set(v for j,v in rows)
        answers.append((t,tuple(rows),tuple(ids),tuple(sec[i] for i in ids),ok))
    return answers
if __name__=='__main__':
    n=0
    for m,z in manuals(sys.argv[1]):
        try:n+=len(cases(z))
        except ValueError as e:print('ERROR',m['id'],e)
    print('frame count',n)
