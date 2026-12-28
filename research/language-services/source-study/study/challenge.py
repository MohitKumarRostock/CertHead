from dataclasses import replace
def probe(ix,t,g):
    orig=(ix.doc,ix.rev,ix.scope,t)
    a=g.panels[0]
    tests=[
      (*orig,replace(g,doc='wrong')),
      (ix.doc,'stale',ix.scope,t,g),
      (ix.doc,ix.rev,'wrong scope',t,g),
      (*orig,replace(g,task=t+'x')),
      (*orig,replace(g,rows=g.rows[:-1])),
      (*orig,replace(g,rows=((g.rows[0][0],'changed unit'),)+g.rows[1:])),
      (*orig,replace(g,panels=g.panels[:-1])),
      (*orig,replace(g,panels=g.panels+(a,))),
      (*orig,replace(g,panels=(replace(a,start=a.start+1),)+g.panels[1:])),
      (*orig,replace(g,panels=(replace(a,payload=a.payload[:len(a.payload)//2]),)+g.panels[1:])),
    ]
    return sum(int(ix.accept(*x)) for x in tests),len(tests)
