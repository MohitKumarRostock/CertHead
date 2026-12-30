"""Single-decision, public-evidence assessments. No operating permission."""
from pathlib import Path
from .bridge import make as from_census
from .radius import radius as dependence_limit
from .robust import load, calculate, verify
from .prior import verify as verify_prior
from . import aggregate

__all__ = ["issue", "verify", "from_census", "dependence_limit", "load",
           "example", "verify_prior", "aggregate"]
EXAMPLES = ("census", "joint", "separate", "marginal", "tighter", "terms", "supplier", "audit")


def example(name):
    """Return a fresh artificial case, original census or terms."""
    if name not in EXAMPLES:
        raise ValueError("Unknown example")
    return load(Path(__file__).with_name("examples") / (name + ".json"))


def issue(case, terms):
    """Issue and check a complete exact decision under separate terms.

    Verification can succeed for an unresolved or excluded decision.
    The caller must inspect status and preserve the case and terms.
    """
    record = calculate(case, terms)
    verify(case, terms, record)
    return record
