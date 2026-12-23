"""Training, private assessment, reconstruction and separated inference roles."""
from __future__ import annotations
import hashlib
import json
from dataclasses import dataclass, field
from fractions import Fraction as F
from math import isfinite
from numbers import Real
from pathlib import Path
from typing import Callable

from .contract import Contract
from .optimizer import moments
from .privacy import randomize, fixed
from .bounds import clip
from .statistics import parameters
from .tree import PublicTree


def canonical(obj):
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _digest(data):
    return hashlib.sha256(canonical(data).encode("ascii")).hexdigest()


def _dump(file, obj):
    file.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False)+"\n", encoding="utf-8")


def _label(y, mode):
    if not isinstance(y, Real) or not 0 <= y <= 1 or not isfinite(y):
        raise ValueError("Expected a finite real target in [0,1]")
    if mode != "regression" and y not in (0,1):
        raise ValueError("Expected a binary label")
    return F.from_float(float(y))


def _read(rows, encoder, tree, spec, seen):
    # IDs are stable disjoint role keys. They never enter any released object.
    for key, x, y in rows:
        if not isinstance(key,str) or not key.strip() or key in seen:
            raise ValueError("Record keys must be nonempty and unique across both roles")
        seen.add(key)
        yield tree.route(encoder(x)), _label(y, spec.mode)


def _assigned(model):
    return tuple(index for start, end, index in model["segments"] for _ in range(start, end))


def _loss_info(model):
    ratio = F(model["ratio"])
    table = [moments(model["ticks"], model["grid"], ratio, j) for j in range(len(model["ticks"]))]
    per_leaf = [table[j] for j in _assigned(model)]
    binary = model["mode"] != "regression"
    low = min(min(v,1-2*m+v) if binary else v-m*m for m,v in per_leaf)
    high = max(max(v,1-2*m+v) for m,v in per_leaf)
    return per_leaf, low, high


def _client_config(model):
    return {"encoder_id":model["encoder_id"],"tree":model["tree"],
            "assigned":list(_assigned(model)), "size":len(model["ticks"]),
            "ratio":model["ratio"], "model_id":_digest(model)}


def _server_config(model):
    return {"ticks":model["ticks"],"grid":model["grid"],"model_id":_digest(model)}


@dataclass(frozen=True)
class Client:
    """Run on the input owner's trusted device. Bind to a verified client file."""
    encoder: Callable = field(repr=False)
    tree: PublicTree
    assigned: tuple
    size: int
    ratio: F
    model_id: str

    @classmethod
    def _create(cls, data, encoder, encoder_id):
        if encoder_id != data["encoder_id"]:
            raise ValueError("Encoder version mismatch")
        tree = PublicTree.from_dict(data["tree"])
        k = data["size"]
        if (type(k) is not int or k < 1 or len(data["assigned"]) != tree.leaves or
                any(type(j) is not int or not 0 <= j < k for j in data["assigned"]) or
                F(data["ratio"]) < 1):
            raise ValueError("Invalid client parameters")
        return cls(encoder, tree, tuple(data["assigned"]), k, F(data["ratio"]), data["model_id"])

    @classmethod
    def load(cls, path, encoder, *, encoder_id):
        return cls._create(json.loads(Path(path).read_text(encoding="utf-8")),encoder,encoder_id)

    def privatize(self, x):
        """Return only an integer. Each invocation consumes a new local privacy budget."""
        i = self.tree.route(self.encoder(x))
        return randomize(self.assigned[i], self.size, self.ratio)


@dataclass(frozen=True)
class Server:
    """The inference service requires only a decoder and a randomized integer."""
    ticks: tuple
    grid: int
    model_id: str

    @classmethod
    def _create(cls, data):
        ticks, grid = data["ticks"], data["grid"]
        if (type(grid) is not int or grid < 1 or not ticks or
                any(type(t) is not int or not 0 <= t <= grid for t in ticks)):
            raise ValueError("Invalid decoder")
        return cls(tuple(ticks), grid, data["model_id"])

    @classmethod
    def load(cls, path):
        return cls._create(json.loads(Path(path).read_text(encoding="utf-8")))

    def decode(self, message):
        if type(message) is not int or not 0 <= message < len(self.ticks):
            raise ValueError("Expected a valid randomized index")
        return F(self.ticks[message],self.grid)


@dataclass(frozen=True)
class Bundle:
    """Public postprocessing of the two noisy releases. Save to a fresh directory."""
    model: dict
    release: dict
    certificate: dict

    def client(self, encoder, *, encoder_id):
        return Client._create(_client_config(self.model), encoder, encoder_id)

    def server(self):
        return Server._create(_server_config(self.model))

    @property
    def certificates(self):
        return self.certificate["certificates"]

    def save(self, path):
        from .report import render
        root = Path(path)
        root.mkdir(parents=True, exist_ok=False)
        for name, data in _files(self).items():
            _dump(root/name, data)
        (root/"certificate.html").write_text(render(self.certificate), encoding="utf-8")


VERSION = "2.0"


def _model(spec, tree, head):
    return dict(version=VERSION, encoder_id=spec.encoder_id, mode=spec.mode, task=spec.task,
                tree=tree.to_dict(), ticks=list(head["ticks"]), grid=spec.grid,
                segments=[list(x) for x in head["segments"]], ratio=str(spec.ratio))


def _stats_check(stats, leaves, spec, assessment):
    if not isinstance(stats,dict) or set(stats)!={"n","pairs","T"}:
        raise ValueError("Malformed noisy statistics")
    if type(stats["n"]) is not int or stats["n"]<1:
        raise ValueError("Positive public sample size required")
    pairs=stats["pairs"]
    expected = leaves if spec.layout=="leaves" else 2*leaves-1
    if (not isinstance(pairs,list) or len(pairs)!=expected or
        any(not isinstance(row,list) or len(row)!=2 or
            any(type(c) is not int for c in row) for row in pairs)):
        raise ValueError("Invalid noisy integer table")
    separate = assessment and (spec.scale!=1 or spec.layout!="leaves")
    if (type(stats["T"]) is not int if separate else stats["T"] is not None):
        raise ValueError("Wrong second-moment release")


def _finish(spec, tree, model, e, lower, upper, estimate, opt, derivation):
    lo,hi=clip(lower),clip(upper)
    if lo>hi:
        raise ValueError("Inconsistent risk endpoints")
    decision=("MEETS_LIMIT" if hi<=spec.risk_limit else
              "ABOVE_LIMIT" if lo>spec.risk_limit else "INCONCLUSIVE")
    r=dict(lower=fixed(lo,False),upper=fixed(hi),estimate_clipped=fixed(clip(estimate)),
           exact_lower=str(lo),exact_upper=str(hi),limit=str(spec.risk_limit),
           decision=decision,metric=spec.metric)
    ntrain=e["training"]["n"] if e["training"] is not None else 0
    ntest=e["assessment"]["n"]
    central=dict(guarantee="pure central DP",privacy_delta=0,unit="one complete record",
                 adjacency="replacement, fixed sizes and roles",layout=spec.layout,
                 mechanism=spec.mechanism,target_scale=spec.scale,
                 train_epsilon=str(spec.train_epsilon),assessment_epsilon=str(spec.assessment_epsilon),
                 joint_epsilon=str(max(spec.train_epsilon,spec.assessment_epsilon)),
                 training_performed=bool(ntrain),n_train=ntrain,n_assessment=ntest,
                 training=parameters(tree.leaves,spec.scale,spec.train_epsilon,False,spec.layout,spec.mechanism),
                 assessment=parameters(tree.leaves,spec.scale,spec.assessment_epsilon,True,spec.layout,spec.mechanism),
                 composition="Parallel across disjoint roles. The joint budget covers the full procedure.")
    if e["scope"]=="fixed_sample":
        central.update(training=None,train_epsilon=None,joint_epsilon=str(spec.assessment_epsilon),
                       composition="Only the assessment release is made.")
    ratio=spec.ratio
    # Only assigned rows of the channel can occur. Repeated decoder values
    # can reduce privacy loss, but the random index is the protected message.
    constant=len(set(_assigned(model)))==1
    k=len(model["ticks"])
    local=dict(guarantee="pure local DP",privacy_delta=0,input_epsilon=str(spec.input_epsilon),
               ratio=str(ratio),outputs=k,assigned_probability=str(ratio/(ratio+k-1)),
               other_probability=str(1/(ratio+k-1)) if k>1 else None,
               likelihood_ratio_upper=str(1 if constant else ratio),
               unit="one fresh randomized index from local encoding and routing",
               composition="For j releases about the same input use at most j times the budget.")
    common=dict(version=VERSION,scope=e["scope"],pool_size=e.get("pool_size"),task=spec.task,
                encoder_id=spec.encoder_id,model_id=_digest(model),evidence_id=_digest(e))
    certs = {}
    for name,fields in (("risk",r),("optimality",opt),("training_privacy",central),("input_privacy",local)):
        certs[name]=dict(common,kind=name,**fields)
        if name in ("risk","optimality"):
            certs[name].update(confidence=str(spec.confidence),
                               joint_event=derivation["failure"])
    c=dict(common,mode=spec.mode,metric=spec.metric,confidence=str(spec.confidence),
           limit=str(spec.risk_limit),decision=decision,n_train=ntrain,n_assessment=ntest,
           leaves=len(model["segments"]),outputs=k,train_epsilon=central["train_epsilon"],
           assessment_epsilon=str(spec.assessment_epsilon),joint_epsilon=central["joint_epsilon"],
           input_epsilon=str(spec.input_epsilon),ratio=str(ratio),risk=r,optimality=opt,
           certificates=certs,calculation=derivation)
    return Bundle(model,e,c)


def _files(bundle):
    return {"model.json":bundle.model,"evidence.json":bundle.release,
            "certificate.json":bundle.certificate,"client.json":_client_config(bundle.model),
            "server.json":_server_config(bundle.model),
            **{name+".json":v for name,v in bundle.certificates.items()}}


def fit_and_certify(*, encoder, tree: PublicTree, train, assessment, contract: Contract):
    """Fit first, then assess on independent records. Each row is (string ID, x, y)."""
    from .population import fit
    return fit(encoder,tree,train,assessment,contract)


def _unique(pairs):
    if len(dict(pairs))!=len(pairs):
        raise ValueError("Duplicate JSON key")
    return dict(pairs)


def _read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=_unique)


def reconstruct(e):
    """Recompute every certificate, including the branch taken, from public evidence."""
    if not isinstance(e,dict) or e.get("version")!=VERSION:
        raise ValueError("Expected CertHead format 2.0. Verify older releases with their original implementation.")
    spec,tree=Contract(**e["contract"]),PublicTree.from_dict(e["tree"])
    if canonical(spec.to_dict())!=canonical(e["contract"]) or canonical(tree.to_dict())!=canonical(e["tree"]):
        raise ValueError("Noncanonical contract or tree")
    spec.check_size(tree)
    if e["scope"]=="population":
        from .population import replay
    elif e["scope"]=="fixed_holdout":
        from .holdout import replay
    elif e["scope"]=="fixed_sample":
        from .sample import replay
    elif e["scope"]=="fixed_pool":
        from .pool import replay
    else:
        raise ValueError("Unknown target law")
    return replay(e,spec,tree)


def verify(path):
    """Arithmetic replay only. Does not authenticate provenance or private randomness."""
    from .report import render
    root=Path(path)
    bundle=reconstruct(_read_json(root/"evidence.json"))
    for name,expected in _files(bundle).items():
        if canonical(_read_json(root/name))!=canonical(expected):
            raise ValueError(f"Verification mismatch in {name}")
    if (root/"certificate.html").read_text(encoding="utf-8")!=render(bundle.certificate):
        raise ValueError("Verification mismatch in certificate.html")
    return bundle
