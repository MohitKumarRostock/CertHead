---
title: Information flow and access to records
description: CertHead separates the message used to make a prediction from the evidence used to verify model selection. Each recipient receives different information.
---

<a id="system-architecture"></a>

<a id="how-a-prediction-reaches-its-recipient"></a>

<a id="how-information-moves-through-certhead"></a>

# Information flow and access to records

A prediction service has two distinct responsibilities. It must provide a score for each authorized request and retain evidence that the selected model meets the requirements for use. These responsibilities involve different recipients. A person reviewing a case needs the score. An evaluator assessing the model needs the evidence supporting its selection.

In the [prediction assessment](certificates.md), CertHead separates the message used to calculate the score from the report used to verify model selection. Both tasks can be performed without disclosing the original input to either recipient. CertHead v2.2.0 also provides a [joint assessment](joint.md) of a decision to consult a second source. That assessment considers what the decision itself reveals, how it affects the probability of failure and what it costs.

<a id="follow-one-prediction"></a>

<a id="from-a-fixed-encoder-to-an-authorized-prediction"></a>

<a id="what-must-happen-before-the-device-can-send-a-prediction"></a>

<a id="model-selection-and-permission-to-predict"></a>

## Model selection and authorization

A [fixed encoder](own-data.md#choose-an-encoder) converts an input into numerical features. A **prediction head** uses these features to predict an outcome. For example, an encoder may summarize sensor measurements, and a prediction head may use the summary to estimate the probability of a defect. Training changes the prediction head while the encoder remains fixed.

CertHead adds random noise to summaries of the training records to limit disclosure about any one record. It uses these summaries to fit several candidate heads. The set of candidates is fixed before the evaluation records and their known outcomes are examined.

A head qualifies only if it meets [all nine requirements](certificates.md) in the same evaluation. For each prediction, the service checks the model’s [current authorization](operations.md) and the remaining privacy allowance for that input. The [privacy guarantees](privacy.md) cover the specified disclosures under these conditions.

<a id="inside-the-trusted-environment"></a>

<a id="who-can-see-the-original-records"></a>

## Access to the original records

The **trusted environment** comprises the devices and processes authorized to read original records. The study reserves separate records for screening, training and each scheduled evaluation. **Screening** determines whether the potential improvement over a reference model justifies access to the training records.

| Stage | Information used | Result | Conditions that prevent further action |
|---|---|---|---|
| Study design | Public records, encoder, target range, costs and review limit | Evaluation plan, reference model and plan identifier | The input dimensions disagree, the target range is invalid or a required class is absent from the public data. |
| Screening | Records reserved for the decision to train | Noisy summaries and a decision about training | The evidence cannot establish enough potential improvement over the reference model. |
| Training | Records reserved for fitting models | Candidate heads fitted from public summaries and noisy training statistics | The data are incomplete or a record identifier has already been used. |
| Evaluation | Records with known outcomes for this period | Performance bounds and a decision for each candidate | A failed or inconclusive check disqualifies that candidate. An interrupted evaluation can suspend predictions. |
| Prediction on a new input, also called inference | The input, its identifier and the current authorization | One randomized message | The input identifier has already been used or authorization is missing, expired or superseded. |

The **privacy ledger** records how much of the privacy budget the service has used, which records it has processed, the times it has observed and the permissions in force. An **evaluation report** contains the conclusions derived from the released summaries. The report documents a past decision. The service consults the ledger to determine whether it may issue a prediction for a new request.

<a id="at-the-prediction-boundary"></a>

<a id="how-the-device-protects-the-input-at-inference"></a>

<a id="what-does-the-device-send"></a>

<a id="one-authorized-message-for-each-input"></a>

## Transmission of a single authorized prediction

1. A trusted application supplies the input, a stable identifier for that input and an identifier for the model selection decision it expects to be in force.
2. The device checks authorization and reserves the privacy allowance for one message. The encoder computes the features locally. The prediction head determines which of several fixed intervals contains the selected feature value. Each interval has an assigned number, called an *index*.
3. The device selects the assigned index or an alternative according to specified probabilities. This procedure is called *randomized response*. The device checks authorization again before transmitting the selected index, called a *symbol*.
4. The recipient converts the symbol to a score using the model’s **decoder**, a table of scores. A score of at least 0.5 on the normalized scale triggers review.

The original input, features, interval, assigned index, identifiers, ledger and true outcomes remain in the trusted environment. Expiry of authorization prevents further predictions but cannot prevent a recipient from decoding a previously transmitted message. A remote application must associate each message with the correct decoder and withdraw obsolete decoders. The supplied HTTP service connects trusted processes on the same computer.

<a id="keep-the-evidence-reproducible"></a>

<a id="how-to-reproduce-a-model-selection-decision"></a>

<a id="reproduction-of-a-model-selection-decision"></a>

<a id="how-can-a-reviewer-check-the-choice-of-model"></a>

## Evidence for the choice of model

The study plan specifies the number of records at each stage, feature thresholds, time limits and review policies. Each evaluation report identifies the preceding decision, gives the results for all candidates and identifies the selected head, if any.

CertHead computes a decision identifier from the report. A reviewer can reconstruct the decision from public information and the released summaries. To detect an unauthorized change to the report, the reviewer needs the expected identifier from an independent source.

In the [wind simulation](wind.md), the verifier also checks delivery times, message order and how the study matched measured outcomes to earlier requests. A consistent report alone cannot establish that the instruments were accurate, the clock was reliable or the study followed the sampling plan.

<a id="which-information-crosses-each-boundary"></a>

<a id="why-can-a-report-remain-valid-after-predictions-stop"></a>

<a id="why-a-verified-decision-can-expire"></a>

## Verification after authorization expires

![The device checks authorization and sends one randomized message to a decoder. The verifier checks the decision using released statistics and a separately retained identifier.](flow.svg)

In the wind simulation, the selected model met all nine requirements on records from December 2014 through February 2015. Its authorization expired on 6 June 2015. The decision remained verifiable, but the service withheld all 36 predictions requested during the nine days before a new assessment provided sufficient evidence to resume prediction.

<a id="evidence-for-an-intervention"></a>

<a id="how-does-certhead-assess-a-decision-to-seek-help"></a>

<a id="a-separate-assessment-for-requests-for-help"></a>

## Disclosure when consulting a second source

A service that lacks a supporting record may request a copy from a second source. This change in how the service handles a request is an **intervention**. An observer who sees the request for a copy may infer that the first source lacks the record. CertHead assesses this disclosure offline using two inputs.

- The **case** specifies how often answers may be missing or incorrect, which combinations of these events are consistent with the evidence and when the service can consult the second source.
- The **agreement** specifies what the recipient observes, how much the probability of any visible event may change when one protected fact changes and what each action costs.

The verifier checks the decision and the mathematical justification for its bounds against both inputs. Disclosing which source supplied an answer changes the privacy assessment even when the answers remain identical. The evidence may support the rule, exclude it or leave the decision unresolved. The operator remains responsible for authenticating the files, protecting their contents and authorizing any operational use.

<a id="package-map"></a>

<a id="software-interfaces"></a>

<a id="which-software-component-performs-each-task"></a>

<a id="python-components-and-their-roles"></a>

## Software components and responsibilities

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
