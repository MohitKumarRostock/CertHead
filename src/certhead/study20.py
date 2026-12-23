"""Single-run La Haute Borne shadow protocol. Review published evidence with review20."""
from hashlib import sha256
from pathlib import Path
from os import fsync
from time import perf_counter_ns, process_time_ns
from .borne20 import Archive, Wind, START, DAY, WINDOWS
from .dispatch20 import VirtualClock, dispatch, validate, journal
from .core import canonical,_digest
from .industrial import _checked,_write
from .sdk20 import Task
from .lifecycle import _claim,_schema
from .renewal191 import verify_renewal

COHORT='ch20-lhb-wind'
POLICY=dict(miss='5',false_alarm='1',review='1/10',capacity='9/20')
SOURCES=('__init__','study20','borne20','dispatch20','sdk20','audit20','renewal191','renewal19',
         'monitor_math19','audit19','operations18','operations_math','cost_audit18','upgrade17',
         'upgrade_math','upgrade_audit','diagnose19','privacy','ledger','dual_runtime','lifecycle',
         'tree','core','industrial')

def registration(plan,spec,manifest):
    validate(plan,spec)
    _checked(spec['windows'],WINDOWS,'calendar')
    _checked(spec['label_delay'],2*DAY,'service delay')
    _checked(len(spec['requests']),manifest['service']['n'],'service count')
    _checked(plan['ttl_seconds'],95*DAY,'lifetime')
    d=plan['design']
    req=dict(name='Turbine output',unit='kW',lower='0',upper='1600',threshold='800',
             ambient=2,score_index=2,cuts=[5.0,7.7],encoder_id=Wind.encoder_id,policy=POLICY)
    _checked({k:d[k] for k in req},req,'design')
    for k in ('reference','screen','train'):
        _checked(d['n_'+k],manifest['roles'][k]['n'],k)
    _checked(plan['periods'],[dict(name=w['name'],n=manifest['roles'][w['name']]['n'],policy=POLICY)
                              for w in WINDOWS],'planned periods')
    return dict(format='certhead-shadow-2.0',cohort=COHORT,source=manifest,plan_id=_digest(plan),
                spec=spec,schedule_id=_digest(spec),
                code={k:sha256(Path(__file__).with_name(k+'.py').read_bytes()).hexdigest() for k in SOURCES},
                cutoff_kw=800,service='One rotating turbine at 00:10, 06:10, 12:10 and 18:10 UTC when present',
                analysis='One disjoint turbine-time per role. Service records never enter an assessment.',
                scope='Controlled retrospective simulation. Fixed cohorts and expected performance only.',
                authorization='95 days from each qualifying delivery. Fallback on any other state.',
                comparison='Public depth-one direction benchmark versus frozen speed bins.',
                calibration=plan['calibration'],requirements=d['requirements'],deployable=False)

def prepare(data):
    encoder=Wind()
    periods=[dict(name=w['name'],n=len(data.keys(w['name'])),policy=POLICY) for w in WINDOWS]
    task=Task.design(encoder,lambda:data.rows('reference'),kind='regression',
                     name='Turbine output',unit='kW',lower=0,upper=1600,ambient=2,score_index=2,
                     cuts=[5.,7.7],n_screen=len(data.keys('screen')),n_train=len(data.keys('train')),
                     periods=periods,ttl_seconds=95*DAY)
    return task.plan,registration(task.plan,data.spec,data.manifest)

def run_once(raw,ledger,*,expected_protocol,out):
    root=Path(out)
    data=Archive(raw)
    plan,protocol=prepare(data)
    _checked(_digest(protocol),expected_protocol,'trusted field protocol')
    root.mkdir(exist_ok=False)
    _write(root/'protocol.json',protocol)
    clock=VirtualClock(START)
    data.set_time(START)
    enc=Wind()
    start,cp=perf_counter_ns(),process_time_ns()
    with ledger._transaction(write=True) as db:
        _schema(db)
        _claim(db,ledger,(data.subject(t) for t in data.spec['requests']))
    track=clock.authority.start(enc,plan,lambda:data.rows('screen'),lambda:data.rows('train'),
           reference_keys=data.keys('reference'),screen_keys=data.keys('screen'),train_keys=data.keys('train'),
           ledger=ledger,cohort=COHORT,out=root/'track',expected_id=protocol['plan_id'],disjoint=True)
    status=track.status()
    if status['state']=='STOPPED':
        track.export(root/'history.json',expected_id=status['tip'])
        return dict(state='STOPPED')
    chain=expected_protocol
    with (root/'journal.txt').open('x',encoding='ascii') as f:
        def record(kind,payload):
            nonlocal chain
            if kind=='assessment':
                print('Reviewed',payload['name'],payload['state'],payload['head'],flush=True)
            chain=_digest([chain,kind,payload])
            f.write(canonical([chain,kind,payload])+'\n')
            f.flush()
            fsync(f.fileno())
        log,counts,timing=dispatch(track,enc,data,clock,record,expected_schedule=protocol['schedule_id'])
    timing.update(cpu_ns=process_time_ns()-cp,wall_ns=perf_counter_ns()-start)
    tip=track.status()['tip']
    track.export(root/'history.json',expected_id=tip)
    _write(root/'receipts.json',log)
    _write(root/'performance.json',timing)
    check=expected_protocol
    for kind,payload in journal(data.spec,log):
        check=_digest([check,kind,payload])
    _checked(check,chain,'journal replay')
    verify_renewal(root/'track',expected_id=tip)
    return dict(tip=tip,journal=chain,counts=counts,timing=timing)
