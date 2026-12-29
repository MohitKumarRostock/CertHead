"""Local paired scoring of a fixed, artificial response catalogue.

Adapted from CertHead Phase 12.16 for integrated local scoring.
Use a fresh, trusted local cache. This module has no network or download path.
"""
from hashlib import sha256, file_digest
import json
import math
from pathlib import Path
import platform

ROOT = Path(__file__).resolve().parent / "data"
PLAN = "733f8feaeab40d51dfab5892def89ec7b6917ae92b653f2b00a375615c06499b"
FILES = ("tokenizer.json", "encoder_model_quantized.onnx", "decoder_model_quantized.onnx")
ROLES = {"primary": "small", "alternative": "base"}
UNIT = 10**9


def require(ok, label):
    if not ok:
        raise ValueError(label)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def digest(obj):
    return sha256(canonical(obj)).hexdigest()


def read_checked(path, expected):
    content = path.read_bytes()
    require(sha256(content).hexdigest() == expected, f"Unexpected contents of {path.name}")
    return json.loads(content)


def experiment():
    plan = read_checked(ROOT / "plan.json", PLAN)
    spec = read_checked(ROOT / "prompts.json", plan["input_sha256"])
    return plan, spec


def validate_cache(cache, spec):
    for key in ROLES.values():
        for name in FILES:
            with (cache / key / name).open("rb") as handle:
                value = file_digest(handle, "sha256").hexdigest()
            require(value == spec["models"][key][name], f"Different file for {key}/{name}")


def inputs(spec, swap):
    for row in spec["cases"]:
        message = row["record"]
        if swap and row["code"] == 1:
            left, right = message.split(" Order ")
            require(left.startswith("Order ") and left.endswith(".") and right.endswith("."),
                    "Unexpected second-order block")
            message = "Order " + right + " " + left
        yield spec["template"].format(instruction=spec["instruction"], record=message,
                                      target=row["target"])


def score(folder, spec, texts, np, ort, tokenizers):
    tok = tokenizers.Tokenizer.from_file(str(folder / FILES[0]))

    def ids(text):
        return tok.encode(text, add_special_tokens=False).ids + [1]

    paths = [ids(sentence) for sentence in spec["responses"]]
    require(paths == spec["token_ids"] and
            [tok.decode(path) for path in paths] == spec["responses"], "Unexpected tokenization")
    cfg = ort.SessionOptions()
    cfg.intra_op_num_threads = cfg.inter_op_num_threads = 1
    encoder, decoder = [ort.InferenceSession(str(folder / name), cfg,
                                             providers=["CPUExecutionProvider"])
                        for name in FILES[1:]]
    for text in texts:
        source = np.asarray([ids(text)], dtype=np.int64)
        require(source.shape[1] <= 512, "Input exceeds the fixed context")
        mask = np.ones_like(source)
        state, = encoder.run(["last_hidden_state"], {"input_ids": source, "attention_mask": mask})
        # Only a previously emitted prefix and the start token enter each decoder call.
        branches = {}
        for path in paths:
            for pos, token in enumerate(path):
                branches.setdefault(tuple(path[:pos]), []).append(token)
        require(len(branches) == 10, "Different catalogue")
        values = {}
        for prior, targets in branches.items():
            feed = {"input_ids": np.asarray([[spec["decoder_start"], *prior]], dtype=np.int64),
                    "encoder_attention_mask": mask, "encoder_hidden_states": state}
            raw, = decoder.run(["logits"], feed)
            logits = raw[0, -1].astype(np.float64)
            require(np.isfinite(logits).all(), "Nonfinite score")
            logits -= logits.max()
            logz = math.log(float(np.exp(logits).sum()))
            for token in set(targets):
                values[prior + (token,)] = round(UNIT * (float(logits[token]) - logz))
        logp = [[values[tuple(path[:i])] for i in range(1, len(path) + 1)] for path in paths]
        choice = max(range(len(paths)), key=lambda k: sum(logp[k]))
        yield dict(answer=choice, text=spec["responses"][choice], logp_nano=logp)


def register(plan, spec, texts, scored):
    cases = []
    for row, text, a, b in zip(spec["cases"], texts, scored["primary"],
                                scored["alternative"], strict=True):
        cases.append(dict(id=row["id"], code=row["code"], prompt=text,
                          primary=a, alternative=b, reference=row["reference"]))
    # Preserve the previous canonical register schema for the unmodified prompts.
    return dict(format="certhead.generated.register/1", prompts_sha256=plan["input_sha256"],
                **ROLES, responses=spec["responses"], scale=UNIT, cases=cases,
                operating_permission=False)


def category(a, b, ref):
    if a == b:
        return 0 if a == ref else 1
    if b == ref:
        return 2
    return 3 if a == ref else 4


def aggregate(name, plan, record):
    counts = [[0] * 5 for _ in range(2)]
    for case in record["cases"]:
        j = category(case["primary"]["answer"], case["alternative"]["answer"], case["reference"])
        counts[case["code"]][j] += 1
    require([sum(r) for r in counts] == [15, 15], "Incomplete register")
    return dict(format="certhead.counts.review/1", name=name, responses=plan["responses"],
                allowance=plan["allowance"], counts=counts)


def compare(before, after):
    result = {}
    for role, name in ROLES.items():
        changes, controls, treated, repairs, harms = [], 0, 0, 0, 0
        for u, v in zip(before["cases"], after["cases"], strict=True):
            require(all(u[k] == v[k] for k in ("id", "reference", "code")), "Misaligned cases")
            require((u["prompt"] != v["prompt"]) == bool(u["code"]), "Misaligned prompts")
            if u["code"] == 0:
                if u[role] == v[role]:
                    controls += 1
            elif u[role]["logp_nano"] != v[role]["logp_nano"]:
                treated += 1
            x, y, z = u[role]["answer"], v[role]["answer"], u["reference"]
            if x != y:
                changes.append(dict(id=u["id"], code=u["code"], before=x, after=y, reference=z))
                repairs += int(y == z)
                harms += int(x == z)
        result[name] = dict(changes=changes, restored=repairs, lost=harms,
                            unchanged_score_controls=controls, changed_score_treatments=treated)
    return result


def baseline(plan, register, original):
    actual = digest(register)
    require(actual == plan["baseline_score_record_sha256"], "Baseline score comparison failed "
            f"(observed {actual}). No archived substitution.")
    require(original["counts"] == plan["baseline_counts"], "Baseline count comparison failed")


def calculate(cache):
    plan, spec = experiment()
    validate_cache(cache, spec)
    import numpy as np
    import onnxruntime as ort
    import tokenizers
    original, changed = list(inputs(spec, False)), list(inputs(spec, True))
    n = len(original)
    scores = {role: list(score(cache / name, spec, original + changed, np, ort, tokenizers))
              for role, name in ROLES.items()}
    a = register(plan, spec, original, {k: v[:n] for k, v in scores.items()})
    b = register(plan, spec, changed, {k: v[n:] for k, v in scores.items()})
    # Bind the altered prompts to the declared transformation and source.
    b["format"] = "certhead.order_sensitivity.register/1"
    b["plan_sha256"] = PLAN
    b["variant"] = "swap"
    first, second = aggregate("orders", plan, a), aggregate("orders_swap", plan, b)
    baseline(plan, a, first)
    paired = compare(a, b)
    errors = [sum(row[1] + row[4] for row in table["counts"]) for table in (first, second)]
    predictions = [all(item["unchanged_score_controls"] == 15 for item in paired.values()),
                   any(c["code"] == 1 for d in paired.values() for c in d["changes"]),
                   errors[1] >= 6]
    summary = dict(format="certhead.order_sensitivity.run/1", plan_sha256=PLAN,
                   engine="local_cpu", files_verified=6,
                   python=platform.python_version(), system=platform.system(), machine=platform.machine(),
                   packages=dict(numpy=np.__version__, onnxruntime=ort.__version__,
                                 tokenizers=tokenizers.__version__),
                   register_sha256=dict(orders=digest(a), orders_swap=digest(b)),
                   score_entries_per_register=n * 2 * 3 * 6, encoder_calls=4*n, decoder_calls=40*n,
                   baseline_reproduced=True, paired=paired, both_wrong=errors,
                   predictions_confirmed=predictions, controls_match=predictions[0],
                   external_replication=False, operating_permission=False)
    return {"orders": first, "orders_swap": second, "run": summary}, [a, b]
