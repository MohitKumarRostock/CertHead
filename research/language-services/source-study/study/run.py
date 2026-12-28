"""Compare compiled pointer sets with a separate parser. All artifacts are numeric."""
import csv,sys,json
from pathlib import Path
from time import process_time_ns as timer
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rank import lexical,neural,encode
from frame import cases,manuals
from service import Index,digest
from challenge import probe

def run(folder,model,out):
    work=[];strings=set();timing=Counter()
    for m,z in manuals(folder):
        ref=cases(z)
        start=timer()
        try:ix=Index(m,z)
        except (IndexError,KeyError,ValueError):ix=None
        timing['parse_index']+=timer()-start
        tasks=[r[0] for r in ref]
        headings=[s.heading for s in ix.sections] if ix else []
        if headings:strings.update(tasks+headings)
        work.append((m,ix,ref,tasks,headings))
    unique=sorted(strings)
    E=dict(zip(unique,encode(model,unique,timing)))
    timing['unique_strings']=len(unique)
    def query(ix,t,key,rank):
        g=ix.propose(t,rank)
        return g if ix.accept(*key,g) else None
    seen_tasks={};seen_titles={};seen_sections={}
    def anonymous(d,x):return d.setdefault(x,len(d)+1)
    with (out/'cases.csv').open('x') as f,(out/'segments.csv').open('x') as o:
        writer=csv.writer(f,lineterminator='\n');span=csv.writer(o,lineterminator='\n')
        writer.writerow('doc q task_id rows panels reference service titles depth_m depth_l mini lexical direct corrupt accepted_corrupt'.split())
        span.writerow('doc q start end title_id section_id size alerts paragraphs'.split())
        for m,ix,ref,tasks,heads in work:
            if ix and heads:
                s=timer();lex=lexical(tasks,heads).tolist();timing['lexical']+=timer()-s
                s=timer();mini=neural(tasks,heads,E).tolist();timing['neural_rank']+=timer()-s
            for no,(t,rows,ids,secs,eligible) in enumerate(ref):
                key=(m['id'],m['sha256'],m['models'],t)
                def judge(g):
                    if g is None:return 'R'
                    ok=(g.doc,g.revision,g.scope,g.task)==key and g.rows==rows and eligible
                    ok=ok and tuple((a.start,a.end,a.heading,a.payload) for a in g.panels)==secs
                    return 'G' if ok else 'B'
                bad=n=0;states=['R']*3;depth=[0,0]
                if ix and heads:
                    states=[]
                    for j,order in enumerate([mini[no],lex[no],None]):
                        if j<2 and eligible:
                            positions=[order.index(k)+1 for k in range(len(heads)) if any(s[0]==ix.sections[k].start for s in secs)]
                            depth[j]=max(positions) if len(positions)==len(ids) else -1
                        rank=order[:5] if order else None
                        start=timer()
                        g=query(ix,t,key,rank)
                        timing[('query_mini','query_lexical','query_direct')[j]]+=timer()-start
                        states.append(judge(g))
                    if g is not None:bad,n=probe(ix,t,g)
                writer.writerow([m['id'],no+1,anonymous(seen_tasks,t),len(rows),len(ids),int(eligible),int(ix is not None),len(heads),*depth,*states,n,bad])
                for a,b,h,data in secs:
                    alerts=sum(data.count(('>'+x+'<').encode()) for x in ('Caution','Warning','Danger'))
                    span.writerow([m['id'],no+1,a,b,anonymous(seen_titles,h),anonymous(seen_sections,digest(data)),len(data),alerts,data.count(b'<p>')])
    with (out/'timing.json').open('x') as f:json.dump(dict(timing),f,indent=2,sort_keys=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
