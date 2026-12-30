<a id="privacy-and-transport"></a>

# Data privacy and communication

A privacy claim identifies the unit that may change and the information an observer can see. For [scheduled prediction](certificates.md), **central differential privacy** protects individual records used in model development and evaluation. **Local differential privacy** protects one input when a device sends one authorized randomized message.

Both mechanisms provide pure differential privacy (δ = 0). For every observable event, its probability under either choice of the protected data is at most exp(ε) times its probability under the other choice. The privacy budget ε controls this factor. A smaller ε imposes a tighter limit on the same comparison.

| Mechanism | What changes in the comparison? | Privacy bound |
|---|---|---|
| Central differential privacy | One record is replaced at a fixed position in a prespecified screening, training or evaluation set. The sets are disjoint. | ε ≤ 1, δ = 0 |
| Local differential privacy | One admissible input is replaced by another under the same prediction head. The device sends one authorized randomized message. | ε ≤ 2, δ = 0 |

For fixed screening and evaluation records, the seven performance bounds hold simultaneously with probability at least 96% over the noise added to the summary statistics. The privacy guarantees follow directly from the mechanisms and their assumptions. A record-level guarantee for one turbine reading covers that reading alone. Protecting the entire history of a machine or person requires separate accounting.

## Privacy of a decision to seek assistance

In the [joint assessment](joint.md), the protected change concerns one primary absence indicator in one decision. The recipient may see only an instruction, or may also learn which procedure supplied the answer. The likelihood ratio bound must hold for every permitted delay mechanism. In the five-position example, at most one call is made and at most 1/20 of calls may be late in aggregate. For the instruction alone, the largest probability ratio is 17/8. Revealing the supplier can violate every finite bound.

The claim applies only to the observation in the agreement. The case and agreement files, prompt text, response text, logs, timing and repeated decisions all require separate analysis.

<a id="central-records"></a>

<a id="privacy-of-the-training-and-evaluation-data"></a>

## Central differential privacy for screening, training and evaluation

The encoder, public reference data and study design must be fixed independently of the protected values. A trusted process computes summary statistics and adds independent Laplace noise for screening, training and each scheduled evaluation. Only a positive screening decision permits the process to read training records.

Each protected record contributes to at most one release. Conditional on the earlier releases, each new mechanism reads a disjoint set of records. By parallel composition, the largest budget for a single release bounds the overall central privacy loss, giving ε ≤ 1.

Comparing candidates, selecting a prediction head and verifying results use only released statistics and public information. These calculations incur no further privacy loss. Reusing records, tuning the encoder on protected data or disclosing membership based on protected values can invalidate the analysis.

Each record needs a stable, unique identifier assigned independently of its values. Studies that may share records need a common registry of identifiers. The option `disjoint=True` records the operator’s assertion that the sets are disjoint. The privacy ledger can detect repeated identifiers, but it cannot infer that two different identifiers refer to the same specimen.

Even a checksum of a record list or source file may reveal membership if an observer can guess the file’s contents. The site must restrict access to those checksums.

<a id="one-new-input"></a>

<a id="privacy-of-a-new-input-at-inference"></a>

<a id="privacy-of-an-input-at-inference"></a>

## Local differential privacy for an input at inference

The input, encoder, feature values and assigned index remain on the trusted device. The prediction head maps the selected feature value to an index. The device applies **randomized response** and sends only the resulting output index, called a *symbol*.

With *k* possible symbols, the device sends the assigned index with probability 369/(319 + 50*k*) and each alternative with probability 50/(319 + 50*k*). For example, when *k* = 2, these probabilities are 369/419 and 50/419. For any given symbol, the ratio of its probabilities under two inputs is at most 369/50. This ratio is below exp(2), giving ε ≤ 2 for one authorized message.

The receiver derives the prediction score and the review decision from that message. Decoding the same symbol again incurs no additional privacy expenditure. A separate decoder has no access to the ledger. The receiver must therefore associate each message with the correct model and withdraw obsolete decoders.

The trusted application assigns each input an identifier that does not disclose the identity of the person or device supplying the input. That identifier must remain the same across retries, devices, model versions and restarts. If a client can choose arbitrary identifiers, the ledger cannot reliably detect repeated requests for the same input. The identifier, timestamps, operator identity, local errors and labels stay within the trusted environment.

CertHead accounts for inference and model development separately. If the same record contributes to both, the two accounts alone cannot establish a combined privacy guarantee. The wind simulation used separate records for inference, training and evaluation.

<a id="provision-and-inspect-the-ledger"></a>

<a id="record-and-check-privacy-expenditure-in-the-ledger"></a>

## Privacy expenditure and the ledger

The **privacy ledger** is a persistent database of privacy budgets and their use. CertHead reserves the central budget before screening. In the example, `ledger_path` identifies the database, `cohort_alias` the study and `input_token` one input at inference. The first call creates the ledger. Subsequent sessions open the existing file with `create=False`.

```python
from certhead import PrivacyLedger

ledger = PrivacyLedger(ledger_path)
```

The following example checks a previously created ledger.

```python
from certhead import PrivacyLedger

ledger = PrivacyLedger(ledger_path, create=False)
counts = ledger.status()
central = ledger.balance("training", cohort_alias)
local = ledger.balance("query", input_token)
```

All processes involved in the study must use the same SQLite database. The database must be a regular file in protected local storage, outside source control and export directories. After initial setup, `create=False` prevents the application from silently creating an empty database if the original file is missing.

The study identifier, called a *cohort alias* in the API, must be unused when `Task.start` runs. This call creates the training account and reserves the budget. Creating the account in advance would make the study appear to be registered already.

Study identifiers and input tokens are case-sensitive strings of 1 to 256 characters. The permitted characters are ASCII letters, digits, underscores, periods, colons and hyphens. The site must store the mapping to original identities separately. The ledger stores pseudonyms together with the key used to derive them. Access to the database and its backups must be restricted.

For an unknown account, `balance` returns `None`. Otherwise, `spent`, `limit` and `remaining` are strings representing exact numbers. The training account records an additive privacy budget. The input account records a likelihood ratio, so the remaining allowance is the limit divided by the ratio already spent.

| After one authorized charge | Spent | Limit | Remaining |
|---|---:|---:|---:|
| Training account, additive ε | 1 | 1 | 0 |
| Input account, multiplicative likelihood ratio | 369/50 | 369/50 | 1 |

A remaining ratio of **1** permits no additional informative response. The device reserves the budget before encoding the input. If the input is invalid, authorization expires during processing or the response is lost, the reservation may already have consumed the budget.

After an error, the ledger and evidence must remain available for [operator review](operations.md). Restoring an outdated database, creating a second account or changing the identifier to retry the same input can invalidate the privacy accounting.

## Optional HTTP adapter

The [Python interface](api.md) allows a single trusted application to request a prediction directly. Two trusted processes on the same device can communicate over local HTTP. A server instance is tied to one authorization decision. A new decision requires a separate server instance.

The example uses a configured task (`task`), its evaluation history (`track`) and the independently stored identifier of the current decision (`trusted_tip`). The server chooses an available port and uses a randomly generated token to authenticate the local client.

```python
from secrets import token_hex
from certhead import loopback

api = task.inference(track, expected_id=trusted_tip)
token = token_hex(32)
with loopback(api, token=token, port=0) as server:
    server.serve_forever()
```

The server accepts HTTP/1.1 `POST /message` requests only on `127.0.0.1`. A separate trusted local client receives `server.server_port` as `port` and the secret `token` through a private channel. In the example, `feature_list` contains the raw numeric input in the order expected by the encoder.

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
        raise PermissionError("No valid response. Check the local authorization record.")
    symbol = int(payload)
finally:
    conn.close()
```

The request body contains exactly two fields. The `subject` field holds the input identifier. The `input` field holds a nonempty, flat list of finite numbers. The maximum body size is 65,536 bytes. The adapter checks the host, header names, content length and token. The example client supplies the host and content length automatically.

A successful response contains one integer representing the randomized symbol. An empty HTTP 403 response withholds the reason for rejection. After a timeout or denial, the application must follow the site’s alternative procedure without automatically retrying the request.

Both local processes see the raw input. The adapter requires a local connection with no public proxy, external network listener or request logging. Credentials must remain outside URLs and command lines. The message guarantee excludes timing, service availability and failure logs. The site must control access to the execution environment, preserve stable identifiers, maintain a reliable clock and prevent rollback of the ledger.
