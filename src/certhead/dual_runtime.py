"""Trusted device and receiver interfaces. No networking or automatic reporting."""
from copy import deepcopy
from dataclasses import dataclass, field
from fractions import Fraction as F

from .bounds import clip, sampling
from .ledger import PrivacyLedger
from .privacy import randomize
from .tree import PublicTree


@dataclass(frozen=True)
class Decision:
    """A local or decoded result. Never serialize a device decision to the receiver."""
    score: F
    flag: bool


@dataclass(frozen=True)
class RemoteDecoder:
    """This is the only component needed by the remote prediction service."""
    scores: tuple
    threshold: F

    def decode(self, message):
        if type(message) is not int or not 0<=message<len(self.scores):
            raise ValueError('Invalid randomized index')
        score=self.scores[message]
        return Decision(score,score>=self.threshold)


@dataclass(frozen=True)
class _Local:
    encoder: object=field(repr=False)
    encoder_id: str
    tree: PublicTree
    mask: int
    ratio: F
    charge: F
    ledger: object=field(repr=False)
    limit: F

    def index(self,x):
        if getattr(self.encoder,'encoder_id',None)!=self.encoder_id:
            raise ValueError('Changed local encoder')
        v=self.encoder(x)
        if getattr(self.encoder,'encoder_id',None)!=self.encoder_id:
            raise ValueError('Encoder changed during inference')
        return (self.mask >> self.tree.route(v))&1

    def reserve(self,subject):
        if self.ledger is None:
            raise PermissionError('Reporting disabled. Configure a private query ledger first.')
        self.ledger.reserve_query(subject,ratio=self.charge,limit=self.limit)


@dataclass(frozen=True)
class RemoteClient:
    """Only the returned integer may be sent. Locally held data is never serialized."""
    _local: _Local=field(repr=False)
    decoder: RemoteDecoder

    def message(self,x,*,subject='shared'):
        self._local.reserve(subject)
        j=self._local.index(x)
        return randomize(j,len(self.decoder.scores),self._local.ratio)


@dataclass(frozen=True)
class DeviceClient:
    """Local action and optional privacy-protected reporting are separate calls."""
    _local: _Local=field(repr=False)
    _rule: RemoteDecoder=field(repr=False)

    def decide(self,x):
        return self._rule.decode(self._local.index(x))

    def report(self,x,*,subject='shared'):
        # Call on a predeclared schedule, independently of the flag. A flag-dependent
        # choice of whether to transmit would itself reveal information.
        self._local.reserve(subject)
        flag=self.decide(x).flag
        return randomize(int(flag),2,self._local.ratio)

    def counter(self):
        return FlagCounter(self._local.ratio)


class FlagCounter:
    """Aggregate randomized flag bits only. Counts are not an estimate of true defects."""
    def __init__(self,ratio):
        self._r=F(str(ratio))
        if self._r<1:
            raise ValueError('Ratio must be at least one')
        self._n=0
        self._ones=0

    def add(self,bit):
        if type(bit) is not int or bit not in (0,1):
            raise ValueError('Expected one randomized bit')
        self._n+=1
        self._ones+=bit

    def estimate(self,confidence='0.95'):
        """Bound the local review fraction for a fixed batch with fresh independent draws."""
        conf=F(str(confidence))
        n=self._n
        r=self._r
        if n==0 or not F(1,2)<=conf<=F('0.999999'):
            raise ValueError('Need reports and a supported confidence level')
        if r==1:
            return dict(n=n,estimate=None,interval=['0','1'],confidence=str(conf))
        raw=((r+1)*F(self._ones,n)-1)/(r-1)
        radius=sampling(n,2,1-conf)*(r+1)/(r-1)
        return dict(n=n,estimate=str(clip(raw)),interval=[str(clip(raw-radius)),str(clip(raw+radius))],
                    confidence=str(conf))


def make_runtime(result,kind,encoder,ledger,query_limit_ratio):
    """Replay one independent snapshot before creating either trusted client."""
    from .dual import DualResult, MODES
    if type(result) is not DualResult or kind not in MODES:
        raise PermissionError('Expected a dual result and a known mode')
    snapshot=deepcopy(result)
    verified=snapshot.verify()[kind]
    if not verified['deployable']:
        raise PermissionError('Requires a fresh operational fit and six passing checks')
    m=snapshot.models[kind]
    if not callable(encoder) or getattr(encoder,'encoder_id',None)!=m['encoder_id']:
        raise ValueError('Use the verified local encoder')
    if ledger is None and kind=='remote':
        raise ValueError('A remote message requires an authoritative private ledger')
    db=ledger if ledger is None or isinstance(ledger,PrivacyLedger) else PrivacyLedger(ledger)
    charge=F(verified['local_ratio'])
    limit=F(m['ratio']) if query_limit_ratio is None else F(str(query_limit_ratio))
    if limit<1:
        raise ValueError('Invalid query cap')
    local=_Local(encoder,m['encoder_id'],PublicTree.from_dict(m['tree']),m['mask'],F(m['ratio']),charge,db,limit)
    rule=RemoteDecoder(tuple(F(v,m['grid']) for v in m['ticks']),F(m['threshold']))
    return RemoteClient(local,rule) if kind=='remote' else DeviceClient(local,rule)
