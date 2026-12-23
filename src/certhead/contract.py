"""Public specification. All choices must be independent of protected records."""
from dataclasses import asdict, dataclass
from fractions import Fraction as F
from math import comb
from .privacy import rr_ratio
from .optimizer import books
from .bounds import grid_requirement


def _decimal(x, name, minimum, maximum):
    try:
        v = F(str(x))
        if v < minimum or v > maximum or v.denominator > 10**16:
            raise ValueError
    except (ValueError, ZeroDivisionError, OverflowError):
        raise ValueError(f"Invalid {name}. Expected a budget or rate between {minimum} and {maximum}.") from None
    return v


@dataclass(frozen=True)
class Contract:
    encoder_id: str
    task: str
    mode: str                       # regression, probability or classification
    train_epsilon: object
    assessment_epsilon: object
    input_epsilon: object
    risk_limit: object
    confidence: object = "0.95"
    grid: int = 10
    max_outputs: int | None = None
    max_leaves: int = 4

    layout: str = "nodes"
    mechanism: str = "geometric"
    catalog: object = None
    target_grid: int = 32
    gain: object = None
    summary_gap: object = None
    gap_basis: str = ""

    def __post_init__(self):
        for identifier in (self.encoder_id, self.task):
            if not isinstance(identifier, str) or not identifier.strip() or len(identifier)>200:
                raise ValueError("Specify a public encoder version and public task name")
        if self.mode not in ("regression", "probability", "classification"):
            raise ValueError("Choose regression, probability or classification")
        for name, lo, hi in (
            ("train_epsilon", F(1,100), 20),
            ("assessment_epsilon", F(1,100), 20),

            ("confidence", F(1,2), F("0.999999")),
            ("risk_limit", 0, 1),
        ):
            object.__setattr__(self, name, _decimal(getattr(self,name),name,lo,hi))
        eps = self.input_epsilon
        if isinstance(eps,str) and eps.startswith("log(") and eps.endswith(")"):
            exact = _decimal(eps[4:-1], "response ratio", 1, 10**8)
            object.__setattr__(self,"input_epsilon",f"log({exact})")
        else:
            object.__setattr__(self,"input_epsilon",_decimal(eps,"input_epsilon",0,20))
        if self.mechanism not in ("geometric","laplace"):
            raise ValueError("Expected geometric or laplace mechanism")
        if self.layout not in ("nodes","leaves"):
            raise ValueError("layout must be nodes or leaves")
        if self.gain is not None:
            gain=_decimal(self.gain,"gain",0,1)
            if gain==0:
                raise ValueError("gain must be positive")
            object.__setattr__(self,"gain",gain)
        if not isinstance(self.gap_basis,str) or len(self.gap_basis)>500:
            raise ValueError("Invalid public source for the summary bound")
        if self.summary_gap is not None:
            if not self.gap_basis.strip():
                raise ValueError("An external summary-gap bound requires an explicit public justification")
            object.__setattr__(self,"summary_gap",_decimal(self.summary_gap,"summary_gap",0,1))
        if type(self.max_leaves) is not int or not 1<=self.max_leaves<=1024:
            raise ValueError("Invalid max_leaves")
        if self.max_outputs is None:
            object.__setattr__(self,"max_outputs",grid_requirement(self.max_leaves,self.ratio))
        if type(self.target_grid) is not int or not 1<=self.target_grid<=1024:
            raise ValueError("Invalid target grid")
        if self.mode != "regression":
            object.__setattr__(self,"target_grid",1)
        for name, max_value in (("grid",1000),("max_outputs",1024),("max_leaves",1024)):
            v = getattr(self,name)
            if type(v) is not int or not 1 <= v <= max_value:
                raise ValueError(f"Invalid {name}")
        if self.mode == "classification":
            object.__setattr__(self,"grid",1)
            object.__setattr__(self,"max_outputs",min(2,self.max_outputs))

        if self.catalog is not None:
            object.__setattr__(self,"catalog",tuple(books(self.grid,self.max_outputs,self.catalog)))

    def check_size(self, tree):
        if self.max_leaves > tree.leaves:
            raise ValueError("max_leaves exceeds the number of finest leaves")
        books = len(self.catalog) if self.catalog is not None else comb(self.grid + self.max_outputs + 1, self.max_outputs)-1
        if books * tree.leaves * (self.max_outputs+self.max_leaves) > 12_000_000:
            raise ValueError("Search too large for the reference implementation. Reduce depth, grid, outputs or leaves.")

    @property
    def ratio(self):
        if isinstance(self.input_epsilon,str):
            return F(self.input_epsilon[4:-1])
        return rr_ratio(self.input_epsilon)

    @property
    def scale(self):
        if self.mode=="regression" and self.mechanism=="laplace":
            return 1 << 1074
        return self.target_grid

    @property
    def metric(self):
        return {"classification":"binary error rate", "regression":"mean squared error",
                "probability":"binary squared error (Brier score)"}[self.mode]

    def to_dict(self):
        data={k:str(v) if isinstance(v,F) else v for k,v in asdict(self).items()}
        if self.catalog is not None:
            data["catalog"]=[list(t) for t in self.catalog]
        return data
