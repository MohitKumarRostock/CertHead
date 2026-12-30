<a id="privacy-and-transport"></a>

<a id="data-privacy-and-communication"></a>

# What information does CertHead protect?

The same sensitive fact can appear in a training record and in a new request. Different recipients can learn about it in different ways. A researcher may see a summary of many records. A recipient may see one message about a new input. CertHead analyzes these disclosures separately.

For [scheduled prediction](certificates.md), both routes use **differential privacy**. This guarantee limits how much a change in the protected information can affect the probability of anything the observer can see. It allows some information to pass through.

Let ε denote the **privacy budget**. For any observable event, its probability under either of two permitted inputs is at most exp(ε) times its probability under the other. Smaller budgets give tighter limits for the same comparison. Here the additive allowance δ is zero, a condition called *pure* differential privacy.

| Where the protection applies | What changes in the comparison? | Privacy bound |
|---|---|---|
| Central differential privacy for summaries of many records | One record at a fixed position is replaced. The sets for screening, training and evaluation are fixed in advance and share no records. | ε ≤ 1, δ = 0 |
| Local differential privacy for a message from one device | One admissible input replaces another. The model stays fixed and sends one authorized randomized message. | ε ≤ 2, δ = 0 |

Protecting one turbine measurement covers that reading alone. Protecting every reading from a machine or every record of a person requires separate accounting.

A different guarantee concerns the accuracy of the published performance bounds. With the screening and evaluation sets held fixed, the seven performance bounds hold together with probability at least 96% over the random noise in the summaries. The privacy limits above follow from the mechanisms under their assumptions. The 96% figure measures neither the chance of privacy nor the accuracy of a particular prediction.

<a id="privacy-of-a-decision-to-seek-assistance"></a>

## What can a request for help reveal?

A call to a second source may suggest that the first source lacks an answer. In the [joint assessment](joint.md), two situations differ only in whether the primary answer is missing at one position. CertHead compares the probabilities of visible events in these two situations for every pattern of delays permitted by the agreement.

In one example, a service can make at most one call for five requests. Across calls, at most 1/20 may be late. If the recipient sees only the instruction, the largest probability ratio is 17/8. If the recipient also sees which source supplied the answer, an event can be possible in one situation and impossible in the other. No finite ratio then suffices.

The comparison covers one decision and the observation named in the agreement. The case and agreement files, prompts, response text, logs, timing and repeated decisions require separate analysis.

<a id="central-records"></a>

<a id="privacy-of-the-training-and-evaluation-data"></a>

<a id="central-differential-privacy-for-screening-training-and-evaluation"></a>

## How does the study protect the records it uses?

The study fixes its design, public reference data and encoder independently of the protected values. The encoder converts each input into numerical features. A trusted process computes summaries and adds independent random amounts drawn from a Laplace distribution. It does so for the initial decision to train, called *screening*, for training itself and for each scheduled evaluation. Only a positive screening result permits access to training records.

A **release** makes one set of noisy summaries available for further calculation. Each protected record contributes to at most one release. Even when the next step depends on an earlier result, the next release uses a disjoint set of records. As a result, the largest budget for any one release bounds the total central privacy loss. This rule, called *parallel composition*, gives ε ≤ 1.

CertHead compares candidates, selects a model and verifies results using only public information and released summaries. These steps spend no further privacy budget. Reusing records, adjusting the encoder on protected data or revealing membership based on protected values can invalidate the analysis.

Each record needs a stable, unique identifier assigned independently of its values. Studies that may share records need a common registry of identifiers. The setting `disjoint=True` records the operator’s assertion that the sets share no records. The software can detect a repeated identifier. It cannot tell that two different identifiers refer to the same specimen.

A checksum is a short value calculated from a file. Someone who can guess the contents of a record list or source file may use its checksum to confirm membership. The site must restrict access to these checksums.

<a id="one-new-input"></a>

<a id="privacy-of-a-new-input-at-inference"></a>

<a id="privacy-of-an-input-at-inference"></a>

<a id="local-differential-privacy-for-an-input-at-inference"></a>

## How does the device protect a new input?

The model assigns a number, called an *index*, to the selected feature value. The device keeps the input, encoder, features and assigned index local. It sometimes substitutes a different number before sending its message. This is **randomized response**. The transmitted number is called a *symbol*.

With *k* possible symbols, the probability of sending the assigned index is 369/(319 + 50*k*). Each alternative has probability 50/(319 + 50*k*). For example, when *k* = 2, the probabilities are 369/419 and 50/419. Either input can produce either symbol. For any symbol the ratio of its probabilities under two inputs is at most 369/50. This is below exp(2), giving ε ≤ 2 for one authorized message.

The receiver uses a table called a *decoder* to derive the score and review decision from the symbol. Reading the same symbol again spends no further budget. A separate decoder cannot check the device’s record of permissions. The receiver must pair each message with the correct model and withdraw obsolete decoders.

The trusted application assigns an identifier that conceals the identity of the person or device supplying the input. It must stay the same across retries, devices, model versions and restarts. If clients can choose new identifiers, the software cannot reliably detect repeated requests for the same input. Identifiers, timestamps, operator identities, local errors and true outcomes stay within the trusted environment.

CertHead accounts separately for model development and prediction on new inputs. If a record contributes to both, these accounts alone cannot establish a combined guarantee. The wind simulation used different records for prediction, training and evaluation.

<a id="provision-and-inspect-the-ledger"></a>

<a id="record-and-check-privacy-expenditure-in-the-ledger"></a>

<a id="privacy-expenditure-and-the-ledger"></a>

## How much privacy budget remains?

The **privacy ledger** is a database that retains budgets and records how much each account has used. CertHead reserves the central budget before screening. In these examples, `ledger_path` identifies the database, `cohort_alias` the study and `input_token` one input. The first call creates the ledger.

```python
from certhead import PrivacyLedger

ledger = PrivacyLedger(ledger_path)
```

Subsequent sessions open the existing ledger with `create=False`. This prevents the application from silently creating an empty ledger if the file goes missing. The example retrieves the status and both account balances.

```python
from certhead import PrivacyLedger

ledger = PrivacyLedger(ledger_path, create=False)
counts = ledger.status()
central = ledger.balance("training", cohort_alias)
local = ledger.balance("query", input_token)
```

All processes in the study must use the same SQLite database. It must be a regular file in protected local storage, outside source control and export directories.

The study identifier, called a *cohort alias* in the API, must be unused when `Task.start` runs. This call creates the training account and reserves its budget. Creating the account in advance would make the study appear to be registered already.

Study identifiers and input tokens are case-sensitive strings of 1 to 256 characters. They permit ASCII letters, digits, underscores, periods, colons and hyphens. The ledger stores pseudonyms together with the key used to derive them. The site must restrict access to the database and backups and store the mapping to original identities separately.

For an unknown account, `balance` returns `None`. Otherwise, `spent`, `limit` and `remaining` are strings representing exact numbers. The training budget uses addition, so the remaining allowance is the limit minus expenditure. The input budget uses probability ratios, which multiply. Its remaining allowance is the limit divided by the ratio already spent.

| After one authorized charge | Spent | Limit | Remaining |
|---|---:|---:|---:|
| Training account, additive ε | 1 | 1 | 0 |
| Input account, multiplicative likelihood ratio | 369/50 | 369/50 | 1 |

A remaining ratio of **1** allows no further informative response. The device reserves the budget before it processes the input. An invalid input, an expired permission during processing or a lost response can therefore leave the budget exhausted.

After an error, the ledger and evidence must remain available for [operator review](operations.md). Restoring an outdated database, opening a second account or changing an identifier to retry the same input can invalidate the accounting.

<a id="optional-http-adapter"></a>

## Can two applications on one computer exchange a prediction?

A trusted application can request a prediction directly through the [Python interface](api.md). Two trusted processes on the same device can instead communicate over local HTTP. Both see the raw input. A server instance serves one authorization decision. A new decision requires a separate instance.

The example uses a configured task (`task`), its evaluation history (`track`) and the independently stored identifier of the current decision (`trusted_tip`). The server chooses an available port. A random token authenticates the local client.

```python
from secrets import token_hex
from certhead import loopback

api = task.inference(track, expected_id=trusted_tip)
token = token_hex(32)
with loopback(api, token=token, port=0) as server:
    server.serve_forever()
```

The server accepts HTTP/1.1 `POST /message` requests only on `127.0.0.1`. The separate local client receives `server.server_port` as `port` and the secret `token` through a private channel. The variable `feature_list` holds the raw numeric input in the order expected by the encoder.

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

The request contains exactly two fields. The `subject` field holds the input identifier. The `input` field holds a nonempty, flat list of finite numbers. The maximum body size is 65,536 bytes. The adapter checks the host, header names, content length and token. The example client supplies the host and content length automatically.

A successful response contains one integer, the randomized symbol. An empty HTTP 403 response withholds the reason for refusal. After a timeout or denial, the application must follow the site’s alternative procedure without an automatic retry.

The local connection must exclude public proxies, external network listeners and request logging. Credentials must stay out of URLs and command lines. The privacy guarantee for the message excludes timing, service availability and failure logs. The site must control access to the computing environment, preserve stable identifiers, maintain a reliable clock and prevent rollback of the ledger.
