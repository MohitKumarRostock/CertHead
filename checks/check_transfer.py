"""Synthetic transfer of robust support between the historical census
and the Phase 12.39 calculation under full independence. Apache-2.0.
Use python -IB check_transfer.py against a trusted installed candidate.
"""
from certhead.joint import aggregate, from_census, issue
from fractions import Fraction as F
from itertools import product
from collections import Counter
import json


def transfer():
    summary = Counter()
    examples=[]
    for schedule, (miss, cap), delay, errors in product(
            ('expected','blocks'),(('0','0'),('1/8','1/48'),('1/10','0'),('3/4','1/2'),('1','1')),
            ('0','1/20','1'),(((40,2),(50,3)),((20,2),(10,3)))):
        req=aggregate.demo()
        req['data'].update(parameters=dict(miss=miss,common_max=cap),delay=delay,
                           schedule=schedule,counts=[list(x) for x in errors],decoder={'ticks':[1,2]})
        terms=dict(observer='instruction_only',max_factor='17/8',per_request='1/1000',per_call='1/160')
        prior=aggregate.assess(req,per_request=terms['per_request'],per_call=terms['per_call'])
        record=issue(from_census(req,'joint'),terms)
        before=prior['cost']['qualifying']
        after=record['qualifying']
        if (before=='all') != (after=='all'):
            raise AssertionError((req,before,after))
        if record['disclosure']['factor']!=prior['disclosure']['laws']['instruction_only']['factor']:
            raise AssertionError('Observation changed')
        summary[before+'-'+after]+=1
        examples.append(dict(schedule=schedule,miss=miss,cap=cap,delay=delay,counts=req['data']['counts'],
                        prior=before,now=after,report=prior['report_sha256'],record=record['record_sha256']))
    print(json.dumps(dict(scope='Synthetic public censuses. Independent error and absence pair. No operational data.',counts=summary,cases=examples),sort_keys=True,indent=2))

if __name__=='__main__':
    transfer()
