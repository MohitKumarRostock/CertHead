"""Durable clock checks for the v1.9 renewal authority.

The historical evidence format, verifier, cohort arithmetic and privacy
reservations remain those of renewal19. Live authority stays in the ledger.
"""
from . import renewal19 as original
from .renewal19 import schedule, verify_renewal
from .lifecycle import _state, _claim
from .industrial import _checked, _verify_encoder, _write

__all__ = ['Renewal', 'schedule', 'verify_renewal']


def _clock_table(db):
    db.execute("""CREATE TABLE IF NOT EXISTS ch191_clocks (
        parent TEXT PRIMARY KEY REFERENCES ch13_tracks(parent),
        tip TEXT NOT NULL, high_water INTEGER NOT NULL CHECK (high_water >= 0),
        reason TEXT CHECK (reason IN ('TTL', 'ROLLBACK', 'UNTRACKED')))""")


class Renewal(original.Renewal):
    """Persist the largest observed clock value and revoke expired event IDs."""

    @staticmethod
    def _now():
        """Integer seconds. A replay can override this method on an isolated subclass."""
        return original._now()

    @classmethod
    def _seconds(cls):
        now = cls._now()
        if type(now) is not int or not 0 <= now <= (1 << 63) - 1 - 31536000:
            raise PermissionError('A valid integer clock is required')
        return now

    @classmethod
    def start(cls, encoder, plan, screen, training, *, reference_keys, screen_keys, train_keys,
              ledger, cohort, out, expected_id, disjoint=False, prior_keys=()):
        first = cls._seconds()
        self = super().start(encoder, plan, screen, training, reference_keys=reference_keys,
                             screen_keys=screen_keys, train_keys=train_keys, ledger=ledger,
                             cohort=cohort, out=out, expected_id=expected_id,
                             disjoint=disjoint, prior_keys=prior_keys)
        with ledger._transaction(write=True) as db:
            self._sample(db, minimum=first)
        return self

    def _sample(self, db, *, minimum=0):
        # Serialize the reading with the decision. Never reset a high-water mark
        # on restart. A legacy active tip lacks a trustworthy observation record.
        _clock_table(db)
        a = _state(db, self._pin)
        _checked(a['plan'], self.plan_id, 'authority plan')
        row = db.execute('SELECT tip,high_water,reason FROM ch191_clocks WHERE parent=?',
                         (self._pin,)).fetchone()
        now = self._seconds()
        high = max(minimum, a['issued'], row[1] if row else 0)
        reason = row[2] if row else None
        if a['state'] in ('ACTIVE', 'EXPIRED'):
            if row is None or row[0] != a['tip']:
                reason = 'UNTRACKED'
            elif not reason:
                if a['state'] == 'EXPIRED':
                    reason = 'UNTRACKED'
                elif now < high:
                    reason = 'ROLLBACK'
                elif now >= a['expires']:
                    reason = 'TTL'
            if reason:
                a['state'] = 'EXPIRED'
                db.execute("UPDATE ch13_tracks SET state='EXPIRED' WHERE parent=?", (self._pin,))
        elif a['state'] == 'CHECKING' and now < high:
            # A second worker can notice a clock fault while records are being read.
            reason = 'ROLLBACK'
        high = max(now, high)
        db.execute("""INSERT INTO ch191_clocks VALUES (?,?,?,?)
                      ON CONFLICT(parent) DO UPDATE SET tip=excluded.tip,
                      high_water=excluded.high_water, reason=excluded.reason""",
                   (self._pin, a['tip'], high, reason))
        return dict(a, high_water=high, expiry_reason=reason, deployable=False), now

    def status(self):
        # Commit revocation before the inherited guard can raise PermissionError.
        with self._ledger._transaction(write=True) as db:
            state, _ = self._sample(db)
        return state

    def observe(self, encoder, rows, *, name, keys):
        # Keep the original pre-read claim and history chain. The authorization
        # clock and the period commit must share one SQLite transaction.
        tr = self.history()
        if tr['complete'] or not callable(rows):
            raise PermissionError('Need a planned next period and lazy reader')
        plan, base, events = tr['plan'], tr['base'], tr['events']
        pos = len(events)
        v = plan['periods'][pos]
        _checked(name, v['name'], 'scheduled period')
        ids = original._keys(keys, v['n'])
        c = original.period_contract(base['contract'], v)
        _verify_encoder(encoder, c['encoder_id'])
        dest = original._path(self._root, pos)
        with self._ledger._transaction(write=True) as db:
            snap, now = self._sample(db)
            ready = (now >= snap['high_water'] and snap['tip'] == tr['tip']
                     and snap['batch'] == pos and not dest.exists()
                     and snap['state'] in ('PENDING', 'ACTIVE', 'SUSPENDED', 'EXPIRED'))
            claim_error = None
            if ready:
                # A rejected roster must not roll back an observed expiration.
                db.execute('SAVEPOINT roster')
                try:
                    _claim(db, self._ledger, ids)
                except ValueError as exc:
                    db.execute('ROLLBACK TO roster')
                    claim_error = exc
                else:
                    db.execute("UPDATE ch13_tracks SET state='CHECKING' WHERE parent=?", (self._pin,))
                    db.execute('UPDATE ch191_clocks SET reason=NULL WHERE parent=?', (self._pin,))
                db.execute('RELEASE roster')
        if claim_error is not None:
            raise claim_error
        if not ready:
            raise PermissionError('Clock behind high water, stale authority or unfinished period')

        dest.mkdir()
        _write(dest/'started.json', dict(lock_id=base['lock']['lock_id'], previous=tr['tip'], period=v))
        obs = original.op.emit(original._read(encoder, c, ids, rows), c, 'test')
        _write(dest/'assessment.json', obs)
        event = original._transition(plan, base, events, obs)
        _write(dest/'event.json', event)
        saved = original._load(self._root)
        _checked(saved, original._trace(plan, base, events+[event]), 'committed event')
        with self._ledger._transaction(write=True) as db:
            snap, now = self._sample(db)
            if snap['tip'] != tr['tip'] or snap['state'] != 'CHECKING':
                raise PermissionError('Lost monitoring authority')
            state, reason = event['state'], snap['expiry_reason']
            if reason and state == 'ACTIVE':
                # Preserve earned evidence but deny live access after a rollback
                # during acquisition, even if the clock has since recovered.
                state = 'EXPIRED'
            db.execute('UPDATE ch13_tracks SET seq=?,tip=?,state=?,issued=?,expires=? WHERE parent=?',
                       (pos+1, event['event_id'], state, now, now+plan['ttl_seconds'], self._pin))
            db.execute('UPDATE ch191_clocks SET tip=? WHERE parent=?',
                       (event['event_id'], self._pin))
        self._cached = original._digest(saved)
        return event
