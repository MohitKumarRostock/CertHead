"""No external connections, datasets or personal inputs. Synthetic temporary ledger only."""
from http.client import HTTPConnection
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import urlsplit

from certhead import IdentityEncoder, PrivacyLedger, Renewal, design_operations, renewal_schedule
from certhead.core import _digest
from certhead.live20 import create_server, snapshot


class LocalMonitor(TestCase):
    @staticmethod
    def _keys(name, n=5000):
        return tuple(f'artificial-{name}-{i}' for i in range(n))

    @staticmethod
    def _rows(keys):
        for i, key in enumerate(keys):
            yield key, ((i // 2) % 2, i % 2), (25, 75)[i % 2]

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.now = 2000000000

        class Clock(Renewal):
            @staticmethod
            def _now():
                return self.now

        for name in ('operations_math', 'upgrade_math'):
            stub = patch(f'certhead.{name}.laplace_noise', return_value=0)
            stub.start()
            self.addCleanup(stub.stop)
        self.path = Path(tmp.name)
        self.db = self.path/'test.sqlite'
        self.ledger = PrivacyLedger(self.db)
        self.trial = self.path/'trial'
        self.encoder = IdentityEncoder('private-encoder-name')
        ref, screen, train = (self._keys(role, n) for role, n in
                              [('ref', 120), ('screen', 2000), ('train', 256)])
        policy = dict(miss='3', false_alarm='1', review='1/10', capacity='3/5')
        design = design_operations(
            self.encoder, lambda: self._rows(ref), name='Synthetic trial', unit='kg',
            lower=0, upper=100, ambient=1, score_index=1, cuts=[0.5], policy=policy,
            n_screen=len(screen), n_train=len(train), n_test=5000)
        periods = [dict(name='first', n=5000, policy=policy),
                   dict(name='second', n=5000, policy=dict(policy, capacity='1/4'))]
        plan = renewal_schedule(design, periods, ttl_seconds=60)
        self.pin = _digest(plan)
        self.writer = Clock.start(
            self.encoder, plan, lambda: self._rows(screen), lambda: self._rows(train),
            reference_keys=ref, screen_keys=screen, train_keys=train, ledger=self.ledger,
            cohort='artificial', out=self.trial, expected_id=self.pin, disjoint=True)
        self.monitor = Clock(self.trial, PrivacyLedger(self.db, create=False), self.pin)

    def _observe(self, name):
        keys = self._keys(name)
        self.writer.observe(self.encoder, lambda: self._rows(keys), name=name, keys=keys)

    def test_distinguish_evidence_from_current_authority(self):
        before = self.ledger.status()
        self.assertEqual(snapshot(self.monitor)['state'], 'PENDING')
        self._observe('first')
        view = snapshot(self.monitor)
        self.assertTrue(view['active'])
        self.assertFalse(view['deployable'])
        self.assertEqual(len(view['periods'][0]['checks']), 9)
        self.assertEqual(view['expires'], self.now+60)
        self.now += 60
        expired = snapshot(self.monitor)
        self.assertEqual(expired['state'], 'EXPIRED')
        self.assertEqual(expired['expiry_reason'], 'TTL')
        self.assertFalse(expired['active'])
        self.assertEqual(expired['periods'], view['periods'])
        self._observe('second')
        end = snapshot(self.monitor)
        self.assertEqual(end['state'], 'SUSPENDED')
        self.assertIsNone(end['expires'])
        self.assertTrue(end['complete'])
        self.assertEqual([e['passed'] for e in end['periods']], [9, 8])
        self.assertEqual(end['periods'][1]['checks'][-1]['status'], 'REJECTED')
        self.assertEqual(self.ledger.status(), before)

    def test_rollback_is_durable_and_missing_evidence_fails_closed(self):
        self._observe('first')
        self.now -= 1
        self.assertEqual(snapshot(self.monitor)['expiry_reason'], 'ROLLBACK')
        self.now += 5
        self.assertEqual(snapshot(self.monitor)['state'], 'EXPIRED')
        (self.trial/'period-01'/'event.json').write_text('{}')
        self.assertEqual(snapshot(self.monitor), dict(state='UNAVAILABLE', active=False,
                                                      deployable=False, periods=[]))

    def test_mid_assessment_and_wrong_id(self):
        wrong = Renewal(self.trial, self.ledger, '0'*64)
        self.assertFalse(snapshot(wrong)['active'])
        keys = self._keys('first')
        def reader():
            view = snapshot(self.monitor)
            self.assertEqual(view['state'], 'CHECKING')
            self.assertFalse(view['active'])
            return self._rows(keys)
        self.writer.observe(self.encoder, reader, name='first', keys=keys)
        self.assertTrue(snapshot(self.monitor)['active'])

    def test_local_get_and_strict_origin(self):
        self._observe('first')
        with create_server(self.monitor) as server:
            parsed = urlsplit(server.url)
            self.assertEqual(parsed.hostname, '127.0.0.1')
            self.assertRegex(parsed.path, r'^/[a-f0-9]{64}/$')
            worker = Thread(target=server.serve_forever, kwargs=dict(poll_interval=0.01),
                            daemon=True)
            worker.start()
            def request(suffix='', headers=None, method='GET'):
                conn = HTTPConnection(parsed.hostname, parsed.port, timeout=3)
                try:
                    conn.request(method, parsed.path+suffix, headers=headers or {})
                    response = conn.getresponse()
                    self.assertEqual(response.getheader('Cache-Control'), 'no-store')
                    self.assertIsNone(response.getheader('Set-Cookie'))
                    self.assertIsNone(response.getheader('Access-Control-Allow-Origin'))
                    return response.status, response.read()
                finally:
                    conn.close()
            try:
                status, body = request()
                self.assertEqual(status, 200)
                self.assertIn(b'setInterval(poll,5000)', body)
                self.assertNotIn(b'__NONCE__', body)
                self.assertNotIn(b'Synthetic trial', body)
                code, payload = request('status', {'Origin': 'http://'+parsed.netloc})
                self.assertEqual(code, 200)
                self.assertEqual(json.loads(payload), snapshot(self.monitor))
                for private in ('assessment', 'symbol', 'raw', 'reference_id', 'event_id',
                                'private-encoder-name', 'test.sqlite', self.pin):
                    self.assertNotIn(private.encode(), payload)
                for headers in ({'Host':'localhost'}, {'Origin':'https://other.invalid'},
                                {'Sec-Fetch-Site':'cross-site'}):
                    self.assertEqual(request('status', headers), (403, b''))
                self.assertEqual(request('status', method='POST'), (403, b''))
                self.assertEqual(request('status?x=1'), (403, b''))
                self.assertEqual(request('predict'), (403, b''))
                self.assertEqual(self.ledger.status()['queries']['reservations'], 0)
            finally:
                server.shutdown()
                worker.join()
