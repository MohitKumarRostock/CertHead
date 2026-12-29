"""Compare the frozen internal predictions to an untouched Phase 12.28 archive."""
import json
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys,runpy

HERE=Path(__file__).resolve().parent
ARCHIVE="d6f6e2135729a255c0d801848bd98808acb2bbb3f9bf5421507dfbdbe63430dc"
PINS={
"forecast.py":"c8b8077df6c9cf469a4343d1f294b3f00c1cdbe35df22e45e6d8829820fe60ab",
"cases.json":"cd0f6a47fe6f497afb9db7441c2082041dce1c8d834c2231b5500b99ccc1ebfa",
"forecasts.json":"da5304d5e85f6fa8d5ede49a1c724bc3dcb12a3f49aa16daf9b6b8316618ae88"
}

def require(v,why):
    if not v:
        raise ValueError(why)

def run(path):
    require(sha256(path.read_bytes()).hexdigest()==ARCHIVE,"Different development archive")
    for name,key in PINS.items():
        require(sha256((HERE/name).read_bytes()).hexdigest()==key,"Altered "+name)
    cases=json.loads((HERE/"cases.json").read_bytes())
    expected=json.loads((HERE/"forecasts.json").read_bytes())
    rerun=runpy.run_path(str(HERE/"forecast.py"))["run"]()
    require(expected==json.loads(json.dumps(rerun,default=str)),"Forecast changed")
    require(cases.keys()==expected["results"].keys(),"Case roster")
    results={}
    with TemporaryDirectory() as work:
        with ZipFile(path) as archive:
            archive.extractall(work)
        loader=Path(work)/"CertHead-Phase-12.28-Integration"/"run.py"
        with runpy.run_path(str(loader))["activate"]() as env:
            import certhead_unified as u
            require(Path(u.__file__).resolve().is_relative_to(Path(env).resolve()),"Wrong path")
            require(u.__version__=="0.1.0rc4.dev28","Unexpected candidate")
            u.preflight()
            for name,req in cases.items():
                exp=expected["results"][name]
                out=u.evaluate(req)
                verdict=out["report"]["decision"]["status"]
                projection=out["projection"]
                row={"decision":verdict,**projection}
                for item in ("decision","regions","status","low","high"):
                    require(row[item]==exp[item],(name,item,row[item],exp[item]))
                require(out["operating_permission"] is False and out["external_replication"] is False
                        and out["field_validation"] is False,"Evidence scope")
                results[name]=dict(base=verdict,joint=row["status"],evaluation_sha256=out["evaluation_sha256"])
    return dict(software=u.__version__,archive=ARCHIVE,predictions=PINS,results=results,
                checked_corner_quantities=14*len(results),regions_compared=2*len(results),
                enumerated_completions=sum(x["total"] for x in expected["results"].values()),
                external_replication=False,field_validation=False,operating_permission=False)

if __name__=='__main__':
    print(json.dumps(run(Path(sys.argv[1])),sort_keys=True,indent=2))
