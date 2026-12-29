"""Run the Phase 12.29 native checks against the intact development archive.

Uses a host interpreter with pip and fresh disposable target environments.
Example: python -IB qualify.py --out report.json
"""
import argparse,hashlib,json,os,platform,runpy,subprocess,sys,tempfile,zipfile
from pathlib import Path
from time import monotonic

HERE=Path(__file__).resolve().parent
ZIP=HERE/'reference'/'CertHead-Phase-12.28-Integration.zip'
PIN='d6f6e2135729a255c0d801848bd98808acb2bbb3f9bf5421507dfbdbe63430dc'
A=runpy.run_path(str(HERE/'transition.py'))
require=A['require']
digest=A['digest']
read=A['read']
FLAGS={k:False for k in A['FLAGS']}
def canonical(x):
    return json.dumps(x,ensure_ascii=True,sort_keys=True,allow_nan=False,separators=(',',':')).encode('ascii')
def identity(x):
    return hashlib.sha256(canonical(x)).hexdigest()

def execute(root,tmp,python):
    env={k:v for k,v in os.environ.items() if not k.startswith(('PIP_','PYTHON'))}
    env.update(PIP_NO_INDEX="1",PIP_CONFIG_FILE=os.devnull,PIP_DISABLE_PIP_VERSION_CHECK="1",
               PIP_NO_CACHE_DIR="1",PYTHONDONTWRITEBYTECODE='1',PYTHONNOUSERSITE='1')
    def cmd(*parts,expect=0):
        p=subprocess.run(parts,cwd=tmp,env=env,capture_output=True,timeout=900)
        if p.returncode!=expect:
            raise RuntimeError(str(parts[1:4])+' returned '+str(p.returncode)+' '+p.stderr.decode('utf-8','replace')[-1600:])
        return p.stdout
    def data(*parts):
        return json.loads(cmd(*parts))
    def step(label):
        print(label,flush=True,file=sys.stderr)
    step('A. Interpreter and artifact identity')
    host=platform.system()
    info=data(python,'-ISB','-c','import json,platform; print(json.dumps([platform.python_implementation(),platform.python_version(),platform.system(),platform.machine()]))')
    require(host in ('Linux','Windows','Darwin') and info[2]==host and info[0]=='CPython' and info[1].startswith(('3.12.','3.13.')),'Run on the target CPython 3.12 or 3.13 platform')
    require(digest(ZIP)==PIN,'Wrong input archive')
    with zipfile.ZipFile(ZIP) as z:
        require(z.testzip() is None and len(z.namelist())==132,'Development archive inventory')
        z.extractall(tmp)
    v=tmp/'direct installation'
    step('B. Clean installation from the bundled wheels')
    cmd(python,'-IB','-m','venv','--without-pip',v)
    def tool(name):
        return v/('Scripts' if os.name=='nt' else 'bin')/(name+('.exe' if os.name=='nt' else ''))
    direct=tool('python')
    unified=tool('certhead-unified')
    pip=[sys.executable,'-IB','-m','pip','--python',str(direct)]
    cmd(*pip,'install','--no-index','--require-hashes','--only-binary=:all:','--find-links',root/'dist','-r',root/'requirements.lock')
    cmd(*pip,'check')
    profile=data(unified,'preflight')
    require(profile==data(python,'-ISB',root/'run.py','preflight'),'Active package inventory differs')
    exp=tmp/'reference.json'
    stable=data(tool('certhead'),'export','--out',exp)
    native=A['check_bytes'](exp.read_bytes())
    require(stable['verified'] is True and stable['deployable'] is False and stable['evidence_id']==A['EVIDENCE'],'Stable claim')
    require(stable==data(tool('certhead'),'verify','--file',exp,'--id',A['EVIDENCE']) and digest(exp)==native,'Stable readback')
    step('C. Direct installation and temporary launcher, complete comparison')
    direct_tests=data(direct,'-IB',HERE/'installed.py',root,'--full')
    launcher=data(python,'-ISB',root/'check.py','--full')
    require(canonical(direct_tests)==canonical(launcher),'Installed and isolated test outcomes differ')
    require(launcher['full'] and launcher['verified'] and launcher['tests']==61,'Full test condition')
    step('D. Byte comparison for browser records and direct calculation for new cases')
    records={}
    for request in sorted((root/'examples').glob('*.json')):
        result=tmp/('return-'+request.name)
        cmd(unified,'evaluate',request,'--out',result)
        require(result.read_bytes()==(root/'records'/request.name).read_bytes(),'Browser record mismatch')
        receipt=data(unified,'recheck',request,result)
        require(receipt['verified'] and receipt['projection_checked'],'Browser replay')
        A['no_claim'](receipt)
        records[request.name]=digest(result)
    require(len(records)==11,'Study record count')
    request=root/'examples'/'access.json'
    result=tmp/'return-access.json'
    cmd(unified,'evaluate',request,'--out',result,expect=2)
    require(digest(result)==records['access.json'],'Record overwritten')
    proof=data(python,'-ISB',HERE/'theory'/'compare.py',ZIP)
    require(canonical(proof)==canonical(read(HERE/'theory'/'results.json')),'Enumeration comparison')
    step('E. Second environment, RC3 transition, rollback, restoration and controls')
    mobile=tmp/'switch'
    mobile.mkdir()
    transition=A['exercise'](root,root/'compat'/A['GITHUB'],mobile,python)
    require(transition['inventory']==profile and all(s['stable_export']==native for s in transition['states']),'Stable file or package changes')
    require(profile==data(unified,'preflight') and digest(exp)==native,'First installation changed during transition')
    require(digest(ZIP)==PIN,'Input archive changed during trial')
    return dict(system=host,machine=info[3],implementation=info[0],target=info[1],
        launcher=launcher,direct_matches_launcher=True,direct_stable=native,
        browser_files=records,overwrite_refused=True,comparison=identity(proof),
        new_cases=len(proof['results']),new_completions=proof['enumerated_completions'],
        switch=transition,clean_environments=2,first_installation_preserved=True)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--python',default=sys.executable,help='Target interpreter on this host. Host pip needs --python.')
    parser.add_argument('--out',type=Path,required=True,help='New output filename')
    args=parser.parse_args()
    require(not args.out.exists(),'Choose a new output file')
    start=monotonic()
    with tempfile.TemporaryDirectory(prefix='ch29-') as location:
        tmp=Path(location).resolve()
        observed=execute(tmp/ZIP.stem,tmp,args.python)
    record=dict(format='CertHead.native/12.29',archive=PIN,elapsed_seconds=round(monotonic()-start,2),
                scripts={n:digest(HERE/n) for n in ['qualify.py','installed.py','transition.py','theory/compare.py','theory/forecast.py']},
                observed=observed,**FLAGS)
    record['record_sha256']=identity(record)
    with args.out.open('xb') as f:
        f.write(json.dumps(record,sort_keys=True,indent=2).encode('ascii')+b'\n')
    print('CERThead_native_result '+canonical(record).decode('ascii'),flush=True)
if __name__=='__main__':
    main()
