"""Check earlier findings without generating the expected answers from the candidate."""
from pathlib import Path
import hashlib
import json


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()


def compare():
    import certhead_unified as u
    reference = json.loads(Path(__file__).with_name("reference.json").read_bytes())
    n = 0
    for key,group in reference["phase1215"].items():
        for r,pin in enumerate(group["digests"]):
            result = u.assess(dict(group["source"],allowance=r))["result"]
            if digest(result["finding"]) != pin:
                raise ValueError((key,r,"Earlier finding differs"))
            n += 1
    for key,pins in reference["phase1216"].items():
        result = u.assess(u.example(key))["result"]
        if {field:digest(result[field]) for field in pins} != pins:
            raise ValueError((key,"Earlier input, finding or proof differs"))
    for test in reference["earlier_controls"]:
        check = u.assess(test["input"])["result"]["verification"]
        if [check["selected"],check["first_failure"]] != [test["margins"],test["first_failure"]]:
            raise ValueError("Earlier margins or failures differ")
    return dict(earlier_findings=n,earlier_triplets=len(reference["phase1216"]),
                earlier_controls=len(reference["earlier_controls"]))


if __name__=="__main__":
    print(json.dumps(compare(),sort_keys=True))
