"""An exact check of the finite shared-error ceiling using a tangent inequality."""
from fractions import Fraction as Q
import json
from math import ceil, floor


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def f(u):
    return Q(191, 1000) - Q(9, 200)*u


def g(u):
    return Q(37, 200) + Q(4, 5)*u/(3+10*u) - Q(9, 200)*u


def calculate():
    # Let d = D/n be the fraction of shared errors and u = j/n the
    # eligible fraction. Positive slacks require d < f(u) and d < g(u).
    # At the crossing U, f is decreasing and g has positive derivative m.
    # As g''(u) = -48/(3+10u)^3, g lies below its tangent at U.
    U = Q(9, 370)
    M = f(U)
    m = Q(12, 5)/(3+10*U)**2 - Q(9, 200)
    check(M == g(U) == Q(14053, 74000) and m > 0, "Intersection")
    # Thus d < M. A target t <= d also forces t < M + m*(u-U)
    # and t < f(u). Both endpoints for u are excluded.
    t = Q(342, 1801)
    left = U - (M-t)/m
    right = (Q(191, 1000)-t)/Q(9, 200)
    check(0 < left < U < right < 1, "Empty or invalid interval")

    pairs = triples = 0
    retained = []
    for n in range(1, 5001):
        # ceil(t*n) <= D < ceil(M*n) includes equality at the target.
        for D in range(ceil(t*n), ceil(M*n)):
            pairs += 1
            # floor(left*n)+1 <= j < ceil(right*n) excludes both ends.
            for j in range(floor(left*n)+1, ceil(right*n)):
                triples += 1
                u = Q(j, n)
                # The saving against the primary forces h/n > 3(1+3u)/200.
                # Using the least such integer h weakens both error tests.
                h = floor(Q(3, 200)*(1+3*u)*n) + 1
                if h > j:
                    continue
                # At a fixed u, the largest possible a and the largest
                # (c-b)/(1-b) both occur with c=1/10 and a=4b.
                c = Q(1, 10)
                b = c/(1+3*u)
                a = 4*b
                if Q(D, n)+(1-a)*Q(h, n) >= Q(1, 5):
                    continue
                if Q(D+h, n) >= Q(1, 5)+Q(4, 5)*(c-b)/(1-b):
                    continue
                retained.append(dict(n=n, D=D, j=j, h=h))
    check(pairs == triples == 138, "Different enumeration counts")
    check(retained == [dict(n=1801*k, D=342*k, j=44*k, h=29*k) for k in (1, 2)],
          "Unexpected retained tuple")

    # Attainment at allowance zero. In each retained tuple every eligible
    # case is a primary error, h can be corrected, and the remaining j-h
    # are shared errors. All harms H occur among the ineligible cases.
    witnesses = []
    for x in retained:
        n, D, j, h = (x[key] for key in ("n", "D", "j", "h"))
        H = 60*(n//1801)
        shared_ineligible = D-(j-h)
        both_right = n-j-H-shared_ineligible
        check(min(j-h, h, shared_ineligible, H, both_right) >= 0, "Case counts")
        u = Q(j, n)
        # The priority construction realizes the following rates.
        b = Q(1, 10)/(1+3*u)
        a = 4*b
        c = u*a+(1-u)*b
        slacks = [Q(1, 5)-(D+h-a*h)/n,
                  (1-c)/5-((1-b)*shared_ineligible+(1-a)*j)/n,
                  a*h/n-Q(1, 250)-c/50,
                  (H-(1-a)*h)/n-Q(1, 250)]
        check(Q(D, n) == t and c == Q(1, 10) and min(slacks) > 0, "Attainment")
        witnesses.append(dict(**x, H=H, slacks=list(map(str, slacks))))
    return dict(maximum_cases=5000, maximum=str(t), continuous_upper_limit=str(M),
                crossing=str(U), tangent_slope=str(m),
                open_eligible_fraction_interval=[str(left), str(right)],
                size_and_shared_error_pairs=pairs, triples_checked=triples,
                witnesses_at_allowance_zero=witnesses, external_replication=False,
                field_validation=False, operating_permission=False)


if __name__ == "__main__":
    print(json.dumps(calculate(), indent=2, sort_keys=True))
