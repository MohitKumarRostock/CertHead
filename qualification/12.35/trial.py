"""Phase 12.35. Disposable consumer trial on the unmodified development and reference archives.
See README.md. A local result is a comparison record, and cannot attest who ran the trial.
"""
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from hashlib import sha256
from importlib.metadata import version
from io import BytesIO
import argparse,json,platform,runpy,subprocess,sys

KIT='10ff1421654fb748d93a9b5abe379b4e27223e2ba7eb820558047c3d812a9c79'
RC5='456e249e750193247fefa75873bc1f43c57c7aa5bfd433c9c3ebc0db3930590a'
def digest(b):return sha256(b).hexdigest()
def raw(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('ascii')
def need(ok,why):
    if not ok:raise ValueError(why)
def native(apple=False):
    machine=platform.machine()
    system=platform.system()
    mac=None
    if system=='Darwin':
        mac=platform.mac_ver()[0]
        if machine=='arm64':
            need(subprocess.check_output(['/usr/sbin/sysctl','-n','hw.optional.arm64']).strip()==b'1','Hardware')
    need(not apple or (system,machine)==('Darwin','arm64'),'Native Apple silicon required')
    return dict(system=system,machine=machine,macos=mac,python=platform.python_version(),installer=version('pip'))

def study(root,archive,kit,apple=False):
    info=native(apple)
    need(platform.python_implementation()=='CPython' and sys.version_info[:2] in [(3,12),(3,13)],'Interpreter')
    data=kit.read_bytes()
    need(digest(data)==KIT and digest(archive.read_bytes())==RC5,'Archive identity')
    with ZipFile(BytesIO(data)) as z:z.extractall(root)
    k=root/'CertHead-Phase-12.34-Migration'
    m=runpy.run_path(str(k/'migrate.py'))
    run=m['run']
    historical=root/'original'
    run(sys.executable,'-IB',k/'qualify.py','--archive',archive,'--out',historical,cwd=root)
    trial=json.loads(historical.read_bytes())
    need(raw(trial)==historical.read_bytes() and trial['states']==[[0,'fallback'],[1,'preview'],[2,'fallback']]
         and trial['unchanged'] is True and trial['profile']=='certhead','Frozen trial')
    assets=root/'assets'
    m['resources'](archive,assets)
    # Allow the resolver to see both stable providers and all three unified versions.
    home=root/'consumer'
    run(sys.executable,'-IB','-m','venv','--without-pip',home)
    py=m['command'](home,'python')
    pip=(sys.executable,'-IB','-m','pip','--python',py)
    run(*pip,'install','--no-index','--no-compile','--find-links',assets,
        '--only-binary=:all:','certhead-unified==0.2.0.dev34')
    run(*pip,'check')
    packages={r['name']:r['version'] for r in json.loads(run(*pip,'list','--format','json'))}
    need(packages=={'certhead-ai':'2.1.0','certhead-unified':'0.2.0.dev34'},'Dependency selection')
    checked=m['smoke'](home,m['wheels'](assets,'preview'),assets,'preview')
    need(raw(checked)==raw(trial['preview']),'Different installed results')
    def invoke(*args):return json.loads(run(m['command'](home,'certhead-unified'),*args,cwd=root))
    original=invoke('example','access','--aggregate')
    supplied=json.loads((assets/'input.json').read_bytes())['request']
    expected=json.loads(raw(supplied))
    need(expected['data']['decoder']=={'ticks':[0,2]},'Fixed decoder')
    expected['data']['decoder']={'fit':[[19844,1276],[0,2880]]}
    need(original==expected,'Fitted aggregate')
    source=root/'request.json'
    observations=[]
    for bound in ('9/625','1/50','21/1000','11/500'):
        original['data']['parameters']['common_max']=bound
        source.write_bytes(raw(original))
        report=invoke('cost',source,'--per-request','1/2000','--per-call','1/200')
        supplied['data']['parameters']['common_max']=bound
        source.write_bytes(raw(supplied))
        fixed=invoke('cost',source,'--per-request','1/2000','--per-call','1/200')
        need(raw(fixed['points'])==raw(report['points']) and fixed['qualifying']==report['qualifying']
            and fixed['source_sha256']!=report['source_sha256'],'Decoder comparison')
        source.write_bytes(raw(original))
        result=root/'record.json'
        result.write_bytes(raw(report))
        receipt=invoke('check-cost',source,result)
        need(receipt['verified'] is True and report['points']['low']==report['points']['high'],'Recheck')
        pt=report['points']['low']
        saving=F(pt['signed_savings']['primary'])
        need(not pt['fixed_failures'] and report['qualifying']==('all' if saving>0 else 'none'),'Condition')
        observations.append(dict(common=bound,decision=report['qualifying'],saving=str(saving),
            supplied_record=fixed['cost_sha256'],record=report['cost_sha256'],receipt=digest(raw(receipt))))
    need({r['decision'] for r in observations}=={'all','none'},'Decision variation')
    return dict(format='certhead.distribution/12.35',host=info,kit=KIT,reference=RC5,
        trial=trial,trial_sha256=digest(raw(trial)),packages=packages,observations=observations,
        external_replication=False,ran_models=False,operating_permission=False,field_validation=False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--kit',type=Path,required=True)
    p.add_argument('--archive',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--apple',action='store_true')
    a=p.parse_args()
    with TemporaryDirectory(prefix='c35-') as tmp:
        b=raw(study(Path(tmp).resolve(),a.archive.resolve(),a.kit.resolve(),a.apple))
    with a.out.open('xb') as f:f.write(b)
    print('Report '+digest(b))
