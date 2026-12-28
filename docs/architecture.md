# System architecture

The application supplies a fixed encoder, the data and the decision rules. A **trusted environment** consists of the devices and processes authorized to read the original records. CertHead trains and evaluates candidate models there. A reviewer can reproduce the model selection decision from the released statistics without reading the original records.

<a id="follow-one-prediction"></a>

## From a fixed encoder to an authorized prediction

A [fixed encoder](own-data.md#choose-an-encoder) maps an input to a vector of features. A **prediction head** is a task-specific model that uses these features to predict a target. CertHead fits several candidate heads using differentially private training statistics. It fixes the candidate list before examining the labeled evaluation records.

A candidate qualifies if it meets [all nine requirements](certificates.md) in the same evaluation. The service can issue a prediction only while the selected head has [current authorization](operations.md). For each authorized request, the device processes the input locally and sends one randomized message. The recipient derives the prediction and the review decision from this message. The [privacy guarantees](privacy.md) apply to the information released under these conditions.

## Inside the trusted environment

The study assigns disjoint sets of protected records to screening, training and each scheduled evaluation. Screening determines whether CertHead may read the training records. Evaluation determines which fitted models qualify.

| Stage | Inputs | Outputs | Reasons to stop or withhold a result |
|---|---|---|---|
| Study design | Public records, fixed encoder, target range, costs and limit on expected review workload | Evaluation plan, reference model and plan identifier | The input dimensions disagree, the target range is invalid or the public data lack a required class. |
| Screening | Records reserved for screening | Noisy statistics and a decision on whether training may proceed | The evidence cannot establish the required potential reduction in risk relative to the reference model. |
| Training | Records reserved for training | Candidate heads fitted from public statistics and noisy training statistics | A record identifier has already been used or the data are incomplete. |
| Evaluation | The labeled records for the scheduled period | Performance bounds for all candidates and a qualification decision for each | A failed or inconclusive check disqualifies the affected candidate. An interrupted evaluation can suspend predictions. |
| Inference | An input, its identifier and the current authorization record | One randomized message | The input identifier has already been used or authorization is absent, superseded or expired. |

The **privacy ledger** is a persistent database. It records privacy expenditure, identifiers of records already used, clock readings and current permissions. The **evaluation report** records the conclusions derived from the released statistics. A verified report cannot restore an expired authorization.

<a id="at-the-prediction-boundary"></a>

## How the device protects the input at inference

1. A trusted application supplies the input, an identifier that remains the same for every request involving that input, and the identifier of the expected model selection decision.
2. The device checks authorization and reserves the privacy budget for one randomized response. The encoder computes the features locally. The prediction head locates the interval containing the selected feature value and looks up the index assigned to that interval.
3. The device applies randomized response to the index. It checks authorization again before sending the resulting output index, called a *symbol*.
4. The recipient uses the decoder associated with the authorized model to convert the symbol to a score. A score of at least 0.5 on the normalized scale triggers review.

The input, feature values, interval, original index, identifiers, ledger and labels remain in the trusted environment. A decoder held by a recipient can convert a message to a score even after the device’s authorization expires. A remote application must associate messages with the correct decoder and withdraw obsolete decoders. The supplied HTTP service supports trusted processes on the same computer.

<a id="keep-the-evidence-reproducible"></a>

## How to reproduce a model selection decision

The study plan specifies the number of records in each data split, feature thresholds, time limits and review policies. Each evaluation report identifies the preceding decision, records the results for all candidates and names the selected head, if any. CertHead computes a decision identifier from this information. A reviewer compares the computed identifier with an expected identifier obtained independently of the files under review.

In the wind simulation, the verifier also checks delivery times, the sequence of messages and the assignment of labels to earlier requests. Verification uses the statistics released during the study. The recorded results alone cannot establish instrument accuracy, clock integrity or whether the site followed the sampling procedure.

## Which information crosses each boundary?

![The device checks authorization and sends one randomized message to a decoder. The verifier uses the released statistics and a separately retained identifier.](flow.svg)

In the wind power simulation, the selected model met all nine requirements on the evaluation set for December 2014 through February 2015. A reviewer could still verify those results after authorization expired on 6 June 2015. During the nine days before the next authorization decision, the service withheld predictions for all 36 requests.

## Package map

| Purpose | Module or interface |
|---|---|
| Supply features from a fixed encoder | `certhead.adapters` |
| Define a study, train models and issue predictions | `certhead.Task`, `certhead.Inference` |
| Record privacy expenditure and manage authorization | `certhead.PrivacyLedger`, `certhead.Renewal` |
| Schedule evaluations and process labeled batches | `certhead.monitor20`, `certhead.live20` |
| Compute performance bounds and verify them with a separate calculation | `certhead.monitor_math19`, `certhead.audit19` |
| Reproduce study results and verify the sequence of events | `certhead.review20`, `certhead.audit20` |

The [public Python interface](api.md) provides access to the task, inference and authorization classes. The numbered modules in the table identify the implementations used to calculate and verify the results.
