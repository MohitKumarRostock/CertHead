"""One operator-driven readiness poll for the next committed assessment period."""
from copy import deepcopy

from .core import _digest
from .industrial import _checked, _string
from .renewal191 import Renewal
from .sdk20 import _reader


def _roster(keys, n):
    ids = tuple(_string(k) for k in keys)
    if len(ids) != n or len(set(ids)) != n:
        raise ValueError('Wrong roster size or duplicate IDs')
    return ids


def commit(plan, windows, *, expected_plan):
    """Create a private manifest before monitoring. Retain its ID independently."""
    _checked(_digest(plan), _string(expected_plan), 'schedule ID')
    slots, seen, end = [], set(), 0
    for v,w in zip(plan['periods'], windows, strict=True):
        if set(w) != {'name','opens','deadline','keys'} or w['name'] != v['name']:
            raise ValueError('Provide each planned window in order')
        a,b = w['opens'],w['deadline']
        if type(a) is not int or type(b) is not int or not end <= a < b <= (1<<63)-1-31536000:
            raise ValueError('Expected ordered, nonoverlapping Unix-second windows')
        ids = _roster(w['keys'],v['n'])
        if not seen.isdisjoint(ids):
            raise ValueError('Overlapping rosters')
        seen.update(ids)
        slots.append(dict(name=v['name'],opens=a,deadline=b,n=v['n'],roster_id=_digest(ids)))
        end = b
    manifest = dict(format='certhead-delivery-2.0',plan_id=expected_plan,windows=slots)
    return manifest, _digest(manifest)


def poll(track, encoder, manifest, *, expected_plan, expected_manifest, expected_tip,
         ready, keys, rows):
    """Poll once. Only EARLY and WAITING allow another poll with the same tip.

    All callbacks receive the registered period name. ready reads metadata only.
    The exclusive deadline controls admission, not completion of an admitted job.
    """
    if not isinstance(track, Renewal) or not all(map(callable,(ready,keys,rows))):
        raise ValueError('Expected a live Renewal and three trusted callbacks')
    m = deepcopy(manifest)
    _checked(_digest(m), _string(expected_manifest), 'delivery manifest')
    _checked([m['format'],m['plan_id'],track.plan_id],
             ['certhead-delivery-2.0',expected_plan,expected_plan], 'trusted plan')
    tip = _string(expected_tip)
    name = None

    def outcome(status, **extra):
        return dict(status=status,name=name,tip=tip,deployable=False,
                    human_review=status in ('MISSED','INTERRUPTED','CLOCK_FAULT','STOPPED'),**extra)

    def sample():
        # One serialized time observation also commits expiry or rollback.
        with track._ledger._transaction(write=True) as db:
            a,now = track._sample(db)
        _checked(a['tip'],tip,'current history tip')
        return a,now

    state,now = sample()
    if state['state']=='CHECKING':
        return outcome('INTERRUPTED')
    if state['state']=='STOPPED':
        return outcome('STOPPED')
    i = state['batch']
    if i==len(m['windows']):
        return outcome('COMPLETE')
    slot = m['windows'][i]
    name = slot['name']

    def check(a,t):
        if t<a['high_water']:
            return 'CLOCK_FAULT'
        if t>=slot['deadline']:
            return 'MISSED'
        if t<slot['opens']:
            return 'EARLY'
        return None

    status = check(state,now)
    if status:
        return outcome(status)
    try:
        tr = track.history()
        _checked(tr['tip'],tip,'expected tip')
        v = tr['plan']['periods'][i]
        _checked([v['name'],v['n']],[name,slot['n']],'next delivery')
        status = check(*sample())
        if status:
            return outcome(status)
        present = ready(name)
        if type(present) is not bool:
            raise ValueError('Expected a Boolean readiness flag')
        status = check(*sample())
        if status or not present:
            return outcome(status or 'WAITING')
        ids = _roster(keys(name),slot['n'])
        _checked(_digest(ids),slot['roster_id'],'ordered identities')
        status = check(*sample())
        if status:
            return outcome(status)

        def open_rows():
            # Renewal claims the roster before invoking this reader. A missed
            # deadline here leaves CHECKING in force and no reading is opened.
            a,t = sample()
            if a['state']!='CHECKING' or check(a,t):
                raise PermissionError('Admission window closed')
            return rows(name)

        kind = tr['plan']['design'].get('task_kind','regression')
        event = track.observe(encoder, _reader(kind,open_rows), name=name, keys=ids)
        current = track.status()
        _checked(current['tip'],event['event_id'],'new tip')
    except (Exception,KeyboardInterrupt):
        # Never retry here, return protected exception text or guess a new tip.
        return outcome('INTERRUPTED')
    return dict(status='COMMITTED',name=name,tip=event['event_id'],action=event['action'],
                passed=event['passed'],state=current['state'],deployable=False,
                human_review=current['state']!='ACTIVE')
