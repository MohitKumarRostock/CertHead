<a id="system-architecture"></a>

# How a prediction reaches its recipient

A device can score an input without sending the original record to the person who reviews the case. It sends a single randomized number. A separate report lets a reviewer check how the service selected the model. These two outputs answer different questions about the same system.

CertHead v2.2.0 supports a [prediction assessment](certificates.md) and a [joint assessment](joint.md) of a decision to seek help. The first uses records to train and assess a model. The second examines an existing rule under stated assumptions about risk, cost and what a recipient can see.

<a id="follow-one-prediction"></a>

<a id="from-a-fixed-encoder-to-an-authorized-prediction"></a>

## What must happen before the device can send a prediction?

A [fixed encoder](own-data.md#choose-an-encoder) converts an input into numerical features. Its parameters stay unchanged. A **prediction head** uses those features to predict the target of interest. CertHead learns several candidate heads from training summaries with noise added to protect individual records. It fixes the list of candidates before it examines the evaluation records and their known outcomes.

A head qualifies only if it meets [all nine requirements](certificates.md) in one evaluation. Before issuing a prediction, the service checks the selected head’s [current authorization](operations.md) and whether the input still has a privacy allowance. The [privacy guarantees](privacy.md) apply to the specific information released under these conditions.

<a id="inside-the-trusted-environment"></a>

## Who can see the original records?

Only approved devices and processes can read original records. Together they form the **trusted environment**. The study reserves separate records for the initial decision to train, for training itself and for each scheduled evaluation. The first decision is called *screening*. It determines whether CertHead may read the training records.

| Stage | Information used | Result | When would the process stop or withhold a result? |
|---|---|---|---|
| Study design | Public records, encoder, target range, costs and review limit | Evaluation plan, reference model and plan identifier | The input dimensions disagree, the target range is invalid or a required class is absent from the public data. |
| Screening | Records reserved for the decision to train | Noisy summaries and a decision about training | The evidence cannot establish enough potential improvement over the reference model. |
| Training | Records reserved for fitting models | Candidate heads fitted from public summaries and noisy training statistics | The data are incomplete or a record identifier has already been used. |
| Evaluation | Records with known outcomes for this period | Performance bounds and a decision for each candidate | A failed or inconclusive check disqualifies that candidate. An interrupted evaluation can suspend predictions. |
| Prediction on a new input, also called inference | The input, its identifier and the current authorization | One randomized message | The input identifier has already been used or authorization is missing, expired or superseded. |

The **privacy ledger** is a database that retains privacy expenditure, identifiers of records already used, clock readings and current permissions. An **evaluation report** records the conclusions drawn from the released summaries. Checking that report cannot restore an expired permission.

<a id="at-the-prediction-boundary"></a>

<a id="how-the-device-protects-the-input-at-inference"></a>

## What does the device send?

1. A trusted application supplies the input and a stable identifier for that input. It also supplies the identifier of the model selection decision it expects to be current.
2. The device checks authorization and reserves the privacy allowance for one message. The encoder computes features locally. The head locates the selected feature value in a fixed interval and looks up the number assigned to that interval.
3. The device usually keeps the assigned number and sometimes substitutes another. This step is called *randomized response*. The device checks authorization again before sending the resulting number, called a *symbol*.
4. The recipient uses a table called the **decoder** for this model to convert the symbol to a score. A score of at least 0.5 on the normalized scale triggers review.

The original input, feature values, interval, assigned number, identifiers, ledger and true outcomes stay in the trusted environment. The recipient could still decode an old message after the device’s permission expires. A remote application must match each message to the correct decoder and withdraw obsolete decoders. The supplied HTTP service connects trusted processes on the same computer.

<a id="keep-the-evidence-reproducible"></a>

<a id="how-to-reproduce-a-model-selection-decision"></a>

<a id="reproduction-of-a-model-selection-decision"></a>

## How can a reviewer check the choice of model?

The study plan sets the number of records at each stage, feature thresholds, time limits and review policies. Each evaluation report identifies the previous decision and gives the results for all candidates. It names the selected head if one qualifies.

CertHead computes a decision identifier from this information. The reviewer uses public information and released summaries to reproduce the decision. The expected identifier must come from a source independent of the files being checked.

In the [wind simulation](wind.md), the verifier also checks delivery times, message order and how the study matched measured outcomes to earlier requests. A consistent report alone cannot establish that the instruments were accurate, the clock was reliable or the study followed the sampling plan.

<a id="which-information-crosses-each-boundary"></a>

## Why can a report remain valid after predictions stop?

![The device checks authorization and sends one randomized message to a decoder. The verifier checks the decision using released statistics and a separately retained identifier.](flow.svg)

In the wind simulation the selected model met all nine requirements on records from December 2014 through February 2015. A reviewer could still verify that result after authorization expired on 6 June 2015. During the nine days before the next decision, the service withheld predictions for all 36 requests.

<a id="evidence-for-an-intervention"></a>

## How does CertHead assess a decision to seek help?

A service may be able to ask a second source when the first lacks an answer. CertHead examines the proposed rule offline. The **case** describes how often answers can be missing or wrong, which combinations of events fit the evidence and when the service can call. The **agreement** states what the recipient can observe, how much the probabilities of visible events may change and what each action costs.

The software records its decision and the mathematical evidence for its bounds. The verifier checks the record against both inputs. A verified result can support the rule, exclude it or leave the question unresolved. The operator remains responsible for authenticating and protecting the files and for authorizing any live use.

<a id="package-map"></a>

<a id="software-interfaces"></a>

## Which software component performs each task?

| Purpose | Module or interface |
|---|---|
| Supply features from a fixed encoder | `certhead.adapters` |
| Define a study, train models and issue predictions | `certhead.Task`, `certhead.Inference` |
| Record privacy expenditure and manage authorization | `certhead.PrivacyLedger`, `certhead.Renewal` |
| Schedule evaluations and process batches of records with known outcomes | `certhead.monitor20`, `certhead.live20` |
| Compute performance bounds and check them with a separate calculation | `certhead.monitor_math19`, `certhead.audit19` |
| Reproduce study results and verify the sequence of events | `certhead.review20`, `certhead.audit20` |
| Record and verify a joint assessment of an intervention | `certhead.joint.issue`, `certhead.joint.verify` |

The [Python interface](api.md) describes the classes for training, prediction and authorization. The [joint assessment guide](joint.md) shows how to reproduce and interpret a calculation.
