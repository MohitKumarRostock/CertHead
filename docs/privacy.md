# Privacy and transport

CertHead uses two mechanisms with different protected units. Define those units before designing the experiment. The profile below applies to the [nine-certificate workflow](certificates.md).

| Scope | Protected unit | Bound |
|---|---|---|
| Central | Replacement of one record at a fixed position in a predeclared, disjoint protected roster | ε ≤ 1, δ = 0 |
| Local | One authorized randomized message about a new input, comparing any two admissible inputs under the same head | ε ≤ 2, δ = 0 |

The 96% statistical coverage concerns performance bounds over release noise. Privacy follows separately from the mechanisms. A claim about a single turbine reading cannot be extended to a turbine's entire history without further accounting.

## Central records

The encoder, public reference and design are fixed independently of protected values. A trusted local process reads the protected records. It releases noisy summaries for screening, conditional training and each disjoint assessment cohort. The ledger reserves the central allowance before the screen opens.

The bound of 1 relies on each protected unit entering only one of those releases. Under that assumption the maximum role budget applies. Comparing locked candidates, selecting a head and replaying released evidence all use the same summaries. Reusing a record in two batches, adapting the public encoder on private rows or revealing a data-dependent roster can invalidate this argument.

Assign stable, unique record keys independently of measurement values. Configure the same identity registry across all studies with potentially shared records. `disjoint=True` records an operator assertion. The ledger can catch repeated keys, but cannot infer that two names refer to the same specimen. Protect roster commitments and source file checksums. A digest can reveal membership if an observer can guess the inputs.

## One new input

The trusted device owns the input, encoder, private routing decision and ledger. It sends only the randomized index to the receiver. For a head with `k` output symbols, the assigned index has probability `369 / (319 + 50k)`. Each other index has probability `50 / (319 + 50k)`. The largest likelihood ratio is `369/50`, below `exp(2)`.

The receiver decodes a score and a review flag from the same symbol. Decoding an existing symbol again costs no additional draw. A detached decoder cannot consult the ledger. The receiver needs an independently trusted mapping to the current model and a way to retire stale mappings.

Use an opaque input token allocated by the trusted application. Reuse the binding across retries, devices, model versions and restarts. Keep the token, timestamps, operator identity, local exceptions and labels inside the trusted environment. A client that can invent its own subject tokens can defeat repeat-use controls.

The query account and central record registry are separate. If the same underlying unit is used for both, neither account establishes a combined bound. The industrial simulation separated inference records from fitting and assessment for this reason.

## Provision and inspect the ledger

```python
from certhead import PrivacyLedger

# One-time provisioning in a new trusted environment
ledger = PrivacyLedger(ledger_path)

# Normal operation after provisioning
ledger = PrivacyLedger(ledger_path, create=False)
counts = ledger.status()
central = ledger.balance("training", cohort_alias)
local = ledger.balance("query", input_token)
```

Use a persistent regular SQLite file in protected local storage, outside source control and outside any export directory. All workers must share the same authority. After provisioning, `create=False` prevents accidental replacement of a missing database. `Task.start` needs a fresh cohort alias. Let it create and reserve the account. Predeclaring that training account would make the cohort appear already registered.

Cohort aliases and input tokens accept 1–256 ASCII letters, digits and the characters `_ . : -`. Accounts are case-sensitive. Keep raw identity mappings separate. The ledger stores pseudonyms and the key used to derive them together, so restrict access to both files and backups.

`balance` returns `None` for an unseen account. Otherwise `spent`, `limit` and `remaining` are exact numeric strings.

| After one authorized charge | Spent | Limit | Remaining |
|---|---:|---:|---:|
| Training account, additive epsilon | 1 | 1 | 0 |
| Input account, multiplicative ratio | 369/50 | 369/50 | 1 |

A remaining ratio of **1** permits no further informative draw. The sender reserves before encoding. A malformed input, expiry during a message, network failure or lost response can leave the charge spent. Never restore stale database snapshots, create a new account for the same input or retry by changing identifiers. After an error, preserve the evidence and ledger for [operator review](operations.md).

## Optional HTTP adapter

Prefer the [in-process API](api.md) for a single trusted application. When two trusted processes on one device need HTTP, use a fresh local server per active tip.

```python
from secrets import token_hex
from certhead import loopback

api = task.inference(track, expected_id=trusted_tip)
token = token_hex(32)
with loopback(api, token=token, port=0) as server:
    # Supply server.server_port and token to a trusted local client privately.
    server.serve_forever()
```

The server accepts HTTP/1.1 `POST /message` on `127.0.0.1` only. A client can issue a single request as follows. Run this in the separate trusted client process with its configured port and token.

```python
from http.client import HTTPConnection
from json import dumps

body = dumps({"subject": input_token, "input": feature_list}, allow_nan=False)
conn = HTTPConnection("127.0.0.1", port, timeout=10)
try:
    conn.request("POST", "/message", body, {
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json",
    })
    response = conn.getresponse()
    payload = response.read()
    if response.status != 200 or payload not in (b"0", b"1", b"2"):
        raise PermissionError("Withhold output and inspect the local authority")
    symbol = int(payload)
finally:
    conn.close()
```

Send exactly two fields. The input is a nonempty, flat list of finite numbers in the encoder's input order. The request body is limited to 65,536 bytes. The adapter checks the host, header names, content length and token. The example client supplies the host and length automatically. A successful body is a single integer. An empty 403 response conceals the rejection reason. A timeout or denial must trigger fallback without an automatic retry.

Both HTTP processes see raw input. Use no public proxy, external network listener or request logging. Keep credentials out of URLs and command lines. The output privacy claims exclude side channels such as execution timing, service availability and failure logs. The operator is responsible for trusted execution, stable identity, reliable time, access controls and protection against ledger rollback.
