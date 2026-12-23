"""Per-release trust policy. Compare exact bounds before rounding anything for display."""
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
from .bounds import log_bracket
from .core import _read_json, _dump, canonical, reconstruct, verify


def _nonnegative(x):
    if isinstance(x,bool):
        raise ValueError("Expected a nonnegative maximum")
    try:
        value=F(str(x))
    except (ValueError,ZeroDivisionError,OverflowError):
        raise ValueError("Invalid maximum") from None
    if value<0:
        raise ValueError("A maximum cannot be negative")
    return value


@dataclass(frozen=True)
class Requirements:
    risk: object
    excess: object
    central: object
    local: object

    def __post_init__(self):
        for key in ("risk","excess","central","local"):
            raw=getattr(self,key)
            if key=="local" and str(raw).startswith("log(") and str(raw).endswith(")"):
                ratio=_nonnegative(raw[4:-1])
                if ratio<1:
                    raise ValueError("Local ratio must be at least 1")
                object.__setattr__(self,key,f"log({ratio})")
            else:
                number=_nonnegative(raw)
                if key in ("risk","excess") and number>1:
                    raise ValueError("Expected a risk or excess limit in [0,1]")
                object.__setattr__(self,key,number)

    def to_dict(self):
        return {name:str(getattr(self,name)) for name in ("risk","excess","central","local")}


def _interval(lo,hi,max_value):
    if not 0<=lo<=hi:
        raise ValueError("Conflicting interval")
    return "CERTIFIED" if hi<=max_value else "REJECTED" if lo>max_value else "INCONCLUSIVE"


def evaluate_requirements(certificate, requirements):
    """Check a verified certificate against an explicit operational policy.

    For privacy we compare the certified accounting caps, not estimates of
    leakage. REJECTED on such a check is a policy decision.
    """
    c=certificate
    req=requirements if isinstance(requirements,Requirements) else Requirements(**requirements)
    r,o=c["risk"],c["optimality"]
    lo,hi=F(r["exact_lower"]),F(r["exact_upper"])
    excess=F(o["excess_upper"])
    lower=F(o.get("paired_grid_lower","0"))
    if lower>excess:
        # Never issue a positive aggregate decision from inconsistent bounds.
        status="INCONCLUSIVE"
    else:
        status=_interval(lower,excess,req.excess)
    joint=F(c["joint_epsilon"])
    ratio=F(c["certificates"]["input_privacy"]["likelihood_ratio_upper"])
    if isinstance(req.local,str):
        privacy="CERTIFIED" if ratio<=F(req.local[4:-1]) else "REJECTED"
    else:
        log_low,log_high=log_bracket(ratio)
        if not str(c["input_epsilon"]).startswith("log("):
            log_high=min(log_high,F(c["input_epsilon"]))
        privacy=_interval(log_low,log_high,req.local)
    states={"risk":_interval(lo,hi,req.risk),"excess":status,
            "central":"CERTIFIED" if joint<=req.central else "REJECTED","local":privacy}
    decision=("REJECTED" if "REJECTED" in states.values() else
              "INCONCLUSIVE" if "INCONCLUSIVE" in states.values() else "CERTIFIED")
    return dict(format="certhead-policy-1",model_id=c["model_id"],evidence_id=c["evidence_id"],
                scope=c["scope"],confidence=c["confidence"],requirements=req.to_dict(),
                optimality_benchmark="declared finite family",checks=states,decision=decision,
                deployable=decision=="CERTIFIED")


def save_assurance(bundle,requirements,path):
    report=evaluate_requirements(bundle.certificate,requirements)
    _dump(Path(path)/"assurance.json",report)
    return report


def verify_assurance(path,requirements=None):
    bundle=verify(path)
    item=_read_json(Path(path)/"assurance.json")
    expected=evaluate_requirements(bundle.certificate,requirements if requirements is not None
                                   else item["requirements"])
    if canonical(item)!=canonical(expected):
        raise ValueError("Assurance policy or decision mismatch")
    return bundle, expected


def assert_replay(bundle):
    replay=reconstruct(bundle.release)
    if (canonical(bundle.model)!=canonical(replay.model) or
        canonical(bundle.certificate)!=canonical(replay.certificate)):
        raise ValueError("Model or certificate differs from its evidence")
    return replay
