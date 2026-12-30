"""Reproduce the installed Workbench comparison on trusted Phase 12.37 bytes.
The host needs pip with --python. Add --chrome for a native ChromeDriver trial.
The caller checks the archive identity separately before executing this program.
CertHead project, Phase 12.37. Apache-2.0. Adapted from Phase 12.36 with AI assistance.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO
from hashlib import sha256
from urllib.request import Request,urlopen
from contextlib import contextmanager
from itertools import product
from fractions import Fraction as F
from math import prod
import argparse,json,os,platform,re,socket,subprocess,sys,time

VERSION='0.2.0rc1'
PAGE='4b21f88f79fb0cbbf95f2a382c5b618e9156c86e7a772fa999abb6c8a75de863'
COMPUTE='169fcf621bcfd58df1861b5041423f6c296af9996bbd9ca5da1d862211434b32'
COMMANDS=['certhead-unified review study.json --out verified.json','certhead-unified recheck study.json verified.json']
EXTRAS=['certhead-unified disclosure study.json --out observers.json',
        'certhead-unified check-disclosure study.json observers.json',
        'certhead-unified cost study.json --per-request 1/2000 --per-call 1/200 --out charges.json',
        'certhead-unified check-cost study.json charges.json']
LIMITS='--observer instruction_only --max-factor 17/8 --per-request 1/2000 --per-call 1/200'
JOINT=['certhead-unified certify study.json '+LIMITS+' --out joint.json',
       'certhead-unified check-certificate study.json joint.json '+LIMITS]
# Hash of the sorted two-space JSON serialization plus a line feed, RC5 examples.
EXAMPLES={'access':'e9c5ccd6395363f02b97b22cd5eefd00591326286b8a6527865e12585fca1256',
          'blocks':'818076dafac8d538372ab9b3d45a8d43107f278dfc91ddfeabae4e7b4c4a0a28'}
def key(b):return sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def raw(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode('ascii')

def factors(blocked):
    """A call to either half depends only on its own five reports.
    Enumerate this half by symmetry. Calls to the other half retain ratio one.
    Integers omit common denominators of 10240 and, after averaging, 5**5.
    """
    inputs=list(product((0,1),repeat=5))
    law={}
    for z in inputs:
        row=[([0,3124,1996,1504,1216,1024][sum(z)] if bit else
              [1024 if blocked else 781,499,376,304,256][sum(z)]) for bit in z]
        if blocked:need(sum(row)==5120,'Half block probability')
        else:row.append(10240-sum(row))
        need(min(row)>0,'Positive action required')
        law[z]=row
    hidden={s:[sum(law[z][i]*prod(4 if x==y else 1 for x,y in zip(s,z)) for z in inputs)
               for i in range(5 if blocked else 6)] for s in inputs}
    def maximum(table):
        q,x,y,j=max((F(m,n),x,y,i) for x in inputs for y in inputs if sum(a!=b for a,b in zip(x,y))==1
                    for i,(m,n) in enumerate(zip(table[x],table[y])))
        return dict(factor=str(q),first=x,second=y,action_zero_based=j)
    a,b=maximum(law),maximum(hidden)
    need(a['factor']=='4' and b['factor']==('160000/75337' if blocked else '17/8'),'Changed rule')
    return dict(conditional=a,hidden=b)
def wait_for(f):
    for i in range(150):
        v=f()
        if v:return v
        time.sleep(.1)
    raise TimeoutError('Browser observation was not reached')

@contextmanager
def browser(home):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    base='http://127.0.0.1:'+str(port)
    def request(path,data=None,method=None):
        req=Request(base+path,data=raw(data) if data is not None else None,method=method,
                    headers={'Content-Type':'application/json'})
        return json.loads(urlopen(req,timeout=45).read())['value']
    def started():
        try:return request('/status')['ready']
        except OSError:return False
    driver=subprocess.Popen(['chromedriver','--port='+str(port)],stdout=subprocess.DEVNULL)
    session=None
    try:
        wait_for(started)
        options={'args':['--headless=new','--window-size=1366,900','--disable-background-networking'],
                 'prefs':{'download.default_directory':str(home),'download.prompt_for_download':False}}
        result=request('/session',{'capabilities':{'alwaysMatch':{'browserName':'chrome','goog:chromeOptions':options}}})
        session='/session/'+result['sessionId']
        yield result['capabilities']['browserVersion'],lambda path,body:request(session+path,body)
    finally:
        if session:
            try:request(session,method='DELETE')
            except OSError:pass
        driver.terminate()
        driver.wait(timeout=20)

def install(kit,root):
    env={k:v for k,v in os.environ.items() if not k.upper().startswith(('PYTHON','PIP_','VIRTUAL_ENV'))}
    env.update(PIP_CONFIG_FILE=os.devnull,PIP_DISABLE_PIP_VERSION_CHECK='1',
               PIP_NO_INDEX='1',PIP_NO_CACHE_DIR='1',PYTHONDONTWRITEBYTECODE='1',PYTHONNOUSERSITE='1')
    def run(*args):
        return subprocess.run(args,env=env,cwd=root,check=True,stdout=subprocess.PIPE,timeout=180).stdout
    wheels=['certhead_ai-2.1.0-py3-none-any.whl','certhead_unified-'+VERSION+'-py3-none-any.whl']
    with ZipFile(BytesIO(kit)) as z:
        for w in wheels:
            (root/w).write_bytes(z.read('CertHead-Research-12.37/dist/'+w))
    run(sys.executable,'-IB','-m','venv','--without-pip',root/'env')
    folder=root/'env'/('Scripts' if os.name=='nt' else 'bin')
    suffix='.exe' if os.name=='nt' else ''
    pip=[sys.executable,'-IB','-m','pip','--python',folder/('python'+suffix)]
    run(*pip,'install','--no-index','--no-compile','--only-binary=:all:',*wheels)
    run(*pip,'check')
    tool=folder/('certhead-unified'+suffix)
    return lambda *args:run(tool,*args),{w:key((root/w).read_bytes()) for w in wheels}

def assess(name,root,cmd):
    path=root/'study.json'
    need(key(raw(json.loads(path.read_bytes())))==EXAMPLES[name],'Different example '+name)
    for c in COMMANDS:
        b=cmd(*c.split()[1:])
    receipt=json.loads(b)
    record=json.loads((root/'verified.json').read_bytes())
    need(record['version']==VERSION and receipt['verified'] is True and receipt['projection_checked'] is True
         and receipt['evaluation_sha256']==record['evaluation_sha256'],'Review or recheck')
    for item in (receipt,record,record['report'],record['receipt']):
        need(all(item[k] is False for k in ('operating_permission','external_replication','field_validation')),'Scope')
    d=record['report']['result']
    blocked=name=='blocks'
    need(d['schedule']==('blocks' if blocked else 'expected') and d['privacy']['positions']==(10 if blocked else 5)
         and d['privacy']['instruction_factor']==d['privacy']['factor']=='4','Privacy fields')
    rule=d['rule']
    need(rule['bits']==rule['mask']==[0,1] and
         [10240*F(x) for x in rule['p']]==[0,3124,1996,1504,1216,1024] and
         [10240*F(x) for x in rule['q']]==[1024 if blocked else 781,499,376,304,256,0],'Allocation')
    law=factors(blocked)
    files={}
    for output,pair,field in [('observers',EXTRAS[:2],'disclosure'),('charges',EXTRAS[2:],'cost'),
                              ('joint',JOINT,'certificate')]:
        for line in pair:
            response=cmd(*line.split()[1:])
        checked=json.loads(response)
        p=root/(output+'.json')
        part=files[field]=json.loads(p.read_bytes())
        need(checked['verified'] is True and checked[field+'_sha256']==part[field+'_sha256'],'Replay '+field)
        need(part['evaluation_sha256']==record['evaluation_sha256'],'Evaluation '+field)
        for item in (part,checked):
            need(all(item[k] is False for k in ('operating_permission','external_replication','field_validation')),'Scope '+field)
        p.rename(root/(name+'-'+output+'.json'))
    joint=files['certificate']
    need(all(joint[k]==files[k] for k in ('cost','disclosure')) and joint['evaluation']==record,'Embedded records')
    need(joint['privacy_met'] is True and joint['largest_factor']==law['hidden']['factor'],'Instruction law')
    need(joint['cost']['original']=='all' and joint['cost']['qualifying']==('none' if blocked else 'all'),'Charges')
    need(joint['status']==('excluded' if blocked else 'supported'),'Joint conclusion')
    return dict(evaluation=receipt['evaluation_sha256'],study=EXAMPLES[name],**law,
                certificate=joint['certificate_sha256'],status=joint['status'],qualifying=joint['cost']['qualifying'])

def native(root,page,cmd):
    steps=[]
    results={}
    with browser(root) as (ver,post):
        def js(code):return post('/execute/sync',dict(script=code,args=[]))
        def click(id):
            e=post('/element',dict(using='css selector',value='#'+id))
            post('/element/'+next(iter(e.values()))+'/click',{})
        def check_import(button,name,want):
            click(button)
            e=post('/element',dict(using='css selector',value='#file'))
            post('/element/'+next(iter(e.values()))+'/value',dict(text=str(root/name)))
            note=wait_for(lambda:js("let f=document.querySelector('#feedback');return f.hidden?'':f.textContent"))
            need(note.startswith(want),note)
            if want.startswith('Request and projection'):
                need('partial comparison' in note and 'Python' in note,'Missing comparison limit')
            steps.append(want)
        def keypress(value):
            post('/actions',{'actions':[{'type':'key','id':'kbd','actions':[
                {'type':'keyDown','value':value},{'type':'keyUp','value':value}]}]})
        post('/url',dict(url=page.as_uri()))
        js("document.getElementById('map').focus()")
        keypress('\ue004') # Tab from Map to Margins
        need(js("return document.activeElement.id")=='tests','Keyboard order')
        keypress('\ue007') # Enter
        need(js("return !document.getElementById('margins').hidden && document.getElementById('tests').getAttribute('aria-pressed')==='true'"),'Margins activated')
        js("document.getElementById('map').focus()")
        keypress('\ue00d') # Space
        need(js("return !document.getElementById('graph').hidden && document.getElementById('map').getAttribute('aria-pressed')==='true'"),'Map activated')
        steps.append('Tab to Margins, Enter to activate, Space on Map')
        js("document.querySelector('#supplement summary').focus()")
        keypress('\ue007')
        need(js("return document.getElementById('supplement').open"),'Additional instructions')
        for selector,expected in [('extras',EXTRAS),('jointCommands',JOINT)]:
            lines=js("return document.getElementById('"+selector+"').innerText")
            need(lines.splitlines()==expected,'Visible '+selector)
        steps.append('Expanded cost, disclosure and joint commands')
        shown=js("return document.querySelector('#verification pre').textContent")
        need(shown.splitlines()==COMMANDS,'Visible help')
        js("const c=document.querySelector('#case');c.value='access';c.dispatchEvent(new Event('change'));")
        for name in EXAMPLES:
            path=root/'study.json'
            click('save')
            wait_for(lambda:path.is_file() and path.stat().st_size)
            steps.append('download '+name)
            results[name]=assess(name,root,cmd)
            factor=results[name]['hidden']['factor']
            def visible():
                return js("return document.querySelector('#hiddenReports').innerText")
            need(factor in visible(),'Missing marginal comparison')
            need('instruction_factor' in js("return document.querySelector('.privacy').innerText"),'Missing conditional comparison')
            check_import('compare','verified.json','Request and projection match.')
            for target in ['privacy','rule']:
                altered=json.loads((root/'verified.json').read_bytes())
                if target=='privacy':
                    altered['report']['result']['privacy']['instruction_factor']='1'
                    message='Privacy mismatch.'
                else:
                    altered['report']['result']['rule']['q'][0]='0'
                    message='Decision rule mismatch.'
                filename=name+'-'+target+'.json'
                (root/filename).write_bytes(raw(altered))
                check_import('compare',filename,message)
            click('swap')
            need(factor not in visible(),'Unchanged privacy label')
            check_import('compare','verified.json','Different request.')
            check_import('load','study.json','Study restored.')
            need(factor in visible(),'Wrong label after restoring')
            check_import('compare','verified.json','Request and projection match.')
            if name=='access':
                path.rename(root/'access-study.json')
                (root/'verified.json').rename(root/'access-verified.json')
                click('swap')
        for width in [1366,390]:
            post('/goog/cdp/execute',dict(cmd='Emulation.setDeviceMetricsOverride',
                 params=dict(width=width,height=900,deviceScaleFactor=1,mobile=False)))
            layout=js("return [window.innerWidth,document.documentElement.scrollWidth]")
            need(layout[0]==width and layout[1]<=layout[0]+1,'Viewport or content width '+str(layout))
            if width==390:
                need(js("return parseFloat(getComputedStyle(document.getElementById('case')).fontSize)")>=16,'Select font size')
                need(js("return parseFloat(getComputedStyle(document.getElementById('feedback')).fontSize)")>=14,'Result font size')
            steps.append(layout)
    return ver,steps,results

def run(kit,chrome):
    with TemporaryDirectory() as tmp:
        root=Path(tmp).resolve()
        cmd,wheels=install(kit,root)
        preflight=json.loads(cmd('preflight'))
        need(preflight['inventory_matches'] is True,'Runtime inventory')
        page=root/'workbench.html'
        export=json.loads(cmd('workbench','--out',page))
        html=page.read_bytes()
        need(export['sha256']==key(html)==PAGE and export['version']==VERSION,'Export')
        need(key(re.findall(rb'<script[^>]*>(.*?)</script>',html,re.S)[0])==COMPUTE,'Projection code')
        need(b'run.py' not in html and all('\n'.join(lines).encode() in html for lines in (COMMANDS,EXTRAS,JOINT)),'Instructions')
        if chrome:
            ver,steps,results=native(root,page,cmd)
        else:
            ver,steps,results=None,[],{}
            for name in EXAMPLES:
                request=json.loads(cmd('example',name,'--aggregate'))
                request['data']['decoder']={'ticks':[0,2]}
                (root/'input.json').write_bytes(raw(request))
                projection=json.loads(cmd('evaluate','input.json'))['projection']
                (root/'study.json').write_bytes(raw(dict(format='certhead.projection/1',request=request,projection=projection)))
                results[name]=assess(name,root,cmd)
                (root/'verified.json').rename(root/(name+'-verified.json'))
        return dict(format='certhead.workbench-trial/12.37',kit=key(kit),page=PAGE,projection_script=COMPUTE,
            wheels=wheels,packages=preflight['packages'],workflow=os.getenv('GITHUB_SHA'),job_run=os.getenv('GITHUB_RUN_ID'),
            chrome=ver,observations=steps,examples=results,platform=platform.system(),python=platform.python_version(),
            external_replication=False,operating_permission=False,field_validation=False,ran_models=False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kit',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--chrome',action='store_true')
    a=p.parse_args()
    report=raw(run(a.kit.read_bytes(),a.chrome))
    with a.out.open('xb') as f:f.write(report)
    print('Report '+key(report))
