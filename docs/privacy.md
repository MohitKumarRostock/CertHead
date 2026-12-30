---
title: Privacy of records, predictions and requests for help
description: How CertHead limits what each recipient can learn, why the observation matters and how the software keeps track of repeated requests.
---

<a id="privacy-and-transport"></a>

<a id="data-privacy-and-communication"></a>

<a id="what-information-does-certhead-protect"></a>

# Privacy of records, predictions and requests for help

A researcher may see a summary of many training records. A reviewer may receive a message about one new case. A second service may see only a request for help. Each recipient can learn something different. A privacy claim therefore needs to specify both **which fact may change** and **what the recipient can observe**.

For [scheduled prediction](certificates.md), **differential privacy** limits how much a change in the protected information can affect the probability of any observable event. It applies separately to study summaries and to a message about a new input.

For example, suppose a recipient sees a request for review. Could changing the input make that request ten times as likely? The **privacy budget** ε limits the factor by which this probability can increase. For any visible event, its probability under either permitted input is at most exp(ε) times its probability under the other. Smaller budgets give tighter limits for the same comparison. Here the additive allowance δ is zero, a condition called *pure* differential privacy.

| Where the protection applies | What changes in the comparison? | Privacy bound |
|---|---|---|
| Central differential privacy for summaries of many records | One record at a fixed position is replaced. The sets for screening, training and evaluation are fixed in advance and share no records. | ε ≤ 1, δ = 0 |
| Local differential privacy for a message from one device | One admissible input replaces another. The model stays fixed and sends one authorized randomized message. | ε ≤ 2, δ = 0 |

For one authorized message, the factor exp(2) is about 7.39. A tenfold increase in the probability of a review request is therefore ruled out if that request depends only on the message and the fixed model. The bound protects one input. In a turbine study, protection for one measurement says nothing by itself about the privacy of the machine’s entire history.

Performance has a separate statistical guarantee. With the screening and evaluation sets held fixed, the seven performance bounds hold together with probability at least 96% over the noise added to the summaries. The 96% figure concerns uncertainty in these bounds. The privacy limits follow from the mechanisms under their stated assumptions.

<a id="privacy-of-a-decision-to-seek-assistance"></a>

<a id="what-can-a-request-for-help-reveal"></a>

## What a call for help can disclose

A call to a second source may suggest that the first source lacks an answer. In the [joint assessment](joint.md), two situations differ only in whether the primary answer is missing at one position. CertHead compares the probabilities of visible events in these two situations for every pattern of delays permitted by the agreement.

In one example, a service can make at most one call for five requests. At most 1/20 of calls may be late in aggregate. If the recipient sees only the instruction, the largest probability ratio is 17/8. A particular instruction can therefore be up to 2.125 times as likely in one situation as in the other.

Suppose the recipient also sees which source supplied the answer. Under an allowed pattern of delays, a switch to the second source can be possible in one situation and impossible in the other. No finite factor can bound a positive probability by a multiple of zero. The same rule that passed the instruction-only check now fails.

The conclusion covers one decision and the observation named in the agreement. A service team needs to identify what a recipient could learn from other channels. The case and agreement files, prompts, response text, logs, timing and repeated decisions all require separate analysis.

<a id="central-records"></a>

<a id="privacy-of-the-training-and-evaluation-data"></a>

<a id="central-differential-privacy-for-screening-training-and-evaluation"></a>

<a id="how-does-the-study-protect-the-records-it-uses"></a>

## Protecting records during training and evaluation

A trusted process reads the original records, computes summaries and adds independent random amounts drawn from a Laplace distribution. The study fixes its design, public reference data and encoder independently of the protected values. The encoder converts each input into numerical features.

The first set of noisy summaries supports *screening*, the decision about whether training is justified. Only a positive result permits access to training records. Training and each scheduled evaluation then use their own sets of summaries.

A **release** makes one set of noisy summaries available for further calculation. Each protected record contributes to at most one release. Even when the next step depends on an earlier result, the next release uses a disjoint set of records. As a result, the largest budget for any one release bounds the total central privacy loss. This rule, called *parallel composition*, gives ε ≤ 1.

CertHead compares candidates, selects a model and verifies results using only public information and released summaries. These steps spend no further privacy budget. Reusing records, adjusting the encoder on protected data or revealing membership based on protected values can invalidate the analysis.

Each record needs a stable, unique identifier assigned independently of its values. Studies that may share records need a common registry of identifiers. The setting `disjoint=True` records the operator’s assertion that the sets share no records. The software can detect a repeated identifier. It cannot tell that two different identifiers refer to the same specimen.

A checksum is a short value calculated from a file. Someone who can guess the contents of a record list or source file may use its checksum to confirm membership. The site must restrict access to these checksums.

<a id="one-new-input"></a>

<a id="privacy-of-a-new-input-at-inference"></a>

<a id="privacy-of-an-input-at-inference"></a>

<a id="local-differential-privacy-for-an-input-at-inference"></a>

<a id="how-does-the-device-protect-a-new-input"></a>

## One randomized message for a new input

The model assigns a number, called an *index*, to the selected feature value. The input, encoder and features stay on the trusted device. The device sends the assigned index with a specified probability and sometimes substitutes another number. This is **randomized response**. The transmitted number is called a *symbol*.

With *k* possible symbols, the probability of sending the assigned index is 369/(319 + 50*k*). Each alternative has probability 50/(319 + 50*k*). For example, when *k* = 2, the probabilities are 369/419 and 50/419. Either input can produce either symbol. For any symbol the ratio of its probabilities under two inputs is at most 369/50. This is below exp(2), giving ε ≤ 2 for one authorized message.

The recipient uses a table called a *decoder* to turn the symbol into a score and a review decision. Reading that same message again reveals nothing beyond the symbol already received. Asking the device for a fresh randomized message could disclose more. The decoder cannot check the device’s record of permissions. The recipient must pair each message with the correct model and withdraw obsolete decoders.

The trusted application assigns an identifier that conceals the identity of the person or device supplying the input. It must stay the same across retries, devices, model versions and restarts. If clients can choose new identifiers, the software cannot reliably detect repeated requests for the same input. Identifiers, timestamps, operator identities, local errors and true outcomes stay within the trusted environment.

CertHead accounts separately for model development and prediction on new inputs. If a record contributes to both, these accounts alone cannot establish a combined guarantee. The wind simulation used different records for prediction, training and evaluation.

<a id="provision-and-inspect-the-ledger"></a>

<a id="record-and-check-privacy-expenditure-in-the-ledger"></a>

<a id="privacy-expenditure-and-the-ledger"></a>

<a id="how-much-privacy-budget-remains"></a>

## Privacy budgets and repeated requests

A **privacy ledger** records the available budget and each charge in a persistent database. CertHead reserves the central budget before screening. The examples use `ledger_path` to identify the database, `cohort_alias` to identify the study and `input_token` to identify one input. The first call creates the ledger.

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

A remaining ratio of **1** means that the probabilities of all observable events must stay the same across protected inputs. No further informative response is possible under that allowance. The device reserves the budget before processing the input. Even an invalid input, permission expiring mid-request or a lost response can leave the budget exhausted.

After an error, the ledger and evidence must remain available for [operator review](operations.md). Restoring an outdated database, opening a second account or changing an identifier to retry the same input can invalidate the accounting.

<a id="optional-http-adapter"></a>

<a id="can-two-applications-on-one-computer-exchange-a-prediction"></a>

## Local communication between trusted applications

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
