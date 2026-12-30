"""Qualify a separate Workbench help revision without changing the frozen archive."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO
from hashlib import sha256
from urllib.request import Request,urlopen
from contextlib import contextmanager
import argparse,json,os,platform,re,runpy,shutil,socket,subprocess,sys,time

KIT='10ff1421654fb748d93a9b5abe379b4e27223e2ba7eb820558047c3d812a9c79'
PAGE='acd42b2db31f18b9d2aab487b420e9ba516b97b0e80c965078f2530fdbe294a3'
COMMANDS=['certhead-unified review study.json --out verified.json','certhead-unified recheck study.json verified.json']
def key(b):return sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def raw(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode('ascii')
def revise(b):
    need(key(b)==PAGE,'Different base page')
    s=b.decode('utf8')
    a=s.index('<div><h3>1 · Run the complete assessment')
    c=s.index('<p class="hint">The report retains',a)
    block=('<div><h3>1 · Verify with the installed software</h3>'
           '<p class="hint">Use a separate environment with <code>certhead-unified 0.2.0.dev34</code> and '
           '<code>certhead-ai 2.1.0</code>. In your working directory, save the study as <code>study.json</code>. '
           'Choose a directory without a previous <code>verified.json</code>. With the environment active, run both commands.</p>\n'
           '<pre class="code">'+'\n'.join(COMMANDS)+'</pre>\n'
           '<p class="hint">A successful recheck confirms agreement with the calculation. It does not establish who supplied the inputs or authorize operation.</p>\n')
    new=(s[:a]+block+s[c:]).replace('CertHead project · Phase 12.34 · Preview',
        'CertHead project · Phase 12.35 · Revised installation instructions for preview').replace(
        'Offline &nbsp; / &nbsp; 0.2.0.dev34','Offline &nbsp; / &nbsp; 0.2.0.dev34 · Guide 12.35')
    need('run.py' not in new and new.count(COMMANDS[0])==1,'Help text')
    scripts=lambda x:re.findall(r'<script[^>]*>(.*?)</script>',x,flags=re.S)
    need(scripts(s)==scripts(new) and len(scripts(s))>=2,'Different script')
    return new.encode('utf8')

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

def run(kit,archive,out,chrome):
    need(key(kit)==KIT,'Kit identity')
    with TemporaryDirectory() as tmp:
        root=Path(tmp).resolve()
        with ZipFile(BytesIO(kit)) as z:z.extractall(root)
        k=root/'CertHead-Phase-12.34-Migration'
        m=runpy.run_path(str(k/'migrate.py'))
        store=root/'store'
        m['resources'](archive,store)
        home=root/'installed'
        m['install'](home,m['wheels'](store,'preview'),sys.executable)
        tool=m['command'](home,'certhead-unified')
        m['run'](tool,'workbench','--out',root/'original.html',cwd=root)
        before=(root/'original.html').read_bytes()
        after=revise(before)
        need(not (k/'run.py').exists() and b'python -ISB run.py review' in before,'Unexpected launcher')
        page=root/'guide.html'
        page.write_bytes(after)
        baseline=json.loads((store/'input.json').read_bytes())
        steps=[]
        if chrome:
            with browser(root) as (ver,post):
                def js(code):return post('/execute/sync',dict(script=code,args=[]))
                def click(id):
                    e=post('/element',dict(using='css selector',value='#'+id))
                    post('/element/'+next(iter(e.values()))+'/click',{})
                def import_file(button,name):
                    click(button)
                    e=post('/element',dict(using='css selector',value='#file'))
                    post('/element/'+next(iter(e.values()))+'/value',dict(text=str(root/name)))
                    return wait_for(lambda:js("let f=document.querySelector('#feedback');return f.hidden?'':f.textContent"))
                post('/url',dict(url=page.as_uri()))
                shown=js("return document.querySelector('#verification pre').textContent")
                need(shown.splitlines()==COMMANDS,'Visible help')
                js("const c=document.querySelector('#case');c.value='access';c.dispatchEvent(new Event('change'));")
                click('save')
                path=root/'study.json'
                wait_for(lambda:path.is_file() and path.stat().st_size)
                need(json.loads(path.read_bytes())==baseline,'Saved document')
                steps.append('download')
                result=review(m,root,tool)
                for action,name,want in [('compare','verified.json','Request and projection match.'),
                        ('compare','verified.json','Different request.'),('load','study.json','Study restored.'),
                        ('compare','verified.json','Request and projection match.')]:
                    if want=='Different request.':click('swap')
                    note=import_file(action,name)
                    need(note.startswith(want),note)
                    steps.append(want)
                for width in [1366,390]:
                    post('/window/rect',dict(width=width,height=900))
                    layout=js("return [window.innerWidth,document.documentElement.scrollWidth]")
                    need(layout[1]<=layout[0]+1,'Page wider than viewport '+str(layout))
                    steps.append(layout)
        else:
            ver=None
            (root/'study.json').write_bytes(raw(baseline))
            result=review(m,root,tool)
        if out:
            with out.open('xb') as f:f.write(after)
        return dict(format='certhead.help/12.35',kit=KIT,original=PAGE,revised=key(after),scripts_identical=True,
            workflow=os.getenv('GITHUB_SHA'),job_run=os.getenv('GITHUB_RUN_ID'),chrome=ver,observations=steps,
            evaluation=result['evaluation_sha256'],platform=platform.system(),python=platform.python_version(),
            external_replication=False,operating_permission=False,field_validation=False,ran_models=False)

def review(m,root,tool):
    for c in COMMANDS:
        b=m['run'](tool,*c.split()[1:],cwd=root)
    result=json.loads(b)
    need(result['verified'] is True and result['operating_permission'] is False and
         result['evaluation_sha256']=='1b919be2d6d089ca4bd29183573fc96a8d46724be7aa13d5ff2c0f474f391c60','Replay')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kit',type=Path,required=True)
    p.add_argument('--archive',type=Path,required=True)
    p.add_argument('--page',type=Path)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--chrome',action='store_true')
    a=p.parse_args()
    report=raw(run(a.kit.read_bytes(),a.archive.resolve(),a.page,a.chrome))
    with a.out.open('xb') as f:f.write(report)
    print('Report '+key(report))
