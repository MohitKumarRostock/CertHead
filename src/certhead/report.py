"""Printable, offline view of the four CertHead certificates.

This is a presentation layer. The saved decision and its exact bounds come
from the verifier. Numeric formatting never drives a test.
"""
from fractions import Fraction as F
from html import escape


_DECISIONS = {
    "MEETS_LIMIT": ("meets", "Meets the risk limit",
                    "The upper risk bound is at or below the agreed limit."),
    "ABOVE_LIMIT": ("above", "Exceeds the risk limit",
                    "The lower risk bound exceeds the agreed limit."),
    "INCONCLUSIVE": ("open", "Risk remains inconclusive",
                     "The interval reaches the limit and extends above it."),
}


def _text(x):
    return escape(str(x), quote=True)


def _exact(value):
    """Short terminating decimal or exact fraction, including privacy budgets."""
    x = F(str(value))
    scale = 1
    for places in range(17):
        if scale % x.denominator == 0:
            digits = str(abs(x.numerator) * (scale // x.denominator))
            if places:
                digits = digits.zfill(places + 1)
                digits = digits[:-places] + "." + digits[-places:]
            return ("−" if x < 0 else "") + digits
        scale *= 10
    return str(x)


def _bound(value, *, lower=False, threshold=None):
    """Round outward. Preserve a strict comparison when the threshold is close."""
    x = F(str(value))
    for places in (8, 10, 12, 16):
        scale = 10**places
        ticks = x * scale
        q = ticks // 1 if lower else -(-ticks // 1)
        rounded = F(q, scale)
        if threshold is None:
            return _exact(rounded)
        target = F(str(threshold))
        if (x < target) == (rounded < target) and (x > target) == (rounded > target):
            return _exact(rounded)
    return _exact(x)


def _position(value):
    """Decoration only. The chart has accessible numeric equivalents."""
    x = min(F(1), max(F(0), F(str(value))))
    return f"{float(x * 100):.8f}%"


def _item(label, value):
    return f"<div><dt>{_text(label)}</dt><dd>{_text(value)}</dd></div>"


def _scope(c):
    n = int(c["n_assessment"])
    if c["scope"] == "fixed_pool":
        size = int(c["pool_size"])
        return (f"Fixed pool · {size:,} records",
                f"Risk averages over all {size:,} records in this pool and the prediction "
                f"randomness. The {n:,} assessment records must be sampled uniformly "
                "without replacement. These bounds do not extend to a new population.")
    if c["scope"] == "fixed_sample":
        return ("Fixed sample", f"Risk averages over these {n:,} records and prediction randomness. "
                "The same noisy counts support fitting and assessment. Coverage concerns the "
                "release noise only. No population generalization is claimed.")
    if c["scope"] == "fixed_holdout":
        return ("Fixed holdout", f"Risk averages over {n:,} separate test records and prediction randomness. "
                "The predictor was fixed before assessment. Coverage uses the assessment noise event. "
                "These bounds do not extend to new records or writers.")
    if c["scope"] == "population":
        return ("Population",
                f"Risk averages over fresh records and the prediction randomness. "
                f"The {n:,} assessment records must be independent draws from the "
                "target distribution, independent of training and model selection.")
    raise ValueError("Unknown certificate scope")


def _optimality(o):
    family = (_bound(o["family_lower"], lower=True), _bound(o["family_upper"]))
    gamma = o["gain"]
    excess = _bound(o["excess_upper"], threshold=gamma)
    cap, required = int(o["max_outputs"]), int(o["required_outputs"])
    evidence = f"Assessment bound ≤ {_bound(o['assessment_upper'])}."
    if o["training_upper"] is not None:
        evidence = (f"Training bound ≤ {_bound(o['training_upper'])}. "
                    + evidence)
    elif "paired_grid_upper" in o:
        evidence = f"Paired bound ≤ {_bound(o['paired_grid_upper'])}."
    summary = o["summary_upper"]
    if summary is None:
        broader = "Unavailable"
        if cap < required:
            rationale = (f"The grid supports up to {cap} outputs. "
                         f"This comparison requires up to {required}.")
        else:
            rationale = "This run provides no bound for the broader class."
    else:
        broader = "≤ " + _bound(summary, threshold=gamma)
        penalty = o["grid_penalty"]
        rationale = "Same public tree and leaf limit."
        if penalty is not None:
            rationale += f" Grid allowance {_bound(penalty)}."
    full = o.get("full_representation_excess_upper")
    full_row = ""
    if full is not None:
        if summary is None:
            detail = "Uses the selected model’s upper risk bound alone."
        else:
            gap = _bound(o["summary_gap_allowance"])
            detail = (f"Summary gap allowance {gap} &nbsp;·&nbsp; "
                      f"<bdi>{_text(o['gap_basis'])}</bdi>")
        full_row = f"""<div>
          <dt>Full representation</dt><dd>≤ {_bound(full)}</dd><dd>{detail}</dd>
        </div>"""
    decision = o["gain_decision"]
    if decision == "NOT_REQUESTED":
        gain = "<b>No improvement target specified.</b>"
    else:
        terms = {"finite": ("the declared finite family", excess),
                 "summaries": ("all private predictors on the permitted summaries",
                               _bound(summary, threshold=gamma) if summary is not None else None)}
        comparison, bound = terms[o.get("benchmark", "finite")]
        if bound is None:
            raise ValueError("Missing bound for the requested comparison")
        if decision == "EXCLUDED":
            gain = (f"<b>Requested reduction of {_exact(gamma)} ruled out.</b> "
                    f"The upper bound of {bound} for {comparison} falls below the target.")
        elif decision == "UNRESOLVED":
            gain = (f"<b>Requested reduction of {_exact(gamma)} unresolved.</b> "
                    f"The upper bound of {bound} for {comparison} leaves this reduction possible.")
        else:
            raise ValueError("Unknown gain decision")
    baseline=""
    if o.get("baseline"):
        result=o["baseline"]
        lb=_bound(result["gain_lower"],lower=True,threshold=gamma)
        ub=_bound(result["gain_upper"],threshold=gamma)
        message={"CERTIFIED":"The fitted model certifies the requested improvement.",
                 "EXCLUDED":"The requested improvement is excluded across the candidate class.",
                 "UNRESOLVED":"The comparison remains unresolved."}[result["decision"]]
        baseline=(f'<p class="note"><b>{_text(result["name"])}.</b> '
                  f'Lower bound on fitted gain {lb}. Upper bound on class gain {ub}. '
                  f'{message}</p>')
    return f"""
<section aria-labelledby="optimality">
  <h2 id="optimality"><span>02</span> Model optimality</h2>
  <p class="intro">Each bound limits the selected model’s excess risk above the best risk
    in that class. The broader classes allow all locally private predictors with outputs
    in [0, 1] under squared loss at ε = log(r).</p>
  <dl class="benchmarks">
    <div>
      <dt>Declared finite family</dt><dd>≤ {excess}</dd>
      <dd>Minimum risk in [{family[0]}, {family[1]}]. {evidence}</dd>
    </div>
    <div>
      <dt>Permitted summaries</dt><dd>{broader}</dd><dd>{rationale}</dd>
    </div>
    {full_row}
  </dl>
  <p class="gain"><b>Further improvement.</b> {gain}</p>
  {baseline}
</section>"""


_STYLE = """
* {box-sizing:border-box}
:root {--ink:#132f47;--muted:#435e6d;--rule:#c8d9dc;--teal:#006b60;--wash:#eef6f5}
body {margin:0;background:#e9f0f2;color:var(--ink);font:15px/1.45 system-ui,sans-serif;
      font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
main {margin:28px auto;padding:32px 46px;background:white;max-width:980px;box-shadow:0 8px 32px #16314112}
header,.inline {display:flex;align-items:center;justify-content:space-between;gap:5px 16px;flex-wrap:wrap}
header {border-bottom:2px solid var(--ink);padding-bottom:11px}
header strong {font-size:1.23em;letter-spacing:-.035em}
header strong::before {content:"";display:inline-block;width:.64em;height:.64em;border:4px double var(--teal);
                       margin-right:8px;vertical-align:-3px}
header small,dt {text-transform:uppercase;letter-spacing:.065em;font-weight:700;color:var(--muted);font-size:.75em}
h1,h2,h3,p,dl,dd {margin:0}
h1 {font:600 2.15em/1.12 Georgia,serif;letter-spacing:-.025em;margin:18px 0 6px}
h2 {font-size:1.16em;line-height:1.2;letter-spacing:-.015em}
h2 span {color:var(--teal);font-size:.79em;letter-spacing:.045em;margin-right:7px}
.note,.intro,.meta,.foot {font-size:.91em;color:var(--muted)}
.intro {margin-top:6px}
.note {margin-top:10px}
section {margin-top:20px}
section+section,.privacy {border-top:1px solid var(--rule);padding-top:17px}
.inline strong {color:var(--teal);font-size:.91em}
.status {margin:11px 0 14px;background:var(--bg);border-left:4px solid var(--fg);padding:12px 16px}
.status h3 {color:var(--fg);font-size:1.31em;line-height:1.18;margin-bottom:4px}
.status p {font-size:.94em}
.meets {--fg:#04624d;--bg:#e6f5ef}
.above {--fg:#962d26;--bg:#fbece9}
.open {--fg:#7e4608;--bg:#fff3de}
.values {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px 16px}
.values dd {font-size:1.18em;font-weight:650;margin-top:2px;letter-spacing:-.025em}
.four div:nth-child(-n+2) dd {color:var(--teal)}
.benchmarks {margin-top:12px;background:var(--wash);padding:1px 14px}
.benchmarks div {display:grid;grid-template-columns:1.3fr 1fr 3.2fr;gap:5px 14px;
                 align-items:center;padding:9px 0}
.benchmarks div+div {border-top:1px solid var(--rule)}
.benchmarks dd:first-of-type {color:var(--teal);font-weight:700;font-size:1.05em}
.benchmarks dd+dd {font-size:.88em}
.track {height:9px;margin:20px 8px 9px;position:relative;background:#e1ebee;
        box-shadow:inset 0 0 0 1px #b4c9d1;border-radius:8px}
.track i {position:absolute}
.band {top:0;bottom:0;min-width:1px;background:var(--teal);border-radius:5px}
.point {top:50%;transform:translate(-50%,-50%);border-radius:50%;width:14px;height:14px;
        background:var(--ink);border:2px solid white;outline:1px solid var(--ink)}
.limit {top:-7px;height:23px;border-left:3px dashed #a74606;transform:translateX(-50%)}
.axis,.legend {display:flex;justify-content:space-between;color:var(--muted);font-size:.79em}
.legend {justify-content:center;gap:4px 22px;flex-wrap:wrap}
.legend span::before {display:inline-block;content:"";margin-right:6px;vertical-align:middle}
.legend span:first-child::before {width:18px;border-top:5px solid var(--teal)}
.legend span:nth-child(2)::before {border:5px solid var(--ink);border-radius:50%}
.legend span:last-child::before {height:12px;border-left:3px dashed #a74606}
.gain {margin-top:10px;font-size:.95em}
.privacy {display:grid;grid-template-columns:1fr 1fr;gap:28px;margin:18px 0}
.privacy section {margin:0;padding:0;border:none}
.privacy section+section {border-left:1px solid var(--rule);padding-left:24px}
.budget {color:var(--teal);font-size:1.15em;font-weight:650;margin:6px 0}
.privacy p:not(.budget) {font-size:.91em}
.privacy p+p {margin-top:5px}
footer {border-top:2px solid var(--ink);padding-top:10px;font-size:.87em}
footer p+p {margin-top:4px}
.foot b {color:var(--ink)}
code {font-family:ui-monospace,monospace;word-break:break-all}
@media screen and (max-width:980px) {
  main {margin:0;padding:24px 5%}
}
@media screen and (max-width:800px) {
  .values {grid-template-columns:repeat(2,minmax(0,1fr))}
  .benchmarks div {grid-template-columns:1fr auto}
  .benchmarks dd+dd {grid-column:1/-1}
  .benchmarks dd:first-of-type {max-width:45vw}
  .privacy {display:block}
  .privacy section+section {border-left:none;padding-left:0;border-top:1px solid var(--rule);
                            margin-top:17px;padding-top:17px}
  .legend {justify-content:flex-start;gap:5px 14px}
  h1 {font-size:1.78em}
  .values dd {font-size:1.07em}
}
@media screen and (max-width:350px) {
  .values {grid-template-columns:1fr}
}
@page {margin:12mm}
@media print {
  * {print-color-adjust:exact;-webkit-print-color-adjust:exact}
  body {font-size:9.5pt;line-height:1.33;background:white}
  main {margin:0;padding:0;max-width:none;box-shadow:none}
  header {padding-bottom:8px}
  h1 {font-size:1.85em;margin:12px 0 4px}
  h2 {break-after:avoid}
  .status {margin:8px 0 9px;padding:9px 12px}
  section {margin-top:13px}
  section+section,.privacy {padding-top:12px}
  .values dd {font-size:1.07em}
  .benchmarks {margin-top:9px;padding:0 11px}
  .benchmarks div {padding:7px 0}
  .track {margin-top:15px}
  .note,.gain {margin-top:7px}
  .privacy {margin:13px 0;gap:18px}
  .privacy section+section {padding-left:16px}
  .privacy,section,footer {break-inside:avoid}
}
"""


def render(certificate):
    """Create a complete offline HTML page from a verified certificate."""
    c = certificate
    risk = c["risk"]
    scope, assumptions = _scope(c)
    status, headline, reason = _DECISIONS[c["decision"]]
    confidence = _exact(100 * F(str(c["confidence"]))) + "%"
    task = _text(c["task"])
    leaves, outputs = int(c["leaves"]), int(c["outputs"])
    n_train = int(c["n_train"])
    training = (f"Training used {n_train:,} records with ε ≤ {_exact(c['train_epsilon'])}."
                if n_train else "No training records were used.")
    if c["scope"] == "fixed_sample":
        training="There was no separate training release."
    if c["scope"] == "fixed_pool":
        reserved = int(c["pool_size"]) - int(c["n_assessment"])
        if not n_train:
            training = (f"All {reserved:,} reserved records remained unused."
                        if reserved != 1 else "The reserved record remained unused.")
        branch = c.get("calculation", {}).get("returned")
        sources = {"assessment": "The model was fitted from the released assessment counts.",
                   "public": "The public model was retained.",
                   "training": "The model was fitted on the reserved records."}
        if branch in sources:
            assumptions += " " + sources[branch]
    local = str(c["input_epsilon"])
    local = _text(local) if local.startswith("log(") else _exact(local)
    ratio = _exact(c["ratio"])
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{task} · CertHead assessment</title>
<style>{_STYLE}</style>
</head>
<body>
<main>
<header><strong>CertHead</strong><small>Assessment report &nbsp; / &nbsp; v{_text(c['version'])}</small></header>
<h1><bdi>{task}</bdi></h1>
<p class="meta">{scope} &nbsp; · &nbsp; <bdi>{_text(c['metric'])}</bdi> &nbsp; · &nbsp; Lower is better</p>

<section aria-labelledby="risk">
  <div class="inline">
    <h2 id="risk"><span>01</span> Prediction risk</h2>
    <strong>Risk and optimality &nbsp;·&nbsp; ≥ {confidence} joint coverage</strong>
  </div>
  <div class="status {status}">
    <h3>{headline}</h3>
    <p>{reason}</p>
  </div>
  <dl class="values four">
    {_item('Lower bound', _bound(risk.get('exact_lower', risk['lower']), lower=True, threshold=c['limit']))}
    {_item('Upper bound', _bound(risk.get('exact_upper', risk['upper']), threshold=c['limit']))}
    {_item('Clipped estimate', _exact(risk['estimate_clipped']))}
    {_item('Risk limit', _exact(c['limit']))}
  </dl>
  <div aria-hidden="true">
    <div class="track">
      <i class="band" style="left:{_position(risk['lower'])};right:{_position(1 - F(str(risk['upper'])))}"></i>
      <i class="point" style="left:{_position(risk['estimate_clipped'])}"></i>
      <i class="limit" style="left:{_position(c['limit'])}"></i>
    </div>
    <div class="axis"><span>0</span><span>0.25</span><span>0.50</span><span>0.75</span><span>1</span></div>
    <div class="legend"><span>Risk interval</span><span>Clipped estimate</span><span>Risk limit</span></div>
  </div>
  <p class="note">{assumptions}</p>
</section>
{_optimality(c['optimality'])}

<div class="privacy">
  <section aria-labelledby="records">
    <h2 id="records"><span>03</span> Training and assessment privacy</h2>
    <p class="budget">Joint ε ≤ {_exact(c['joint_epsilon'])}</p>
    <p>Pure central differential privacy covers replacement of one record with fixed roles
    and sizes. {training} Assessment used ε ≤ {_exact(c['assessment_epsilon'])}.</p>
    <p class="note">Use disjoint roles and independent randomness. Fix the public encoder,
    tree and settings independently of protected records.</p>
  </section>
  <section aria-labelledby="inputs">
    <h2 id="inputs"><span>04</span> Input privacy</h2>
    <p class="budget">ε ≤ {local} per release</p>
    <p>Pure local differential privacy applies to a single randomized message.
    Encode and route locally. Send only the randomized index, with response weight ratio r = {ratio}.</p>
    <p class="note">Repeated releases for the same input require additional privacy accounting.</p>
  </section>
</div>
<footer>
  <p><b>Deployment requires separate review.</b> These results do not establish fairness,
  safety or performance under distribution shift.</p>
  <p class="foot"><b>Encoder</b> &nbsp; <bdi>{_text(c['encoder_id'])}</bdi> &nbsp; · &nbsp;
    {leaves:,} retained {'leaf' if leaves == 1 else 'leaves'} &nbsp; · &nbsp;
    {outputs:,} output {'index' if outputs == 1 else 'indices'} &nbsp; · &nbsp;
    Bounds rounded outward</p>
  <p class="foot"><b>Model fingerprint</b> &nbsp; <code><bdi>{_text(c['model_id'])}</bdi></code></p>
</footer>
</main>
</body>
</html>
"""
