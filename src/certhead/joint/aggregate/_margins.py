# Modified by the CertHead project for aggregate evaluation, Phase 12.37. See NOTICE.
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import re

FLAGS = dict(operating_permission=False, external_replication=False, field_validation=False,
             release_authorized=False, commercial_clearance=False)


def same(x, y, message):
    def canonical(value):
        return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)
    check(canonical(x) == canonical(y), message)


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
