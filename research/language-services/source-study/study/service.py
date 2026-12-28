"""Offline local lookup. Only the first return value of slot is the external bit."""
import re,hashlib,secrets,dataclasses
from collections import defaultdict
from lxml import html
digest=lambda z:hashlib.sha256(z).hexdigest()
normal=lambda x:' '.join(x.text_content().split())
@dataclasses.dataclass(frozen=True)
class Section:
    start:int
    end:int
    heading:str
    payload:bytes
@dataclasses.dataclass(frozen=True)
class Bundle:
    doc:str
    revision:str
    scope:str
    task:str
    rows:tuple
    panels:tuple
def endings(lines):
    stack=[];out={}
    for num,line in enumerate(lines,1):
        for tok in re.findall(br'</?div\b[^>]*>',line,re.I):
            if tok.startswith(b'</'):
                if not stack:raise ValueError('div nesting')
                out[stack.pop()]=num
            else:stack.append(num)
    if stack:raise ValueError('incomplete')
    return out
class Index:
    def __init__(self,meta,z):
        self.doc=meta['id'];self.rev=digest(z)
        if self.rev!=meta['sha256']:raise ValueError('wrong manual')
        tree=html.fromstring(z,parser=html.HTMLParser(encoding='utf-8'))
        self.scope='|'.join(normal(x) for x in tree.xpath('//*[contains(@class,"productModelSerial")]'))
        if self.scope!=meta['models'] or not self.scope:raise ValueError('wrong scope')
        L=z.splitlines(keepends=True)
        ends=endings(L)
        data=defaultdict(list);titles={}
        for item in tree.xpath('//li[@class="maintSchedBullet"]'):
            owner=item.xpath('ancestor::div[contains(concat(" ",@class," ")," contentPanel ")][./div[@class="panel-heading"]/*[self::h3 or self::h4 or self::h5 or self::h6]][1]')[0]
            h=normal(owner.xpath('./div[@class="panel-heading"]/*[self::h3 or self::h4 or self::h5 or self::h6]')[0])
            line=owner.sourceline
            titles[line]=h
            data[line].append((normal(item.xpath('ancestor::tr[1]/td[@class="maintSchedInterval"]')[0]),normal(item)))
        [main]=[i for i in titles if titles[i].startswith('Recommended Maintenance Schedule')]
        self.summary=data.pop(main)
        self.sections=[];self.occ=defaultdict(list);self.details=defaultdict(set)
        for i,first in enumerate(sorted(data)):
            last=ends[first];h=titles[first]
            self.sections.append(Section(first,last,h,b''.join(L[first-1:last])))
            for interval,task in data[first]:
                self.occ[task].append(i);self.details[task].add(interval)
        self.keys=defaultdict(list)
        for j,(interval,task) in enumerate(self.summary,1):self.keys[task].append((j,interval))
        self.required={}
        for task,rows in self.keys.items():
            if self.details[task]==set(v for j,v in rows):
                self.required[task]=tuple(sorted(set(self.occ[task])))
    def propose(self,task,order=None):
        ids=self.required.get(task)
        if ids is None:return None
        if order is not None:ids=tuple(i for i in ids if i in order)
        return Bundle(self.doc,self.rev,self.scope,task,tuple(self.keys[task]),tuple(self.sections[i] for i in ids))
    def accept(self,doc,rev,scope,task,returned):
        if (doc,rev,scope)!=(self.doc,self.rev,self.scope) or type(returned)!=Bundle:return False
        return returned==self.propose(task)
def slot(accepted,local,coin=None):
    if type(accepted)!=bool:raise ValueError('local verdict')
    if coin is None:coin=secrets.randbelow(1845)
    if type(coin)!=int or not 0<=coin<1845:raise ValueError('draw')
    bit=int(coin<(200 if accepted else 1476))
    return bit,('pending' if bit else local if accepted else 'unresolved')

def local(index,doc,revision,scope,task,ranked,coin=None):
    """Trusted local interface. ranked is a precomputed heading order, or None for direct."""
    key=(doc,revision,scope,task)
    proposal=index.propose(task,None if ranked is None else ranked[:5])
    return slot(index.accept(*key,proposal),proposal,coin)
