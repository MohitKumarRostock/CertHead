---
title: How information moves through CertHead
description: The device sends one randomized message for prediction. A separate report lets reviewers check the choice of model and the conditions for its use.
---

<a id="system-architecture"></a>

<a id="how-a-prediction-reaches-its-recipient"></a>

# How information moves through CertHead

A reviewer who handles a case needs a score. A reviewer who checks the choice of model needs the evidence for that decision. Neither task requires the original input to leave the device. CertHead separates the message used for prediction from the report used to check the model.

CertHead v2.2.0 supports a [prediction assessment](certificates.md) and a [joint assessment](joint.md) of a rule for seeking help. The first uses records to train and assess a model. The second examines a proposed rule under stated assumptions about risk, cost and what a recipient can see.

<a id="follow-one-prediction"></a>

<a id="from-a-fixed-encoder-to-an-authorized-prediction"></a>

<a id="what-must-happen-before-the-device-can-send-a-prediction"></a>

## Model selection and permission to predict

A [fixed encoder](own-data.md#choose-an-encoder) converts an input into numerical features. Its parameters stay unchanged while CertHead trains a **prediction head**, a model for a particular task. For example, the encoder might summarize a sensor reading and the head might estimate the probability of a defect.

CertHead fits several candidate heads from summaries of the training records. It adds noise to protect individual records and fixes the candidate list before examining the evaluation records and their known outcomes.

A head qualifies only if it meets [all nine requirements](certificates.md) in one evaluation. Before issuing a prediction, the service checks the selected head’s [current authorization](operations.md) and whether the input still has a privacy allowance. The [privacy guarantees](privacy.md) apply to the specific information released under these conditions.

<a id="inside-the-trusted-environment"></a>

<a id="who-can-see-the-original-records"></a>

## Access to the original records

The **trusted environment** consists of the devices and processes authorized to read original records. The study must restrict that access and reserve separate sets of records for the initial decision to train, for training itself and for each scheduled evaluation. The initial decision, called *screening*, determines whether CertHead may read the training records.

| Stage | Information used | Result | When would the process stop or withhold a result? |
|---|---|---|---|
| Study design | Public records, encoder, target range, costs and review limit | Evaluation plan, reference model and plan identifier | The input dimensions disagree, the target range is invalid or a required class is absent from the public data. |
| Screening | Records reserved for the decision to train | Noisy summaries and a decision about training | The evidence cannot establish enough potential improvement over the reference model. |
| Training | Records reserved for fitting models | Candidate heads fitted from public summaries and noisy training statistics | The data are incomplete or a record identifier has already been used. |
| Evaluation | Records with known outcomes for this period | Performance bounds and a decision for each candidate | A failed or inconclusive check disqualifies that candidate. An interrupted evaluation can suspend predictions. |
| Prediction on a new input, also called inference | The input, its identifier and the current authorization | One randomized message | The input identifier has already been used or authorization is missing, expired or superseded. |

The **privacy ledger** is a database that retains privacy expenditure, identifiers of records already used, clock readings and current permissions. An **evaluation report** records the conclusions drawn from the released summaries. A report helps a reviewer check a past decision. The service needs the ledger to decide whether it may answer now.

<a id="at-the-prediction-boundary"></a>

<a id="how-the-device-protects-the-input-at-inference"></a>

<a id="what-does-the-device-send"></a>

## One authorized message for each input

1. A trusted application supplies the input and a stable identifier for that input. It also supplies the identifier of the model selection decision it expects to be current.
2. The device checks authorization and reserves the privacy allowance for one message. The encoder computes features locally. The head locates the selected feature value in a fixed interval and looks up the number assigned to that interval.
3. The device usually keeps the assigned number and sometimes substitutes another. This step is called *randomized response*. The device checks authorization again before sending the resulting number, called a *symbol*.
4. The recipient uses a table called the **decoder** for this model to convert the symbol to a score. A score of at least 0.5 on the normalized scale triggers review.

The input, features, interval, original index, identifiers, ledger and true outcomes stay in the trusted environment. A recipient could still decode an old message after the device’s permission expires. A remote application therefore needs to match messages to the correct decoder and withdraw obsolete decoders. The supplied HTTP service connects trusted processes on the same computer.

<a id="keep-the-evidence-reproducible"></a>

<a id="how-to-reproduce-a-model-selection-decision"></a>

<a id="reproduction-of-a-model-selection-decision"></a>

<a id="how-can-a-reviewer-check-the-choice-of-model"></a>

## Evidence for the choice of model

The study plan sets the number of records at each stage, feature thresholds, time limits and review policies. Each evaluation report identifies the previous decision and gives the results for all candidates. It records which head, if any, the service selected.

CertHead computes a decision identifier from this information. The reviewer uses public information and released summaries to reproduce the decision. The expected identifier must come from a source independent of the files being checked.

In the [wind simulation](wind.md), the verifier also checks delivery times, message order and how the study matched measured outcomes to earlier requests. A consistent report alone cannot establish that the instruments were accurate, the clock was reliable or the study followed the sampling plan.

<a id="which-information-crosses-each-boundary"></a>

<a id="why-can-a-report-remain-valid-after-predictions-stop"></a>

## Why a verified decision can expire

![The device checks authorization and sends one randomized message to a decoder. The verifier checks the decision using released statistics and a separately retained identifier.](flow.svg)

In the wind simulation the selected model met all nine requirements on records from December 2014 through February 2015. A reviewer could still verify that result after authorization expired on 6 June 2015. During the nine days before the next decision, the service withheld predictions for all 36 requests. The service needed new evidence to resume predictions.

<a id="evidence-for-an-intervention"></a>

<a id="how-does-certhead-assess-a-decision-to-seek-help"></a>

## A separate assessment for requests for help

A call to a second source can disclose a fact that the prediction alone would keep private. CertHead examines this decision offline using two inputs.

- The **case** states how often answers can be missing or wrong, which combinations of events fit the evidence and when the service can call.
- The **agreement** states what the recipient can observe, how much the probabilities of visible events may change and what each action costs.

The verifier checks the decision and the mathematical evidence for its bounds against both inputs. Changing the observation, for example by identifying the source of an answer, changes the question the verifier must check. A valid result can support the rule, exclude it or leave the question unresolved. The operator remains responsible for authenticating and protecting the files and for authorizing any live use.

<a id="package-map"></a>

<a id="software-interfaces"></a>

<a id="which-software-component-performs-each-task"></a>

## Python components and their roles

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
