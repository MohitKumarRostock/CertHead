---
title: Privacy of records, prediction messages and requests to a second source
description: The privacy guarantee depends on the information protected, the observations available to the recipient and the number of disclosures.
---

<a id="privacy-and-transport"></a>

<a id="data-privacy-and-communication"></a>

<a id="what-information-does-certhead-protect"></a>

<a id="privacy-of-records-predictions-and-requests-for-help"></a>

# Privacy of records, prediction messages and requests to a second source

A privacy guarantee specifies **which information is protected** and **what a recipient can observe**. These choices depend on the role of the recipient. A researcher may receive summaries of training records, whereas a reviewer may receive a message about an individual prediction. In a service that consults a second source, the decision to request additional evidence may itself disclose information.

For [scheduled prediction](certificates.md), **differential privacy** limits how much a change in the protected information can affect the probability of any observable event. It applies separately to study summaries and to a message about a new input.

The **privacy budget** ε limits the ratio of probabilities. For every observable event, the probability under either of two permitted inputs is at most exp(ε) times the probability under the other. Smaller budgets impose tighter limits for the same comparison. The mechanisms here have an additive allowance δ of zero. This form of protection is called *pure differential privacy*.

| Privacy mechanism | Permitted change | Privacy bound |
|---|---|---|
| Central differential privacy for summaries of many records | One record at a fixed position is replaced. The sets for screening, training and evaluation are fixed in advance and share no records. | ε ≤ 1, δ = 0 |
| Local differential privacy for a message from one device | One admissible input replaces another. The model stays fixed and sends one authorized randomized message. | ε ≤ 2, δ = 0 |

For one authorized message, exp(2) is approximately 7.39. Suppose that a recipient uses only the message and the fixed model to decide whether to request review. Changing one admissible input cannot make review ten times as likely. This guarantee protects a single input. In a turbine study, for example, protecting one measurement does not establish privacy for the entire measurement history of a turbine.

The statistical guarantee for performance has a different interpretation. With the screening and evaluation sets fixed, the seven performance bounds hold simultaneously with probability at least 96% over the noise added to the summaries. This probability refers to the reliability of the performance bounds. The privacy limits follow from the mechanisms under their stated assumptions.

<a id="privacy-of-a-decision-to-seek-assistance"></a>

<a id="what-can-a-request-for-help-reveal"></a>

<a id="what-a-call-for-help-can-disclose"></a>

## Disclosure when a service consults a second source

When a service lacks a supporting record, it may request a copy from a second source. This action is an example of an **intervention**. An observer who sees the request for a copy may infer that the first source lacks the record. The [joint assessment](joint.md) compares two batches of requests that differ only in the availability of the first source’s answer at one position. It evaluates the probability of each observable event under every pattern of delays allowed by the stated operating conditions.

The service receives five randomized signals about the availability of the answers. It may consult the second source for at most one request. The instruction identifies the selected request or indicates that no call occurs. In both the synthetic example and the language-model illustration, a reply may arrive late on at most 5% of calls overall.

| Information visible to one recipient | Maximum probability ratio | Explanation |
| --- | --- | --- |
| The five signals and the instruction | 4 | A signal reports a missing answer with probability 4/5 when it is missing and 1/5 when it is available. The service generates the instruction from the signals and independent randomness. |
| The instruction alone | 17/8 | The service may select a request under either signal. The [selection rule](joint.md#privacy-of-the-decision-to-contact-a-second-site) makes a call to the affected request at most 2.125 times as likely in either batch as in the other. |
| The instruction and the identity of the site used | No finite bound under the overall delay limit | A switch to the second site requires a timely reply. Delays can prevent every switch in one batch while allowing a switch in the other. |

The last result depends on how the delay limit is specified. In the [synthetic example](joint.md#illustration-with-synthetic-evidence), the probability that all five answers are missing at the first site is (1/8)⁵, or 1 in 32,768 batches. The rule makes a call in about 48% of all batches. Even if every batch with five missing answers prompted a call, those calls would account for less than 0.01% of all calls. The 5% limit therefore permits every call from these batches to arrive late while every other call arrives on time.

Under that pattern, the service never switches sites when all five answers are missing. If the first site has just one of those answers, a switch has positive probability. The observer can distinguish an event with zero probability in one batch and positive probability in the other. No finite factor can satisfy the privacy inequality. A requirement that every call arrive on time would instead give a factor of 4 for this observation, as shown in the [mathematical example](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/solution.md#privacy-of-the-selection-instruction).

The guarantee covers a single decision and the information the observer is assumed to receive. Case and agreement files, prompts, response text, logs, timing information and repeated decisions require separate analyses of disclosure.

<a id="central-records"></a>

<a id="privacy-of-the-training-and-evaluation-data"></a>

<a id="central-differential-privacy-for-screening-training-and-evaluation"></a>

<a id="how-does-the-study-protect-the-records-it-uses"></a>

<a id="protecting-records-during-training-and-evaluation"></a>

## Protection of training and evaluation records

The study fixes its design, public reference data and encoder independently of the protected values. The encoder converts inputs into numerical features. A trusted process reads the original records, computes summaries and adds independent random noise drawn from a Laplace distribution.

The first set of noisy summaries supports *screening*, which determines whether the potential benefit of training justifies access to the training records. Only a positive screening decision permits such access. Training and each scheduled evaluation use separate sets of summaries.

A **release** makes one set of noisy summaries available for analysis. Each protected record contributes to at most one release. The records remain disjoint even when an earlier result determines whether a later release occurs. Replacing one record can therefore directly affect the input to only one release. Under these conditions, the largest budget for an individual release bounds the overall central privacy loss. This principle, called *parallel composition*, gives ε ≤ 1.

Model comparison, selection and verification use only public information and the released summaries. These operations consume no additional privacy budget. Reusing original records, adapting the encoder to protected data or revealing membership based on protected values can invalidate the analysis.

Each record requires a stable, unique identifier assigned independently of its values. Studies that may share records need a common registry of identifiers. The setting `disjoint=True` records the operator’s assertion that the sets share no records. The software can detect reuse of an identifier. It cannot establish that two identifiers refer to distinct specimens.

A checksum is a short value calculated from a file. A recipient who can infer the contents of a record list or source file may use its checksum to confirm membership. The site must therefore restrict access to these checksums.

<a id="one-new-input"></a>

<a id="privacy-of-a-new-input-at-inference"></a>

<a id="privacy-of-an-input-at-inference"></a>

<a id="local-differential-privacy-for-an-input-at-inference"></a>

<a id="how-does-the-device-protect-a-new-input"></a>

<a id="one-randomized-message-for-a-new-input"></a>

## Randomized response for an individual prediction

The trusted device retains the input, the encoder and the features that the encoder computes. The prediction model assigns a number, called an *index*, to the selected feature value. The device then selects that index or an alternative according to specified probabilities. This mechanism is **randomized response**. The transmitted number is called a *symbol*.

Let *k* be the number of possible symbols. The probability of sending the assigned index is 369/(319 + 50*k*). Each alternative has probability 50/(319 + 50*k*). For *k* = 2, the probabilities are 369/419 and 50/419. Both symbols are possible for either input. For any symbol, the ratio of its probabilities under two inputs is at most 369/50. This ratio is below exp(2), which establishes ε ≤ 2 for one authorized message.

The recipient uses a table called a *decoder* to convert the symbol to a score. The score determines whether the case requires review. Reading the same symbol again provides no additional information, whereas generating a second randomized message could increase disclosure. The decoder cannot verify the device’s authorization records. The recipient must associate each message with the correct model and withdraw obsolete decoders.

The trusted application assigns an identifier that conceals the identity of the person or device supplying the input. It must stay the same across retries, devices, model versions and restarts. If clients can choose new identifiers, the software cannot reliably detect repeated requests for the same input. Identifiers, timestamps, operator identities, local errors and true outcomes stay within the trusted environment.

CertHead accounts separately for model development and for predictions on new inputs. If a single record contributes to both, the combined disclosure requires a separate analysis. The wind simulation used distinct records for training, evaluation and prediction.

<a id="provision-and-inspect-the-ledger"></a>

<a id="record-and-check-privacy-expenditure-in-the-ledger"></a>

<a id="privacy-expenditure-and-the-ledger"></a>

<a id="how-much-privacy-budget-remains"></a>

## Privacy budgets and repeated requests

A **privacy ledger** is a persistent database that records the budget available and the amount used by each operation. CertHead reserves the central budget before screening. In the following example, `ledger_path` identifies the database, `cohort_alias` identifies the study and `input_token` identifies one input. The first operation creates the ledger.

```python
from certhead import PrivacyLedger

ledger = PrivacyLedger(ledger_path)
```

Subsequent sessions open the existing ledger with `create=False`. This setting prevents the application from creating an empty ledger when the original file is unavailable. The example retrieves the status and the balances of both accounts.

```python
from certhead import PrivacyLedger

ledger = PrivacyLedger(ledger_path, create=False)
counts = ledger.status()
central = ledger.balance("training", cohort_alias)
local = ledger.balance("query", input_token)
```

All processes in the study must use the same SQLite database. It must be a regular file in protected local storage, outside source control and export directories.

The study identifier, called a *cohort alias* in the API, must be unused when `Task.start` runs. This method creates the training account and reserves the budget. Creating the account in advance would cause the study to appear already registered.

Study identifiers and input tokens are case-sensitive strings of 1 to 256 characters. They permit ASCII letters, digits, underscores, periods, colons and hyphens. The ledger stores pseudonyms together with the key used to derive them. The site must restrict access to the database and backups and store the mapping to original identities separately.

For an unknown account, `balance` returns `None`. Otherwise, `spent`, `limit` and `remaining` are strings representing exact numbers. Training charges are additive, so the remaining allowance is the limit minus the amount used. The input account records likelihood ratios, which multiply. Its remaining allowance is the limit divided by the accumulated ratio.

| After one authorized charge | Spent | Limit | Remaining |
|---|---:|---:|---:|
| Training account, additive ε | 1 | 1 | 0 |
| Input account, multiplicative likelihood ratio | 369/50 | 369/50 | 1 |

A remaining ratio of **1** means that every observable event must have the same probability for all protected inputs. The remaining allowance therefore permits no further informative response. The device reserves the budget before processing the input. An invalid input, expiry of permission during processing or loss of the response can exhaust the budget even when the recipient receives no prediction.

After an error, the ledger and evidence must remain available for [operator review](operations.md). Restoring an outdated database, opening a second account or changing an identifier to retry the same input can invalidate the accounting.

<a id="optional-http-adapter"></a>

<a id="can-two-applications-on-one-computer-exchange-a-prediction"></a>

## Local communication between trusted applications

A trusted application can request a prediction directly through the [Python interface](api.md). Alternatively, two trusted processes on the same computer can communicate over local HTTP. Both processes see the original input. Each server instance is associated with one authorization decision. A new decision requires a separate instance.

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

A request contains exactly two fields. The `subject` field identifies the input. The `input` field contains a nonempty, flat list of finite numbers. The maximum body size is 65,536 bytes. The adapter checks the host, header names, content length and token. The example client supplies the host and content length automatically.

A successful response contains one integer, the randomized symbol. An empty HTTP 403 response withholds the reason for refusal. After a timeout or denial, the application must follow the site’s alternative procedure without an automatic retry.

The local connection must exclude public proxies, external network listeners and request logging. Credentials must stay out of URLs and command lines. The privacy guarantee for the message excludes timing, service availability and failure logs. The site must control access to the computing environment, preserve stable identifiers, maintain a reliable clock and prevent rollback of the ledger.
