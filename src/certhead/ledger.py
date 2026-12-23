"""Local pre-spend accounting for pure central and local differential privacy.

Reserve before the protected operation. A failed or lost operation does not
undo a committed charge. Keep the database and all receipts private. See
LEDGER.md for identity, trust, composition and storage assumptions.
"""
from contextlib import closing, contextmanager
from decimal import Decimal
from fractions import Fraction as F
import hmac
import os
from pathlib import Path
import re
import secrets
import sqlite3
import tempfile


class BudgetExceeded(ValueError):
    """The requested charge would exceed the declared cap."""


class LimitMismatch(ValueError):
    """The supplied cap differs from the one already pinned for this key."""


class LedgerError(RuntimeError):
    """Accounting could not be verified. Do not proceed with the operation."""


_SCHEMA = """
CREATE TABLE metadata (
    version INTEGER PRIMARY KEY CHECK (version = 1),
    namespace BLOB NOT NULL CHECK (length(namespace) = 32)
);
CREATE TABLE accounts (
    token BLOB PRIMARY KEY NOT NULL CHECK (length(token) = 32),
    kind TEXT NOT NULL CHECK (kind IN ('training','query')),
    cap TEXT NOT NULL
);
CREATE TABLE reservations (
    id INTEGER PRIMARY KEY,
    token BLOB NOT NULL REFERENCES accounts(token),
    charge TEXT NOT NULL,
    spent TEXT NOT NULL
);
CREATE INDEX by_account ON reservations(token, id);
"""


def _amount(value, minimum=0):
    """Never silently approximate a configuration value or an accumulated charge."""
    if type(value) is str:
        if len(value) > 2048 or not re.fullmatch(
                r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+|[0-9]+/[0-9]+)", value):
            raise ValueError("Expected an exact decimal or fraction")
    elif type(value) is Decimal:
        if (not value.is_finite() or len(value.as_tuple().digits) > 2048
                or abs(value.as_tuple().exponent) > 2048):
            raise ValueError("Invalid decimal value")
    elif type(value) not in (int, F):
        raise ValueError("Use an integer, Fraction, Decimal or exact numeric string")
    try:
        number = F(value)
    except (ValueError, ZeroDivisionError, OverflowError):
        raise ValueError("Invalid accounting value") from None
    if number < minimum:
        raise ValueError(f"Value must be at least {minimum}")
    _encoded(number)
    return number


def _encoded(number):
    try:
        result = str(number)
    except ValueError:
        raise LedgerError("Accounting precision limit reached") from None
    if len(result) > 2048:
        raise LedgerError("Accounting precision limit reached")
    return result


def _stored(text, minimum):
    try:
        number = _amount(text, minimum)
    except ValueError:
        raise LedgerError("Invalid accounting state") from None
    if str(number) != text:
        raise LedgerError("Invalid accounting state")
    return number


def _latest(db, token, kind, cap):
    initial = 0 if kind == "training" else 1
    last = db.execute(
        "SELECT spent FROM reservations WHERE token=? ORDER BY id DESC LIMIT 1",
        (token,)).fetchone()
    spent = F(initial) if last is None else _stored(last[0], initial)
    if spent > cap:
        raise LedgerError("Recorded spend exceeds the declared limit")
    return spent


def _balance(kind, cap, spent):
    remaining = cap - spent if kind == "training" else cap / spent
    return dict(spent=_encoded(spent), limit=str(cap), remaining=_encoded(remaining))


def _connect(path):
    # mode=rw prevents an ordinary reservation from creating an empty database
    # after the configured file disappears. Each operation owns its connection.
    return sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=5,
                           isolation_level=None)


def _initialize(path):
    # Publish a fully initialized database without replacing an existing one.
    # Concurrent first users may prepare separate files. Only one link wins.
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, filename = tempfile.mkstemp(dir=path.parent, prefix=".ledger-")
    os.close(fd)
    scratch = Path(filename)
    try:
        with closing(_connect(scratch)) as db:
            db.execute("PRAGMA synchronous=EXTRA")
            db.executescript("BEGIN IMMEDIATE;\n" + _SCHEMA)
            db.execute("INSERT INTO metadata VALUES (1, ?)", (secrets.token_bytes(32),))
            db.execute("COMMIT")
        try:
            os.link(scratch, path)
        except FileExistsError:
            pass
    finally:
        scratch.unlink(missing_ok=True)


class PrivacyLedger:
    """File-backed SQLite ledger. Use one stable path across runs and workers.

    The default creates a new file when absent. After provisioning, pass
    create=False so a missing database blocks startup. Existing empty,
    incompatible and invalid databases are never reinitialized.
    """

    def __init__(self, path, *, create=True):
        raw = os.fspath(path)
        if (not isinstance(raw, str) or not raw.strip() or raw == ":memory:"
                or raw.startswith("file:") or "\x00" in raw or type(create) is not bool):
            raise ValueError("Provide a persistent local database path")
        try:
            self._path = Path(raw).expanduser().absolute()
            if create and not self._path.exists():
                _initialize(self._path)
        except (OSError, sqlite3.Error):
            raise LedgerError("Cannot initialize the privacy ledger") from None
        self._namespace = None
        with self._transaction(write=False) as db:
            if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                raise LedgerError("Ledger integrity check failed")
            if db.execute("PRAGMA foreign_key_check").fetchone() is not None:
                raise LedgerError("Ledger reference check failed")
            db.execute("SELECT token, kind, cap FROM accounts LIMIT 0")
            db.execute("SELECT id, token, charge, spent FROM reservations LIMIT 0")

    @contextmanager
    def _transaction(self, *, write):
        try:
            if self._path.is_symlink() or not self._path.is_file():
                raise LedgerError("Expected a regular privacy ledger file")
            with closing(_connect(self._path)) as db:
                db.execute("PRAGMA foreign_keys=ON")
                db.execute("PRAGMA synchronous=EXTRA")
                db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                meta = db.execute("SELECT namespace FROM metadata WHERE version=1").fetchone()
                if meta is None or type(meta[0]) is not bytes or len(meta[0]) != 32:
                    raise LedgerError("Invalid privacy ledger")
                if self._namespace is None:
                    self._namespace = meta[0]
                elif self._namespace != meta[0]:
                    raise LedgerError("The configured ledger was replaced")
                yield db
                db.execute("COMMIT")
                # On any exception, closing an uncommitted connection rolls back.
        except (sqlite3.Error, OSError):
            raise LedgerError("Privacy ledger unavailable. Do not release anything.") from None

    def declare_training(self, cohort, *, limit):
        """Pin the additive central epsilon cap without making a reservation."""
        self._update("training", cohort, limit, None)

    def declare_query(self, subject, *, limit):
        """Pin the multiplicative likelihood-ratio cap without spending it."""
        self._update("query", subject, limit, None)

    def reserve_training(self, cohort, *, train_epsilon, assessment_epsilon, limit):
        """Charge max(train_epsilon, assessment_epsilon) for disjoint roles.

        The two inputs must bound all releases in each role. Use zero only
        for a role with no privacy cost. Across calls the charges add.
        """
        cost = max(_amount(train_epsilon), _amount(assessment_epsilon))
        if cost == 0:
            raise ValueError("At least one role must have a positive charge")
        return self._update("training", cohort, limit, cost)

    def reserve_query(self, subject, *, ratio, limit):
        """Charge one likelihood ratio for a fresh randomized message.

        Both arguments are ratios, not log values. Repeated releases for
        the same opaque key multiply the cumulative likelihood ratio.
        """
        return self._update("query", subject, limit, _amount(ratio, 1))

    def _token(self, kind, alias):
        if kind not in ("training", "query"):
            raise ValueError("Expected training or query")
        if type(alias) is not str or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,256}", alias):
            raise ValueError("Use a stable opaque token of 1 to 256 ASCII letters, digits or _ . : -")
        # This is a per-ledger pseudonym, not encryption. Never accept a raw
        # identifier or a value derived from the input as the alias.
        return hmac.digest(self._namespace, (kind + "\0" + alias).encode("ascii"), "sha256")

    def balance(self, kind, alias):
        """Read an existing account or return None. This never reserves a charge."""
        token = self._token(kind, alias)
        with self._transaction(write=False) as db:
            row = db.execute("SELECT kind, cap FROM accounts WHERE token=?", (token,)).fetchone()
            if row is None:
                return None
            if row[0] != kind:
                raise LedgerError("Invalid account type")
            cap = _stored(row[1], 0 if kind == "training" else 1)
            return _balance(kind, cap, _latest(db, token, kind, cap))

    def _update(self, kind, alias, limit, charge):
        token = self._token(kind, alias)
        additive = kind == "training"
        initial = 0 if additive else 1
        cap = _amount(limit, initial)
        with self._transaction(write=True) as db:
            row = db.execute("SELECT kind, cap FROM accounts WHERE token=?", (token,)).fetchone()
            if row is None:
                created = db.execute("INSERT INTO accounts VALUES (?, ?, ?)", (token, kind, str(cap)))
                if created.rowcount != 1:
                    raise LedgerError("Could not register the declared limit")
            elif row[0] != kind:
                raise LedgerError("Invalid account type")
            elif _stored(row[1], initial) != cap:
                raise LimitMismatch("The limit differs from the declared cap")
            if charge is None:
                return None
            previous = _latest(db, token, kind, cap)
            spent = previous + charge if additive else previous * charge
            if spent > cap:
                raise BudgetExceeded("The requested release would exceed the privacy budget")
            balance = _balance(kind, cap, spent)
            cursor = db.execute(
                "INSERT INTO reservations (token, charge, spent) VALUES (?, ?, ?)",
                (token, str(charge), balance["spent"]))
            if cursor.rowcount != 1:
                raise LedgerError("No reservation was recorded")
            receipt = dict(id=cursor.lastrowid, kind=kind, charge=str(charge), **balance)
        return receipt

    def status(self):
        """Aggregate counts for the trusted operator. No aliases or account tokens."""
        with self._transaction(write=False) as db:
            accounts = dict(db.execute("SELECT kind, COUNT(*) FROM accounts GROUP BY kind"))
            events = dict(db.execute(
                "SELECT kind, COUNT(*) FROM reservations JOIN accounts USING(token) GROUP BY kind"))
        return {
            "training": {"cohorts": accounts.get("training", 0),
                         "reservations": events.get("training", 0)},
            "queries": {"subjects": accounts.get("query", 0),
                        "reservations": events.get("query", 0)},
        }
