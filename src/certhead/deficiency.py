"""Postprocess one population certificate via equations (19) and (20).

Only public release data enter this function. A reconstruction argument, if
supplied, is an additional deterministic assumption on that same population.
"""
from fractions import Fraction as F
from math import isqrt

from .core import _digest, reconstruct


def _upper_root(x, degree):
    """Upper bound the second or third root of a nonnegative rational in [0,1]."""
    if degree not in (2, 3) or not 0 <= x <= 1:
        raise ValueError("Invalid root or radicand")
    scale = 10**18
    scaled = x * (scale**degree)
    target = -(-scaled.numerator // scaled.denominator)
    if degree == 2:
        v = isqrt(target)
        return F(v + (v*v < target), scale)
    lo, hi = -1, scale
    while lo+1 < hi:
        mid = (lo+hi)//2
        if mid**3 < target:
            lo = mid
        else:
            hi = mid
    return F(hi, scale)


def summary_deficiency(release, *, expected_id, reconstruction_mse_upper=None,
                       justification=None):
    """Bound the extra risk from summarizing H on the original target law.

    Supply a population Bundle.release and its independently retained evidence
    ID. Without additional inputs the result uses a/4. A smaller v must be a
    public, deterministic upper bound on E[(E[Y|H]-E[Y|T_pi(H)])**2] for one
    admissible pruning on the same population. An observed reconstruction MSE
    alone is insufficient. A written justification records the assumption but
    cannot verify it. This function never uses a pre-existing external gap.
    """
    if type(release) is not dict or release.get("scope") != "population":
        raise ValueError("Requires an independent population assessment")
    if not isinstance(expected_id, str) or _digest(release) != expected_id:
        raise ValueError("Untrusted population evidence ID")
    cert = reconstruct(release).certificate
    opt = cert["optimality"]
    if opt["grid_penalty"] is None or opt["summary_upper"] is None:
        raise ValueError("Proposition 4.2 requires the complete applicable decoder grid")
    ratio = F(cert["ratio"])
    a = ((ratio-1)/(ratio+1))**2
    terms = {"universal": a/4}
    v = None
    if reconstruction_mse_upper is not None:
        if type(reconstruction_mse_upper) not in (int, str, F):
            raise ValueError("Use an exact nonnegative rational bound")
        try:
            v = F(reconstruction_mse_upper)
        except (ZeroDivisionError, ValueError):
            raise ValueError("Invalid mean squared reconstruction bound") from None
        if not 0 <= v <= 1:
            raise ValueError("Use a reconstruction bound in [0,1]")
        if type(justification) is not str or not justification.strip():
            raise ValueError("Document one permitted summary and its public bound")
        terms.update(root=a*_upper_root(v, 2),
                     power=6*_upper_root((a*v)**2, 3))
    elif justification is not None:
        raise ValueError("Specify the bound being justified")
    gap = min(terms.values())
    fitted = F(cert["risk"]["exact_upper"])
    expanded = F(opt["summary_upper"])
    return dict(format="certhead-deficiency-1", scope="population",
                evidence_id=cert["evidence_id"], model_id=cert["model_id"],
                confidence=cert["confidence"], ratio=str(ratio),
                a_epsilon=str(a), summary_gap_allowance=str(gap),
                terms={k: str(val) for k,val in terms.items()},
                reconstruction_mse_upper=None if v is None else str(v),
                justification=justification, conditional_on_public_bound=v is not None,
                grid_penalty=opt["grid_penalty"], finite_excess_upper=opt["excess_upper"],
                summary_upper=str(expanded), fitted_risk_upper=str(fitted),
                full_representation_excess_upper=str(min(fitted, expanded+gap)))
