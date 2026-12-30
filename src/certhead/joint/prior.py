"""Read-only computational comparison of Phase 12.38 records.
The inventory describes the historical distribution. Matching the record
does not authenticate the earlier environment or its author.
"""
import json
from fractions import Fraction
from . import aggregate as c
from .aggregate._margins import FLAGS,digest,rational,fields
from ._prior_joint import joint as compare

HISTORICAL = dict(compared_files=20, modules=12, version="0.2.0rc1",
    wheel="e7eb6d99382404df81e2f11d42050d7d895638db28c329f23f3d5ede30a730f1")

VIEWS=('instruction_only','instruction_and_selected_report','all_reports_and_instruction')
FORMAT='certhead.aggregate.contract/1'
def need(val,reason):
    if not val:raise ValueError(reason)

def raw(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('ascii')

def _expected(request,term):
    fields(term,('observer','max_factor','per_request','per_call'))
    need(type(term['observer'])==str and term['observer'] in VIEWS,'One signal-level observer required')
    ceiling=rational(term['max_factor'])
    need(ceiling>=1,'Probability ratio must be at least one')
    report=c.assess(request,per_request=term['per_request'],per_call=term['per_call'])
    joint=compare(request,report,**term)
    ratio=Fraction(report['disclosure']['laws'][term['observer']]['factor'])
    qualified=report['cost']['qualifying']
    status='excluded' if ratio>ceiling else dict(all='supported',none='excluded',some='unresolved')[qualified]
    need(joint['status']==status and joint['receipt']['verified'] is True,'Joint comparison differs')
    for obj in [report,joint,report['cost'],report['disclosure'],joint['receipt']]:
        need(all(obj[k] is False for k in FLAGS),'Scope mismatch')
    record=dict(format=FORMAT,profile='12.38',terms=dict(term),inventory=dict(HISTORICAL),source_sha256=digest(request),
                terms_sha256=digest(term),calculation=report,comparison=joint,privacy_met=ratio<=ceiling,
                factor=str(ratio),status=status,qualifying=qualified,
                scope='One decision, one assigned signal change, one prespecified view. No text privacy or permission to operate.',**FLAGS)
    record['record_sha256']=digest(record)
    return record

def verify(request,term,record):
    expected=_expected(request,term)
    need(type(record) is dict,'Full record required')
    for k,v in expected.items():
        need(k in record and raw(record[k])==raw(v),'Joint record differs at '+k)
    need(raw(record)==raw(expected),'Unexpected record fields')
    keys=('source_sha256','terms_sha256','record_sha256','terms','privacy_met','factor','qualifying','status')
    return dict(format='certhead.aggregate.contract.receipt/1',verified=True,**{k:expected[k] for k in keys},**FLAGS)

