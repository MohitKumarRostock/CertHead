"""TrustworthyAI facade. Private calls use the operator's persistent ledger."""
from dataclasses import dataclass, field
from fractions import Fraction as F
from pathlib import Path
from .assurance import Requirements, assert_replay, evaluate_requirements, save_assurance, verify_assurance
from .core import Bundle, _dump, _client_config, _server_config, fit_and_certify
from .contract import Contract
from .holdout import fit_fixed_holdout
from .tree import PublicTree
from .ledger import PrivacyLedger


@dataclass(frozen=True)
class TaskModel:
    bundle: Bundle
    requirements: Requirements
    encoder: object = field(repr=False)
    ledger: PrivacyLedger = field(repr=False)
    subject: str = field(repr=False)
    max_ratio: object = field(repr=False)
    planning: dict | None = None

    def certificates(self):
        return self.bundle.certificates

    def verify(self):
        replay=assert_replay(self.bundle)
        return evaluate_requirements(replay.certificate,self.requirements)

    @property
    def decision(self):
        return self.verify()["decision"]

    def save(self,path):
        self.verify()
        self.bundle.save(path)
        save_assurance(self.bundle,self.requirements,path)
        if self.planning is not None:
            _dump(Path(path)/"public_design.json",self.planning)
        return verify_assurance(path,self.requirements)[1]

    def deploy(self,path):
        """Write local provisioning files only after every check passes."""
        policy=self.verify()
        if not policy["deployable"]:
            raise PermissionError("Deployment blocked by the verified four-part policy")
        p=Path(path)
        p.mkdir(parents=True,exist_ok=False)
        _dump(p/"client.json",_client_config(self.bundle.model))
        _dump(p/"server.json",_server_config(self.bundle.model))
        _dump(p/"assurance.json",policy)
        return p

    def predict(self,x,*,subject=None):
        """One accounted, local query for an approved model. Return the decoded score."""
        if self.decision!="CERTIFIED":
            raise PermissionError("Policy must pass before the prediction interface can be used")
        ident=self.bundle.model["encoder_id"]
        if getattr(self.encoder,"encoder_id",ident)!=ident:
            raise ValueError("Encoder version mismatch")
        client=self.bundle.client(self.encoder,encoder_id=ident)
        self.ledger.reserve_query(self.subject if subject is None else subject,
            ratio=self.bundle.certificates["input_privacy"]["likelihood_ratio_upper"],
            limit=self.max_ratio)
        return self.bundle.server().decode(client.privatize(x))


class TrustworthyAI:
    """Freeze a public design, then fit a single head and issue four certificates.

    The default training cap equals the per-run central budget. Repeating a
    release requires a larger cap declared before the first reservation.
    The default local cap permits one full-cost message per opaque stream.
    """
    def __init__(self,*,encoder, prediction_risk, training_privacy, inference_privacy,
                 optimality_tolerance, confidence="0.95", task="Task-specific score",
                 encoder_id=None, mode="probability", scope="population", tree=None,
                 depth=2, max_leaves=None, grid=10, max_outputs=None, layout="leaves",
                 mechanism="geometric", assessment_privacy=None, gain=None,
                 ledger="certhead-ledger.sqlite", cohort="shared", subject="shared",
                 central_limit=None, query_limit_ratio=None, requirements=None,
                 auto_configure=False):
        if not callable(encoder):
            raise ValueError("A fixed local encoder is required")
        identity=encoder_id or getattr(encoder,"encoder_id",None)
        if not identity or getattr(encoder,"encoder_id",identity)!=identity:
            raise ValueError("Name and version the frozen encoder")
        if scope not in ("population","fixed_holdout"):
            raise ValueError("Specify population or fixed_holdout")
        if type(depth) is not int or not 0<=depth<=10:
            raise ValueError("Invalid depth")
        if tree is not None and not isinstance(tree,PublicTree):
            raise ValueError("Expected a PublicTree")
        if scope=="fixed_holdout" and (mode=="regression" or layout!="leaves"):
            raise ValueError("The fixed holdout requires binary outcomes and leaf counts")
        cap=max_leaves if max_leaves is not None else min(4,tree.leaves if tree else 2**depth)
        self.encoder,self.tree,self.depth=encoder,tree,depth
        self.spec=Contract(encoder_id=identity,task=task,mode=mode,train_epsilon=training_privacy,
                assessment_epsilon=training_privacy if assessment_privacy is None else assessment_privacy,
                input_epsilon=inference_privacy,risk_limit=prediction_risk,grid=grid,confidence=confidence,
                max_leaves=cap,max_outputs=max_outputs,layout=layout,mechanism=mechanism,gain=gain)
        self.ledger=ledger if isinstance(ledger,PrivacyLedger) else PrivacyLedger(ledger)
        self.cohort,self.subject,self.scope=cohort,subject,scope
        self.auto_configure=auto_configure
        budget=max(self.spec.train_epsilon,self.spec.assessment_epsilon)
        self.central_limit=budget if central_limit is None else F(str(central_limit))
        self.query_limit=self.spec.ratio if query_limit_ratio is None else F(str(query_limit_ratio))
        default=Requirements(prediction_risk,optimality_tolerance,budget,inference_privacy)
        self.limits=(default if requirements is None else requirements if isinstance(requirements,Requirements)
                     else Requirements(**requirements))

    def fit(self,training_data,assessment_data,*,public=None):
        spec,tree=self.spec,self.tree
        design=None
        public_keys=set()
        if tree is not None:
            if public is not None or self.auto_configure:
                raise ValueError("Choose a fixed tree or a separate public design set")
        else:
            if public is None:
                raise ValueError("Provide an independent public design set or a fixed tree")
            rows=list(public)
            for key,_,_ in rows:
                if not isinstance(key,str) or not key.strip() or key in public_keys:
                    raise ValueError("Invalid or duplicate public role key")
                public_keys.add(key)
            if self.auto_configure:
                from .planning import plan_public
                options={} if self.auto_configure is True else dict(self.auto_configure)
                spec,tree,design=plan_public(self.encoder,rows,spec,scope=self.scope,**options)
            else:
                tree=PublicTree.from_public([self.encoder(x) for _,x,_ in rows],
                                           self.depth,targets=[y for _,_,y in rows])
        spec.check_size(tree)
        self.ledger.reserve_training(self.cohort,train_epsilon=spec.train_epsilon,
            assessment_epsilon=spec.assessment_epsilon,limit=self.central_limit)
        def checked(rows):
            for key,x,y in rows:
                if key in public_keys:
                    raise ValueError("Duplicate public and protected role keys")
                yield key,x,y
        trainer=fit_fixed_holdout if self.scope=="fixed_holdout" else fit_and_certify
        bundle=trainer(encoder=self.encoder,tree=tree,train=checked(training_data),
                       assessment=checked(assessment_data),contract=spec)
        return TaskModel(bundle,self.limits,self.encoder,self.ledger,self.subject,self.query_limit,design)
