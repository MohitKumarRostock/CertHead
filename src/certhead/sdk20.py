"""Fixed-encoder tasks, one-message inference and optional local-only HTTP transport."""
from copy import deepcopy
from fractions import Fraction
from hmac import compare_digest
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from math import isfinite
import re

from . import Renewal, design_operations, renewal_schedule
from .core import _digest, _unique
from .industrial import _checked, _string, _verify_encoder
from .operations18 import check_reference


def _reader(kind, source):
    if not callable(source):
        raise ValueError('Provide a lazy record reader')
    if kind == 'regression':
        return source
    if kind != 'binary':
        raise ValueError('Expected regression or binary')

    def binary():
        for key, raw, label in source():
            if type(label) is bool or Fraction(str(label)) not in (0, 1):
                raise ValueError('Binary labels must equal zero or one')
            yield key, raw, label
    return binary


class Task:
    """One fixed encoder and a committed, serializable renewal plan."""
    def __init__(self, encoder, plan, *, expected_id):
        self._plan = deepcopy(plan)
        _checked(_digest(self._plan), _string(expected_id), 'task schedule')
        d = self._plan['design']
        _verify_encoder(encoder, d['encoder_id'])
        if d['task_kind'] not in ('regression', 'binary'):
            raise ValueError('Unknown task type')
        if d['task_kind'] == 'binary':
            _checked([d['lower'],d['upper'],d['unit']], ['0','1','probability'], 'binary scale')
        self._encoder = encoder
        self._id = expected_id

    @classmethod
    def design(cls, encoder, reference, *, kind, name, ambient, score_index, cuts,
               n_screen, n_train, periods, lower=None, upper=None, unit=None,
               ttl_seconds=86400, minimum_gain='1/1000'):
        """Read the public reference only. Each period supplies name, n and policy."""
        periods = list(periods)
        if not periods:
            raise ValueError('Provide an initial assessment period')
        if kind == 'binary':
            if any(x is not None for x in (lower,upper,unit)):
                raise ValueError('The binary score already uses the unit interval')
            lower, upper, unit = 0, 1, 'probability'
        elif lower is None or upper is None or unit is None:
            raise ValueError('A regression task requires lower, upper and unit')
        first = periods[0]
        d = design_operations(encoder, _reader(kind, reference), name=name, unit=unit,
                              lower=lower, upper=upper, ambient=ambient, score_index=score_index,
                              cuts=cuts, n_screen=n_screen, n_train=n_train, n_test=first['n'],
                              policy=first['policy'])
        d['task_kind'] = kind
        plan = renewal_schedule(d, periods, ttl_seconds=ttl_seconds, minimum_gain=minimum_gain)
        return cls(encoder, plan, expected_id=_digest(plan))

    @property
    def plan(self):
        return deepcopy(self._plan)

    @property
    def plan_id(self):
        return self._id

    def _records(self, source):
        return _reader(self._plan['design']['task_kind'], source)

    def start(self, reference, screen, training, *, screen_keys, train_keys, ledger, cohort,
              out, expected_id, disjoint=False, prior_keys=()):
        """Verify reference identity, screen once and fit only on a positive decision."""
        _checked(self.plan_id, expected_id, 'trusted schedule')
        ref = check_reference(self._encoder, self._plan['design'], self._records(reference))
        return Renewal.start(self._encoder, self.plan, self._records(screen), self._records(training),
                             reference_keys=ref, screen_keys=screen_keys, train_keys=train_keys,
                             ledger=ledger, cohort=cohort, out=out, expected_id=expected_id,
                             disjoint=disjoint, prior_keys=prior_keys)

    def observe(self, track, rows, *, name, keys, expected_id):
        """Append a fresh labeled period to a trusted history tip."""
        _checked([track.plan_id,track.status()['tip']],[self.plan_id,expected_id],'track and current tip')
        return track.observe(self._encoder, self._records(rows), name=name, keys=keys)

    def inference(self, track, *, expected_id):
        _checked(track.plan_id, self.plan_id, 'active task')
        return Inference(track, self._encoder, expected_id=expected_id)


class Inference:
    """Pin a single authorized event. Recheck its authority on every invocation."""
    def __init__(self, track, encoder, *, expected_id):
        if not isinstance(track, Renewal):
            raise TypeError('An online renewal authority is required')
        self._track = track
        self._tip = _string(expected_id)
        self._client = track.client(encoder, expected_id=self._tip)

    def _check(self):
        state = self._track.status()
        if state['state'] != 'ACTIVE' or state['tip'] != self._tip:
            raise PermissionError('No current shadow authorization')

    @property
    def decoder(self):
        """A public mapping with no local inputs or ledger. Revoke stale copies externally."""
        self._check()
        return self._client.decoder

    def message(self, raw, *, subject):
        self._check()
        return self._client.message(raw, subject=_string(subject))

    def decode(self, symbol):
        decision = self.decoder.decode(symbol)
        self._check()
        return decision


_ALLOWED = {'host','authorization','content-length','content-type','connection',
            'user-agent','accept','accept-encoding'}


class _LocalServer(HTTPServer):
    allow_reuse_address = False

    def handle_error(self, request, client_address):
        # Request context and exception strings must stay out of stderr.
        pass


def loopback(inference, *, token, port=0):
    """Return a context-manageable HTTPServer for a trusted local process only.

    Generate the token with secrets.token_hex(32). Start serve_forever explicitly.
    Only POST /message is available. Responses contain one integer or an empty denial.
    """
    if not isinstance(inference, Inference):
        raise TypeError('Expected an active Inference instance')
    if type(token) is not str or not re.fullmatch('[0-9a-f]{64}', token):
        raise ValueError('Supply a fresh 32-byte hex secret')
    if type(port) is not int or not 0 <= port <= 65535:
        raise ValueError('Expected a port number')
    inference._check()

    class Handler(BaseHTTPRequestHandler):
        timeout = 4

        def log_message(self, *args):
            pass

        def _reply(self, body=b''):
            self.close_connection = True
            self.send_response_only(200 if body else 403)
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Type', 'application/json')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Connection', 'close')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            if body:
                self.wfile.write(body)

        def send_error(self, *args, **kwargs):
            self._reply()

        def parse_request(self):
            if self.raw_requestline != b'POST /message HTTP/1.1\r\n':
                self.request_version = 'HTTP/1.1'
                self._reply()
                return False
            return super().parse_request()

        def _read(self):
            h = self.headers
            names = [x.lower() for x in h]
            if (self.client_address[0] != '127.0.0.1' or h.defects or set(names)-_ALLOWED
                    or len(set(names)) != len(names)
                    or h.get('Host') != f'127.0.0.1:{self.server.server_port}'
                    or h.get('Content-Type') != 'application/json'
                    or not compare_digest(h.get('Authorization',''), 'Bearer '+token)
                    or not re.fullmatch('[1-9][0-9]{0,4}', h.get('Content-Length',''))):
                raise ValueError
            n = int(h['Content-Length'])
            if n > 65536:
                raise ValueError
            body = self.rfile.read(n)
            if len(body) != n:
                raise ValueError
            data = json.loads(body.decode('utf8'), object_pairs_hook=_unique)
            if type(data) is not dict or set(data) != {'subject','input'}:
                raise ValueError
            raw = data['input']
            if (type(raw) is not list or not raw or
                    any(type(x) not in (float,int) or not isfinite(x) for x in raw)):
                raise ValueError
            return inference.message(raw, subject=_string(data['subject']))

        def do_POST(self):
            try:
                value = self._read()
                if type(value) is not int or value not in (0,1,2):
                    raise ValueError
                body = str(value).encode('ascii')
            except Exception:
                body = b''
            self._reply(body)

    return _LocalServer(('127.0.0.1', port), Handler)
