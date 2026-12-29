"""CertHead Phase 12.29. Adapted from Phase 12.28 trialtest/profile.py (Apache-2.0).
Native platform profile. Offline installation, evidence replay, rollback and negative controls.
Run with python -IB qualify.py as described in README.md.
"""
import argparse, hashlib, json, os, platform, subprocess, sys, tempfile, zipfile
from pathlib import Path

GITHUB='certhead-2.1.0-py3-none-any.whl'
GITHUB_PIN='8171ae03d04baef364ac50d26b775cd4be478879c4747925a0c5ba9ed9bec252'
RC3_PIN='db73bb4091f3d6dfc5dbb99ff99d3d16e906e48ee54ab6d4eca1298a595c63f6'
STABLE_PIN='f6603785354450a4e7bf313f1a5f2f3f836e662ce86c1ccfa8549db9f7b86d90'
EXPORT_PIN='5a0d0b0af94432358397f49d5b8c99309964dd1afb84fb0b7a77c2683f95ddea'
WIN_PIN='0a655b67b31499ba5a9ae46ee9915c52d40c8cc4453a956a1ab176dd94fd805b'
EVIDENCE='3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29'
FLAGS=['external_replication','field_validation','operating_permission']
NEW='0.1.0rc4.dev28'
PUBLIC='0.1.0rc3'

def require(cond,reason):
    if not cond:
        raise ValueError(reason)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_bytes())

def no_claim(obj):
    require(all(obj[k] is False for k in FLAGS),'Unsupported claim')

def contents(report):
    r=dict(report)
    del r['report_sha256']
    r['versions']={k:v for k,v in r['versions'].items() if k!='certhead-unified'}
    return json.dumps(r,sort_keys=True,allow_nan=False)

def check_bytes(raw):
    windows = platform.system() == 'Windows'
    native = hashlib.sha256(raw).hexdigest()
    require(native==(WIN_PIN if windows else EXPORT_PIN),'Unrecognized native export')
    unix = raw.replace(b'\r\n',b'\n') if windows else raw
    require(hashlib.sha256(unix).hexdigest()==EXPORT_PIN,'Different reference bytes')
    require((unix.replace(b'\n',b'\r\n') if windows else unix)==raw,'Unexpected line endings')
    return native

def exercise(root,github,tmp,target):
    old=root/'reference'/'CertHead-Phase-12.25-RC3.zip'
    require(digest(old)==RC3_PIN and digest(github)==GITHUB_PIN,'Unexpected reference')
    with zipfile.ZipFile(old) as z:
        z.extractall(tmp)
    prev=tmp/old.stem
    lock=root/'requirements.lock'
    rc3=root/'reference'/'rc3.lock'
    require(rc3.read_bytes()==(prev/'requirements.lock').read_bytes(),'RC3 lock mismatch')
    development=next((root/'dist').glob('certhead_unified-*.whl'))
    require(lock.read_text().splitlines()==rc3.read_text().splitlines()[:2]+[
        'certhead-unified=='+NEW+' --hash=sha256:'+digest(development)],'Private lock')
    stable=next((root/'dist').glob('certhead_ai-*.whl'))
    require(digest(stable)==STABLE_PIN,'Stable pin')
    with zipfile.ZipFile(stable) as z:
        baseline={n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('certhead/')}
    env={k:v for k,v in os.environ.items() if not k.startswith(('PIP_','PYTHON'))}
    env.update(HOME=str(tmp),TEMP=str(tmp),TMP=str(tmp),TMPDIR=str(tmp),PIP_NO_INDEX='1',
               PIP_CONFIG_FILE=os.devnull,PIP_NO_CACHE_DIR='1',PIP_DISABLE_PIP_VERSION_CHECK='1',
               PYTHONNOUSERSITE='1',PYTHONDONTWRITEBYTECODE='1')
    def run(*cmd,rc=0,needle=None):
        q=subprocess.run(cmd,env=env,cwd=tmp,capture_output=True,text=True,timeout=180)
        if q.returncode!=rc or (needle and needle not in q.stderr):
            raise RuntimeError(f'{cmd[:3]} returned {q.returncode} instead of {rc}: {q.stderr[-750:]}')
        return q.stdout
    def data(*cmd):
        return json.loads(run(*cmd))
    def reject(*cmd,needle):
        require(not run(*cmd,rc=2,needle=needle),'Unexpected output after rejection')
    home=tmp/'evaluation environment'
    run(target,'-IB','-m','venv','--without-pip',home)
    def command(name):
        return home/('Scripts' if os.name=='nt' else 'bin')/(name+('.exe' if os.name=='nt' else ''))
    py=command('python')
    u=command('certhead-unified')
    def pip(*args):
        return run(sys.executable,'-IB','-m','pip','--python',py,*args)
    def install(store,req):
        pip('install','--no-index','--only-binary=:all:','--require-hashes','--find-links',store,'-r',req)
        pip('check')
    lib=Path(data(py,'-IB','-c','import sysconfig,json;print(json.dumps(sysconfig.get_path("purelib")))'))
    require(lib.resolve().is_relative_to(home.resolve()),'Not in temporary environment')
    state=[]
    def inspect(name,expected):
        version=run(u,'--version').strip()
        require(version=='certhead-unified '+expected,'Unified version')
        active={p.relative_to(lib).as_posix():digest(p)
                for p in (lib/'certhead').rglob('*') if p.is_file() and '__pycache__' not in p.parts}
        require(active==baseline and len(active)==109,'Stable installation changed')
        evidence=tmp/(name+'.json')
        outcome=data(command('certhead'),'export','--out',evidence)
        require(outcome['evidence_id']==EVIDENCE and outcome['deployable'] is False and outcome['verified'] is True,
                'Stable output mismatch')
        export=check_bytes(evidence.read_bytes())
        checked=data(command('certhead'),'verify','--file',evidence,'--id',EVIDENCE)
        require(checked==outcome and digest(evidence)==export,'Original evidence verification failed')
        state.append(dict(stage=name,version=expected,stable_files=len(active),stable_export=export,
                          original_verified=True,reference_lf=EXPORT_PIN))
    install(prev/'dist',rc3)
    inspect('published',PUBLIC)
    cases={'access':('supported','all'),'science':('violated','none'),'limited':('unresolved','some')}
    for label in cases:
        run(u,'example',label,'--aggregate','--out',label+'.json')
        run(u,'assess',label+'.json','--out',label+'-public.json')
        run(u,'verify',label+'.json',label+'-public.json','--out',label+'-public-receipt.json')
    def verify_public(label):
        name=label+'-public-receipt.json'
        receipt=data(u,'verify',label+'.json',label+'-public.json','--receipt',name)
        require(receipt==read(tmp/name) and receipt['verified'] is True,'RC3 receipt')
        no_claim(receipt)
    install(root/'dist',lock)
    inspect('trial',NEW)
    check=data(u,'preflight')
    require(check['inventory_matches'] is True and check==data(py,'-ISB',root/'run.py','preflight'),
            'Launcher and installation mismatch')
    no_claim(check)
    results={}
    for label,expected in cases.items():
        verify_public(label)
        path=label+'.json'
        name=label+'-evaluation.json'
        run(u,'evaluate',path,'--out',name)
        record=read(tmp/name)
        no_claim(record)
        require(data(py,'-ISB',root/'run.py','evaluate',path)==record,'Different launcher evaluation')
        response=data(u,'recheck',path,name)
        require(response['verified'] is True and (response['decision'],response['completions'])==expected,'Decision')
        require(data(py,'-ISB',root/'run.py','recheck',path,name)==response,'Different launcher receipt')
        no_claim(response)
        old_report=read(tmp/(label+'-public.json'))
        report=record['report']
        require(report['versions']['certhead-unified']==NEW and contents(old_report)==contents(report),
                'Changed base calculation')
        for f,key in [('trial','report'),('trial-receipt','receipt')]:
            (tmp/(label+'-'+f+'.json')).write_text(json.dumps(record[key]))
        results[label]=response
    # Use a harmless change in a private working copy. No production package is modified.
    changed=read(tmp/'access-evaluation.json')
    changed['field_validation']=True
    (tmp/'changed.json').write_text(json.dumps(changed))
    reject(u,'recheck','access.json','changed.json',needle='Evaluation differs')
    controls=[]
    for module,project in [('certhead','certhead-ai'),('certhead_review','certhead-review'),
                           ('certhead_unified','certhead-unified')]:
        init=lib/module/'__init__.py'
        backup=init.read_bytes()
        additional=init.parent/'extra_probe.txt'
        require(init.resolve().is_relative_to(home.resolve()) and not additional.exists(),'Unsafe work directory')
        try:
            init.write_bytes(backup+b'\n# Unused trial comment\n')
            reject(u,'preflight',needle='Runtime file set or content differs in '+project)
        finally:
            init.write_bytes(backup)
        try:
            additional.write_text('Additional non-executable file')
            reject(u,'preflight',needle='Runtime file set or content differs in '+project)
        finally:
            additional.unlink(missing_ok=True)
        controls.append(dict(package=project,added_comment_rejected=True,unexpected_text_file_rejected=True))
    require(data(u,'preflight')==check,'Preflight after removal of controls')
    install(prev/'dist',rc3)
    inspect('rollback',PUBLIC)
    for label in cases:
        verify_public(label)
        reject(u,'verify',label+'.json',label+'-trial.json','--receipt',label+'-trial-receipt.json',
               needle='Unsupported report version')
    install(root/'dist',lock)
    inspect('restored',NEW)
    require(data(u,'preflight')==check,'Restored installation')
    for label in cases:
        require(data(u,'recheck',label+'.json',label+'-evaluation.json')==results[label],'Restored receipt')
    pip('install','--no-index','--only-binary=:all:',github)
    pip('check')
    for args in [('preflight',),('evaluate','access.json'),('recheck','access.json','access-evaluation.json'),
                 ('assess','access.json'),('verify','access.json','access-public.json')]:
        reject(u,*args,needle='shares files with certhead-ai')
    require(digest(development) in lock.read_text(),'Development wheel changed during run')
    return dict(system=platform.system(),host=platform.python_version(),pip=run(sys.executable,'-IB','-m','pip','--version').split()[1],
                interpreter=check['python'],development_wheel=digest(development),inventory=check,
                published_kit=RC3_PIN,github_wheel=GITHUB_PIN,stable_evidence_id=EVIDENCE,
                states=state,unmodified_published_receipts=len(cases),rejected_development_reports_on_rollback=len(cases),
                restored_development_receipts=len(cases),evaluations=results,changed_evaluation_rejected=True,
                runtime_controls=controls,duplicate_provider=dict(pip_check=True,
                    rejected=['preflight','evaluate','recheck','assess','verify']),
                external_replication=False,field_validation=False,operating_permission=False)

