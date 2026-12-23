"""UTC availability roster and separate feature/label views of ENGIE OpenOA SCADA."""
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile
from datetime import datetime, timezone
from math import sin,cos,radians,isfinite
from pathlib import Path
from .core import _digest

ZIP='be5ea66a3355286e491f5618250dc83e85252a8cb337748d7ba19edc50df6138'
MEMBER='la-haute-borne-data-2014-2015.csv'
TURBINES=['R80711','R80721','R80736','R80790']
DAY=86400
def utc(day):
    return int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp())

START=utc('2014-09-01')
END=utc('2016-01-01')
DATES=list(map(utc,['2014-09-01','2014-12-01','2015-03-01','2015-06-01','2015-09-01','2015-12-01']))
WINDOWS=[dict(name='P'+str(i+1),start=a,end=b,delay=d*DAY)
         for i,(a,b,d) in enumerate(zip(DATES,DATES[1:],(2,2,14,2,2)))]
ROLES=['reference','screen','train']+[w['name'] for w in WINDOWS]
READY={'reference':0,'screen':START,'train':START,**{w['name']:w['end']+w['delay'] for w in WINDOWS}}

class Wind:
    encoder_id='borne-direction-speed-'+sha256(Path(__file__).read_bytes()).hexdigest()
    def __call__(self,raw):
        angle,speed=map(float,raw)
        if not (isfinite(angle) and isfinite(speed)):
            raise ValueError('Invalid feature')
        return (sin(radians(angle)),cos(radians(angle)),speed)

def _roster(stream):
    if next(stream).strip()!=b'Wind_turbine_name,Date_time,Ba_avg,P_avg,Ws_avg,Va_avg,Ot_avg,Ya_avg,Wa_avg':
        raise ValueError('Unexpected source schema')
    values={}
    counts=dict(rows=0,ambiguous=0,empty=0,unused=0)
    for row in stream:
        unit,date,rest=row.rstrip().split(b',',2)
        parsed=datetime.fromisoformat(date.decode())
        if parsed.tzinfo is None or parsed.microsecond:
            raise ValueError('An offset and whole seconds are required')
        stamp=int(parsed.timestamp())
        unit=unit.decode()
        if unit not in TURBINES or stamp%600 or not utc('2014-01-01')<=stamp<END:
            raise ValueError('Unexpected SCADA coordinates')
        key=(stamp,unit)
        counts['rows']+=1
        if key in values:
            counts['ambiguous']+=1+(values[key] is not None)
            values[key]=None
        else:
            parts=rest.split(b',')
            if len(parts)!=7:
                raise ValueError('Wrong record width')
            # Availability is public. No numerical conversion during indexing.
            values[key]=(parts[6],parts[2],parts[1])
    return values,counts

class Archive:
    def __init__(self,path):
        blob=Path(path).read_bytes()
        if sha256(blob).hexdigest()!=ZIP:
            raise ValueError('Wrong OpenOA snapshot')
        with ZipFile(BytesIO(blob)) as z, z.open(MEMBER) as stream:
            values,counts=_roster(stream)
        self._data={}
        self._service={}
        self._groups={k:[] for k in ROLES}
        self._now=0
        self._drawn=set()
        self._joined=set()
        self._read=set()
        may,july=utc('2014-05-01'),utc('2014-07-01')
        for (t,unit),v in sorted(values.items()):
            if v is None:
                continue
            if not all(s.lower() not in (b'nan',b'na',b'null',b'') for s in v[:2]):
                counts['empty']+=1
                continue
            if not v[2]:
                raise ValueError('Feature availability differs from label availability')
            key=f'lhb20.{unit}.{t}'
            if t>=START and t%21600==600 and unit==TURBINES[t//21600%4]:
                self._service[t]=key
            else:
                role=('reference' if t<may else 'screen' if t<july else 'train' if t<START
                      else next((w['name'] for w in WINDOWS if t<w['end']),None))
                if role is None:
                    counts['unused']+=1
                    continue
                self._groups[role].append(key)
            self._data[key]=v
        if len(self._data)+sum(counts[k] for k in ('ambiguous','empty','unused'))!=counts['rows']:
            raise ValueError('Roster accounting error')
        self.spec=dict(windows=WINDOWS,requests=list(self._service),label_delay=2*DAY,finish=END+2*DAY)
        self.manifest=dict(archive=ZIP,member=MEMBER,turbines=TURBINES,counts=counts,
                           roles={k:dict(n=len(ids),roster=_digest(ids)) for k,ids in self._groups.items()},
                           service=dict(n=len(self._service),roster=_digest(list(self._service.values()))))
    def keys(self,role):
        return tuple(self._groups[role])
    def set_time(self,t):
        if type(t) is not int or t<self._now:
            raise ValueError('Reversed virtual time')
        self._now=t
    def rows(self,role):
        if self._now<READY[role] or role in self._read:
            raise PermissionError('Labels sealed or already processed')
        if role!='reference':
            self._read.add(role)
        for key in self._groups[role]:
            a,v,y=self._data[key]
            yield key,(float(a),float(v)),y.decode('ascii')
    def subject(self,t):
        return self._service[t]
    def features(self,t):
        if self._now!=t or t in self._drawn:
            raise PermissionError('No current feature')
        self._drawn.add(t)
        a,v=self._data[self.subject(t)][:2]
        return (float(a),float(v))
    def label(self,t):
        if self._now<t+self.spec['label_delay'] or t not in self._drawn or t in self._joined:
            raise PermissionError('Outcome not yet available')
        self._joined.add(t)
        return self._data[self.subject(t)][2].decode('ascii')
