"""Check exact finite decision bounds using only the Python standard library."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import sys


MASKS = ('00', '01', '10', '11')
CAP = F(1, 10)
ZERO = F(0)
# (primary loss, primary loss minus alternative loss) in column order.
STATES = ((0, 0), (1, 0), (1, 1), (0, -1), (1, 0))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, names):
    check(type(obj) is dict and obj.keys() == set(names), 'Unexpected record fields')


def array(obj, length):
    check(type(obj) is list and len(obj) == length, 'Array length or type')
    return obj


def integer(x, least, most):
    check(type(x) is int and least <= x <= most, 'Integer type or range')
    return x


def rational(x):
    check(type(x) is str and len(x) <= 120
          and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*)?', x), 'Rational required')
    value = F(x)
    check(str(value) == x, 'Noncanonical rational')
    return value


def read_document(path):
    def unique(pairs):
        data = dict(pairs)
        check(len(data) == len(pairs), 'Repeated field')
        return data

    def refuse(_):
        raise ValueError('Only integers and exact rational strings are allowed')

    with Path(path).open('rb') as stream:
        data = stream.read(1_048_577)
    check(len(data) <= 1_048_576, 'Document exceeds 1 MiB')
    return json.loads(data.decode('utf-8'), object_pairs_hook=unique,
                      parse_float=refuse, parse_constant=refuse)


def digest(data):
    text = json.dumps(data, sort_keys=True, separators=(',', ':'), ensure_ascii=True,
                      allow_nan=False)
    return sha256(text.encode('ascii')).hexdigest()


def validate(data):
    fields(data, ('name', 'format', 'counts', 'responses', 'allowance'))
    check(data['format'] == 'certhead.counts.review/1', 'Input version')
    check(type(data['name']) is str and
          re.fullmatch(r'[a-z][a-z0-9_-]{0,47}', data['name']), 'Study name')
    q = integer(data['responses'], 2, 32)
    n = 0
    for row in array(data['counts'], 2):
        n += sum(integer(v, 0, 5000) for v in array(row, 5))
        check(q > 2 or row[-1] == 0, 'Binary catalogue with two distinct wrong answers')
    integer(n, 1, 5000)
    integer(data['allowance'], 0, n)
    return n


def adverse(blocks, r):
    """Sum the r largest decreases, counting multiplicities but never expanding cases."""
    lost = ZERO
    for decrease, available in sorted(blocks, reverse=True):
        used = min(r, available)
        lost += used * decrease
        r -= used
        if not r:
            break
    return lost


class Region:
    """One eligibility map. Each half-space is alpha*a + beta*b + gamma*t <= rhs."""

    def __init__(self, data, n, mask):
        self.n = n
        self.groups = []
        for s, row in enumerate(data['counts']):
            for column, size in enumerate(row):
                if size:
                    alternatives = STATES[:2] if column < 2 else STATES[2:2+min(data['responses'], 3)]
                    self.groups.append((mask[s] == '1', size, STATES[column], alternatives))
        self.u = F(sum(size for eligible, size, _, _ in self.groups if eligible), n)
        self.triangle = [(-1, 1, 0, 0), (1, -4, 0, 0), (self.u, 1-self.u, 0, CAP)]
        self.planes = {}

    def direct(self, a, b, r):
        c = self.u*a + (1-self.u)*b
        constant = (F(1, 5), (1-c)/5, -F(1, 250)-c/50, -F(1, 250))
        sums = [ZERO]*4
        cuts = [[] for _ in range(4)]
        for eligible, size, original, reachable in self.groups:
            substituted = a if eligible else ZERO
            called = a if eligible else b

            def terms(x, gain):
                # Per-case contributions before averaging and adding the constants.
                improvement = substituted*gain
                return (improvement-x, (called-1)*x, improvement, improvement-gain)

            reference = terms(*original)
            lowest = map(min, zip(*(terms(*state) for state in reachable)))
            for j, floor in enumerate(lowest):
                sums[j] += size * reference[j]
                cuts[j].append((reference[j]-floor, size))
        return tuple(constant[j] + (sums[j]-adverse(cuts[j], r))/self.n
                     for j in range(4))

    def rows(self, r):
        if r not in self.planes:
            v = CAP/(1+3*self.u)
            origin = self.direct(ZERO, ZERO, r)
            diagonal = self.direct(CAP, CAP, r)
            tilted = self.direct(4*v, v, r)
            centroid = self.direct((CAP+4*v)/3, (CAP+v)/3, r)
            rows = []
            for d, e, f, test in zip(origin, diagonal, tilted, centroid):
                check(d+e+f == 3*test, 'Affine interpolation failed')
                p = ((f-d)/v - (e-d)/CAP)/3
                q = (e-d)/CAP - p
                rows.append((-p, -q, 1, d))
            self.planes[r] = rows
        return self.planes[r]

    def nominal_domain(self, level):
        return self.triangle + [(x, y, 0, d-level) for x, y, _, d in self.rows(0)]


def feasible(domain, a, b):
    return all(x*a+y*b <= bound for x, y, _, bound in domain)


def corners(domain):
    """All extreme points, including segment endpoints and singleton faces."""
    vertices = set()
    for (x, y, _, d), (w, z, _, e) in combinations(domain, 2):
        determinant = x*z-y*w
        if determinant:
            a = F(d*z-e*y, determinant)
            b = F(e*x-d*w, determinant)
            if feasible(domain, a, b):
                vertices.add((a, b))
    return vertices


def dual_bound(rows, terms, value):
    check(type(terms) is list and 1 <= len(terms) <= 3, 'Sparse bound length')
    total = [ZERO]*4
    previous = -1
    for term in terms:
        index, weight = array(term, 2)
        previous = integer(index, previous+1, len(rows)-1)
        multiplier = rational(weight)
        check(multiplier > 0, 'Nonpositive multiplier')
        for j, coefficient in enumerate(rows[index]):
            total[j] += multiplier * coefficient
    check(total[:3] == [0, 0, 1], 'Bound does not isolate the margin')
    check(total[3] <= value, 'Insufficient upper bound')


def maximum(record, regions, domains, r):
    fields(record, ('value', 'mask', 'a', 'b', 'dual'))
    value = rational(record['value'])
    fields(record['dual'], domains)
    for m, domain in domains.items():
        dual_bound(domain + regions[m].rows(r), record['dual'][m], value)
    mask = record['mask']
    check(type(mask) is str and mask in domains, 'Ineligible witness mask')
    a = rational(record['a'])
    b = rational(record['b'])
    check(feasible(domains[mask], a, b), 'Rates outside the required domain')
    check(min(regions[mask].direct(a, b, r)) == value, 'Margin not attained')
    return value


def verify(data, proof):
    n = validate(data)
    fields(proof, ('format', 'input_sha256', 'first_failure', 'checks',
                   'operating_permission'))
    check(proof['format'] == 'certhead.margin.proof/1', 'Proof version')
    check(proof['operating_permission'] is False, 'Permission must be false')
    identity = digest(data)
    check(proof['input_sha256'] == identity, 'Different input')
    first = [integer(x, 0, n) for x in array(proof['first_failure'], 3)]
    check(first == sorted(first), 'Inconsistent failure order')
    selected = data['allowance']
    radii = sorted({0, selected, *first, *(k-1 for k in first if k)})
    records = proof['checks']
    fields(records, map(str, radii))
    for record in records.values():
        fields(record, ('A', 'B', 'L'))

    regions = {m: Region(data, n, m) for m in MASKS}
    triangles = {m: region.triangle for m, region in regions.items()}
    nominal = maximum(records['0']['L'], regions, triangles, 0)
    faces = {}
    vertices = []
    for m, region in regions.items():
        domain = region.nominal_domain(nominal)
        boundary = corners(domain)
        if boundary:
            faces[m] = domain
            for a, b in boundary:
                check(min(region.direct(a, b, 0)) == nominal, 'Incorrect nominal face')
                vertices.append((region, a, b))
    check(vertices, 'Empty nominal maximizing set')

    margins = {}
    for r in radii:
        record = records[str(r)]
        family = nominal if r == 0 else maximum(record['L'], regions, triangles, r)
        high = maximum(record['B'], regions, faces, r)
        low = min(min(region.direct(a, b, r)) for region, a, b in vertices)
        check(low == rational(record['A']), 'Incorrect minimum over recorded optima')
        check(low <= high <= family <= nominal, 'Incorrect margin order')
        margins[r] = (low, high, family)
        for value, failure in zip(margins[r], first):
            check((value > 0) == (r < failure), 'Incorrect first failure')
    check(margins[0] == (nominal,)*3, 'Inconsistent original margins')
    return {
        'format': 'certhead.margin.receipt/1',
        'input_sha256': identity,
        'proof_sha256': digest(proof),
        'first_failure': first,
        'selected': [str(value) for value in margins[selected]],
        'radii_checked': radii,
        'dual_bounds_checked': (len(regions)+len(faces))*len(radii),
        'primal_witnesses_checked': 2*len(radii),
        'nominal_vertices_checked': len(vertices),
        'operating_permission': False,
        'external_replication': False,
        'field_validation': False
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('proof', type=Path)
    args = parser.parse_args()
    try:
        receipt = verify(read_document(args.input), read_document(args.proof))
    except (ValueError, OSError, TypeError, ArithmeticError, RecursionError) as exc:
        # A malformed document must never yield a receipt.
        print('Verification failed. ' + str(exc), file=sys.stderr)
        return 2
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
