"""Full evidence comparison and compatibility with the preserved Phase 12.17 release."""
from copy import deepcopy
from pathlib import Path
import certhead_unified as u
from ._margins import check, digest

OLD="0.1.0rc1"
DATA=Path(__file__).resolve().parent/"data"
FILES=("request","report","receipt","pipeline","pipeline-local","summary","verified-local")
FLAGS=dict(operating_permission=False,field_validation=False,external_replication=False)
ENVIRONMENT=dict(machine="x86_64",system="Linux",python="3.12.16",
                 packages={"numpy":"2.3.5","onnxruntime":"1.23.2","tokenizers":"0.22.1"})


def same(x,y,message):
    check(u.canonical(x)==u.canonical(y),message)


def seal(x):
    x.pop("report_sha256",None)
    x["report_sha256"]=digest(x)
    return x


def release(report):
    check(type(report) is dict and type(report.get("versions")) is dict,"Missing software identity")
    version=report["versions"].get("certhead-unified")
    check(version in (OLD,u.__version__),"Unsupported report version")
    return version


def as_release(current,version):
    """Project an independently recomputed record into the requested, known schema."""
    check(version in (OLD,u.__version__),"Unsupported report version")
    x=deepcopy(current)
    x["versions"]["certhead-unified"]=version
    return seal(x)


def pipeline_as(current,version):
    x=deepcopy(current)
    for item in [x["language"]]+[v[k] for v in x["variants"].values() for k in ("head","intervention")]:
        item["report"]=as_release(item["report"],version)
    return seal(x)


def receipt_for(report):
    return dict(format="certhead.unified.receipt/1",verified=True,kind=report["kind"],
                mode=report["mode"],status=report["decision"]["status"],
                input_sha256=report["input_sha256"],report_sha256=report["report_sha256"],**FLAGS)


def pipeline_summary(report):
    return dict(mode=report["mode"],report_sha256=report["report_sha256"],
                variants={k:v["summary"] for k,v in report["variants"].items()},
                operating_permission=False)


def expected_records(chain,version):
    """Reconstruct every field under the archived identity and environment assumptions."""
    standard=pipeline_as(chain,version)
    local=deepcopy(standard)
    local["mode"]="local_inference"
    request=local["language"]["input"]
    request["data"]["source"]="local_inference"
    report=local["language"]["report"]
    report.update(input_sha256=digest(request),mode="local_inference")
    report["scope"]["evidence"]="Local inference with six verified files."
    report["result"]["language"].update(reran_models=True,environment=deepcopy(ENVIRONMENT))
    seal(report)
    seal(local)
    return {"request":request,"report":report,"receipt":receipt_for(report),
            "pipeline":standard,"summary":pipeline_summary(standard),
            "pipeline-local":local,"verified-local":dict(pipeline_summary(local),verified=True)}


def compare(records,chain,required_version=None):
    """No caller-supplied flags or claims are copied into the expected calculations."""
    check(type(records) is dict and set(records)==set(FILES),"Seven language records required")
    version=release(records["report"])
    if required_version is not None:
        check(version==required_version,"Different software release")
    expected=expected_records(chain,version)
    for key in FILES:
        same(records[key],expected[key],"Inconsistent language record "+key+".json")
    return dict(format="certhead.evidence.receipt/1",verified=True,records_checked=len(FILES),
                version=version,verified_by=u.__version__,ran_models=False,
                scope="Archived consistency against score replay and the stated host. No fresh inference.",
                pipeline_sha256=expected["pipeline"]["report_sha256"],
                local_report_sha256=expected["report"]["report_sha256"],
                records_sha256={k:digest(v) for k,v in expected.items()},**FLAGS)


def read_records(directory):
    return {key:u.load(Path(directory)/(key+".json")) for key in FILES}


def audit_bundle(directory):
    from .pipeline import calculate
    return compare(read_records(directory),calculate())


def self_check():
    from .pipeline import calculate
    index=u.load(DATA/"index.json")
    check(set(index["examples"])==set(u.EXAMPLES),"Reference example inventory")
    decisions={}
    for key in u.EXAMPLES:
        record=u.assess(u.example(key))
        previous=as_release(record,OLD)
        check(previous["report_sha256"]==index["examples"][key],"Earlier calculation differs for "+key)
        decisions[key]=record["decision"]["status"]
    chain=calculate()
    check(pipeline_as(chain,OLD)["report_sha256"]==index["pipeline"],"Earlier linked record differs")
    rec=compare(read_records(DATA/"evidence"),chain,u.__version__)
    return dict(format="certhead.distribution.receipt/1",verified=True,verified_by=u.__version__,
                examples_checked=len(decisions),decisions=decisions,earlier_version=OLD,
                pipeline_verified=True,pipeline_sha256=chain["report_sha256"],
                records_checked=rec["records_checked"],ran_models=False,
                scope="Bundled records and fixed registered cases only.",**FLAGS)
