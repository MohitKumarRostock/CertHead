"""One request and verification interface for distinct CertHead assessments."""
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import json
import math

from . import _margins as m
from . import _joint, _language, _policy, stable

__version__ = "0.1.0rc2"
REQUEST = "certhead.unified.request/1"
REPORT = "certhead.unified.assessment/1"
EXAMPLES = ("head","head_low","head_high","history","sdk","tie","adjustment",
            "inspection","main","hidden","delayed","stress","orders","orders_swap",
            "joint","joint_relaxed")
EXPECTED = {"certhead-ai":"2.1.0","certhead-review":"0.1.0rc1"}
__all__ = ["assess","example","verify","load","save","EXAMPLES","__version__"]


def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False,
                      ensure_ascii=True).encode("ascii")


def load(path):
    """Read a bounded UTF-8 JSON file, rejecting duplicate fields and nonfinite numbers."""
    def unique(items):
        obj = dict(items)
        m.check(len(obj)==len(items),"Duplicate JSON field")
        return obj

    def number(value):
        x = float(value)
        m.check(math.isfinite(x),"Nonfinite JSON number")
        return x

    with Path(path).open("rb") as stream:
        raw = stream.read(2_097_153)
    m.check(len(raw)<=2_097_152,"File exceeds 2 MiB")
    return json.loads(raw.decode("utf8"),object_pairs_hook=unique,
                      parse_constant=number,parse_float=number)


def save(path,obj):
    """Write a new JSON document without overwriting existing evidence."""
    data = (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False,ensure_ascii=True)+"\n").encode("ascii")
    with Path(path).open("xb") as stream:
        stream.write(data)


def _check_versions():
    for project, pin in EXPECTED.items():
        m.check(version(project)==pin,"Expected "+project+" "+pin)


def example(name):
    """Return a fresh, editable, explicit request for one of the documented studies."""
    if name not in EXAMPLES:
        raise ValueError("Unknown example")
    if name.startswith("head"):
        kind = "head"
        data = dict(stable.example(),ratio={"head":4,"head_low":3,"head_high":5}[name])
    elif name in ("history","sdk"):
        kind,data = "history",dict(study=name)
    elif name in ("orders","orders_swap"):
        kind,data = "language",dict(study=name,source="score_replay")
    elif name in ("joint","joint_relaxed"):
        kind,data = "joint",dict(study="composition",ratio_limit="4" if name=="joint" else "21/5")
    else:
        from certhead_review import example as register
        kind,data = "finite",register(name)
    return dict(format=REQUEST,kind=kind,data=data)


def _public(data):
    """An artificial row is [signal, reference, primary, alternative]."""
    m.fields(data, ("format","public_artificial","name","responses","allowance","rows"))
    m.check(data["public_artificial"] is True,"Expected public artificial rows")
    q = m.integer(data["responses"],2,32)
    m.check(type(data["rows"]) is list and 1<=len(data["rows"])<=5000,"Expected 1 to 5000 cases")
    cells = [[0]*5 for _ in range(2)]
    for row in data["rows"]:
        s,y,p,v = m.array(row,4)
        m.integer(s,0,1)
        for c in (y,p,v):
            m.integer(c,0,q-1)
        cells[s][_language.adapter.category(p,v,y)] += 1
    return dict(format="certhead.counts.review/1",name=data["name"],
                allowance=data["allowance"],responses=q,counts=cells)


def _counts(data):
    import certhead_review as review
    m.validate(data)
    return _policy.inspect(data,review.evaluate(data),review.prove(data))


def _decision(result):
    low,high,best = map(m.F,result["verification"]["selected"])
    if best<=0:
        return "family_excluded","No permitted rule meets every strict requirement at this allowance."
    if high<=0:
        return "revision_required","An admissible rule succeeds only after leaving the original optima."
    if low<=0:
        return "some_original_optima","The choice among originally optimal rules changes the decision."
    return "all_original_optima","Every originally optimal rule meets the requirements at this allowance."


def _dispatch(kind,data,cache):
    m.check(type(data) is dict,"Expected a data object")
    m.check(cache is None or kind=="language","A cache is used only for explicit model inference")
    if kind=="history":
        m.fields(data,("study",))
        m.check(data["study"] in ("history","sdk"),"Unknown history")
        sdk = data["study"]=="sdk"
        mode = "artificial_replay" if sdk else "historical_replay"
        result = stable.frozen() if sdk else stable.history()
        status = "history_verified"
        explanation = ("The same head was certified and subsequently suspended when the capacity check failed."
                       if sdk else "Five historical decisions reproduced. Authorization intervals limited service.")
        scope = dict(privacy="Original central releases and a fixed local channel. Replay adds no privacy spend.",
                     risk="The nine original checks apply only to the recorded assessment cohorts.",
                     evidence=("One frozen artificial SDK history." if sdk else
                               "Historical wind measurements with simulated service timing."),
                     limits="A valid replay records earlier actions. It grants no new authorization.")
    elif kind=="head":
        mode = "public_counts"
        result = stable.assess(data)
        status = "requirements_met" if result["joint_support"] else "requirements_failed"
        explanation = ("Both fixed requirements are met." if result["joint_support"] else
                       "The fitted head misses the " + (" and ".join(
                           name for name,k in [("squared error","risk_met"),("message privacy","privacy_met")]
                           if not result[k])) + " requirement.")
        scope = dict(privacy="One randomized index from a fixed head. The probability ratio must be at most four.",
                     risk="Exact expected squared score error at most 1/5 on the assessment table.",
                     evidence="Separate artificial fit and assessment counts for four input cells.",
                     limits="No central privacy claim for fitting and no inference to future cases.")
    elif kind in ("finite","language"):
        if kind=="language":
            m.fields(data,("study","source"))
            mode = data["source"]
            m.check(mode in ("score_replay","local_inference") and
                    (cache is not None)==(mode=="local_inference"), "Model mode and local cache must agree")
            x,record = _language.calculate(data["study"],cache)
            evidence = ("Local inference with six verified files." if cache is not None else
                        "Replay of stored token scores for 30 artificial requests.")
        else:
            mode = "public_pairs" if data.get("format")=="certhead.paired.public/1" else "aggregate"
            x = _public(data) if mode=="public_pairs" else data
            evidence = ("Public artificial rows reduced to ten counts." if mode=="public_pairs" else
                        "Supplied counts of paired predictions and recorded references.")
        result = _counts(x)
        if kind=="language":
            result["language"] = record
        status,explanation = _decision(result)
        scope = dict(privacy="One selected position or skip for a fixed rule. One eligibility bit changes. Ratio at most four.",
                     risk="Strict overall and uncalled error below 1/5 and positive savings against both alternatives.",
                     evidence=evidence,limits="No privacy for counts, prompts, scores, replies or logs. Fixed register only.")
    elif kind=="joint":
        m.fields(data,("study","ratio_limit"))
        m.check(data["study"]=="composition","Unknown joint study")
        mode = "exact_composition"
        status,result = _joint.calculate(m.rational(data["ratio_limit"]),_counts)
        explanation = {
            "requirements_met":"A checked instruction meets the joint observation limit and all four strict requirements.",
            "transcript_limit_failed":"The uncalled error requirement forces a joint ratio strictly above 79/19.",
            "unresolved":"No tested rule succeeds. The analytical exclusion does not apply at this limit."
        }[status]
        scope = dict(privacy="All five randomized indices and one instruction. One input position changes.",
                     risk="Four strict intervention requirements on the exact artificial distribution.",
                     evidence="A stable binary head and an intervention evaluated on 200 artificial cases.",
                     limits="The final answer and logs are outside the observation. Two rules are tested. The minimum ratio is not identified.")
    else:
        raise ValueError("Unsupported assessment kind")
    return mode,dict(status=status,explanation=explanation),scope,result


def assess(request, *, cache=None):
    """Run a typed request. Native head and finite tables can also be supplied directly."""
    _check_versions()
    m.check(type(request) is dict,"Expected a request object")
    raw = canonical(request)
    m.check(len(raw)<=2_097_152 and request==json.loads(raw),"Expected JSON-compatible request")
    value = json.loads(raw)
    if value.get("format")=="certhead.head.table/1":
        kind,data = "head",value
    elif value.get("format") in ("certhead.counts.review/1","certhead.paired.public/1"):
        kind,data = "finite",value
    else:
        m.fields(value,("format","kind","data"))
        m.check(value["format"]==REQUEST and type(value["kind"]) is str,"Request format")
        kind,data = value["kind"],value["data"]
    mode,decision,scope,result = _dispatch(kind,data,cache)
    report = dict(format=REPORT,kind=kind,mode=mode,decision=decision,scope=scope,result=result,
                  input_sha256=sha256(raw).hexdigest(),versions=dict(EXPECTED,**{"certhead-unified":__version__}),
                  external_replication=False,field_validation=False,operating_permission=False)
    report["report_sha256"] = m.digest(report)
    return json.loads(canonical(report))


def verify(request, report, *, cache=None, receipt=None):
    """Require equality with a complete replay from a separately specified request."""
    m.check(type(report) is dict and report.get("format")==REPORT,
            "Full assessment required. Save it with assess INPUT --out NEW without --summary.")
    m.check(report.get("operating_permission") is False,"Operating permission must be false")
    m.check(m.digest(request)==report.get("input_sha256"),"Different input")
    m.check(m.digest({k:v for k,v in report.items() if k!="report_sha256"})==
            report.get("report_sha256"),"Changed report")
    from .evidence import as_release, release
    expected = as_release(assess(request,cache=cache),release(report))
    m.check(canonical(expected)==canonical(report),"Replay differs from the submitted report")
    from .evidence import receipt_for, same
    observed = receipt_for(expected)
    if receipt is not None:
        same(observed, receipt, "Receipt differs from the recomputed verification result")
    return observed


def audit(directory):
    """Check all seven files of an archived CertHead language study offline."""
    from .evidence import audit_bundle
    return audit_bundle(directory)


from .screen import screen


def check():
    """Recompute examples and verify the complete distribution evidence offline."""
    from .evidence import self_check
    return self_check()


__all__ += ["audit", "check", "screen"]
