---
title: CertHead — Joint privacy and risk certification for trustworthy AI
emoji: 🛡️
colorFrom: green
colorTo: blue
sdk: static
app_file: index.html
pinned: false
short_description: Joint privacy and risk certification for trustworthy AI
tags:
  - arxiv:2611.33333
  - arxiv:2612.17990
  - arxiv:2612.36569
  - trustworthy-ai
  - differential-privacy
  - industrial-ai
  - model-evaluation
  - local-differential-privacy
  - reproducibility
  - binary-classification
  - regression
---

<a id="private-prediction-with-a-fixed-encoder"></a>

<a id="how-can-a-model-make-a-prediction-while-limiting-disclosure"></a>

# CertHead · Joint privacy and risk certification for trustworthy AI

CertHead is a mathematical framework for trustworthy AI. It assesses whether the same predictor or decision rule meets the stated requirements for privacy and risk. An assessment may also include limits on cost and workload.

A privacy mechanism can limit disclosure by randomizing the message a model sends. The change can also affect the prediction. CertHead evaluates the resulting error with the privacy mechanism in place. **Risk** is the expected loss. If each failure incurs a loss of one and success incurs no loss, risk is the probability of failure.

[Mathematical foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html) · [How to read a certificate](https://mohitkumarrostock.github.io/CertHead/guide.html)

## Mathematical contributions

Three papers by Mohit Kumar and Somayeh Kargaran address complementary questions about prediction.

- [Risk certificates](https://arxiv.org/abs/2611.33333v1) give lower bounds on the smallest mean squared error attainable from fixed features when the rate at which predictions can change is limited.
- [Optimal private prediction](https://arxiv.org/abs/2612.17990v1) characterizes when a summary of those features preserves the smallest attainable mean squared error at a given privacy level for a known distribution.
- [Private task adaptation](https://arxiv.org/abs/2612.36569v1) provides a way to select a predictor from statistics released under differential privacy. A separate assessment bounds the risk of the selected predictor and the improvement still possible within the permitted family.

[Subsequent research on intervention](https://mohitkumarrostock.github.io/CertHead/research-integrated.html) examines decisions under incomplete evidence. Several patterns of errors and missing information may agree with the observations. The assessment asks whether all, some or none of these patterns meet the requirements together.

## Scope of this demonstration

The demonstration in this directory illustrates the prediction study in CertHead 2.1.0. The [current Space](https://huggingface.co/spaces/MohitKumarRostock/CertHead) also illustrates the assessment of an intervention in version 2.2.0.

## Joint assessment of a decision

In the **Joint assessment** view of the current Space, a document review service must return both a language model’s judgment and the passage that supports it. Two sites store the same judgment. If the first site lacks the passage, the second may still have a copy. Retrieving the passage cannot correct a mistaken judgment. The advantage of contacting the second site depends on which records the sites lack in common. CertHead determines whether all, some or none of the patterns of errors and missing records allowed by the evidence meet the risk and cost requirements together. The software also tests the privacy of the decision.

The [language-model study](https://mohitkumarrostock.github.io/CertHead/language-models.html) uses 2,147 recorded judgments from a quantized DeBERTa-v3-small classifier on whether a passage implies a statement. Missing passages, response delays and prices are assumptions. With only the selection instruction visible, the privacy factor is 17/8 for one decision. Revealing which site supplied the answer can remove any finite bound under the assumed limit on delays. The cost and failure rates stay the same. Generated text and repeated disclosures require separate assessments.

The [purchasing example](https://mohitkumarrostock.github.io/CertHead/application.html#illustration-of-a-purchasing-decision) illustrates a decision before a trial. At the original prices, one million requests and an assumed cost of $100 per failure give a minimum expected saving of about $846. An additional fixed charge of $1,000 exceeds this amount. A buyer who requires a positive minimum saving would need different terms or stronger evidence.

[Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html) · [Cost comparison](https://mohitkumarrostock.github.io/CertHead/intervention/cost.html) · [Evaluation materials](https://mohitkumarrostock.github.io/CertHead/evaluate.html)

## Private prediction

A device can keep the original input to itself and send a partly randomized message. A recipient uses that message to calculate a score and decide whether to ask for a human review. The prediction examples use synthetic cases and recorded results from CertHead 2.1.0.

The [release directory](https://mohitkumarrostock.github.io/CertHead/releases.html) identifies the software, research reports and assumptions for each study.

<a id="requirements-for-private-prediction"></a>

<a id="which-checks-must-a-prediction-model-pass"></a>

## Nine requirements for a prediction model

An encoder converts the input into numbers called features. A smaller model, the prediction head, learns to make a prediction from those features. The encoder stays fixed while the head learns.

A prediction head qualifies only if it meets all nine requirements in a single evaluation. Seven checks use the same records with known answers. They give lower or upper limits on the model’s expected performance while accounting for the noise used to protect records. Two establish differential privacy under the assumptions below. An inconclusive result prevents qualification.

The **Nine certificates** view opens with prediction risk. The **Assumptions and limits** view explains what the guarantees cover. The service checks authorization separately for each prediction request. Reproducing a decision cannot authorize a prediction.

A privacy guarantee compares two inputs that differ in a specified way. The privacy parameter ε limits how much the chance of an output can change. The additive allowance δ is zero for both mechanisms. For each permitted comparison of records or inputs, the probability of any output event can increase by at most a factor of exp(ε).

| Certificate | Qualification requirement |
|---|---|
| 1. Prediction risk | The upper bound on average expected squared error is at most 0.10. |
| 2. Excess risk | The upper bound on excess risk is at most 0.01. |
| 3. Central differential privacy | ε ≤ 1 and δ = 0 for replacement of one record at a fixed position. |
| 4. Local differential privacy | ε ≤ 2 and δ = 0 for one authorized randomized message per input under a fixed model. |
| 5. Recall | The lower bound on the expected fraction of positive cases flagged for review is at least 70%. |
| 6. False positive rate | The upper bound on the expected fraction of negative cases flagged for review is at most 20%. |
| 7. Relative reduction in prediction risk | A paired comparison establishes a reduction of at least 5% relative to a public reference model with positive risk. |
| 8. Expected cost savings | The lower bound on average expected savings relative to the public reference model is greater than zero. |
| 9. Expected human review workload | The upper bound on the expected fraction of cases flagged for review must not exceed the limit in the evaluation plan. |

The device sends one randomized message per authorized prediction. The recipient converts the message into a score. For each record, the expected squared error is the average of the possible squared errors weighted by their probabilities. Prediction risk is the mean of these expectations over the evaluation records.

Excess risk is the candidate’s risk minus the lowest risk in a prespecified family of prediction rules. This family includes the candidate. Certificate 7 uses a different comparison. It compares the candidate with a fixed public reference model.

A normalized score of at least 0.5 triggers a review request. A positive case has label 1 in binary classification or an observed target at or above the midpoint of the specified range in bounded regression.

<a id="which-assumptions-matter"></a>

<a id="assumptions-and-scope"></a>

<a id="which-records-and-messages-do-the-guarantees-cover"></a>

## Scope of the guarantees

**Study design.** The encoder converts each input into numerical features. The team chooses the encoder, preprocessing steps, features, interval boundaries, public reference model and study plan independently of the protected records. In the scheduled evaluation protocol, each candidate uses one feature. The team divides its range into two, three or four intervals.

**Record privacy.** A trusted process adds independent Laplace noise to the summary statistics it releases. The team assigns records to screening, training and each scheduled evaluation independently of the protected values. These datasets share no records. The joint guarantee covers one record. Protecting a person’s or machine’s entire history requires a separate analysis.

**Input privacy.** The input and its features remain on the trusted device. The decision to send a message must be independent of the protected input. The device uses randomized response to select the message it sends. The recipient uses the same randomized message to compute the score and decide whether to request human review. Generating a second randomized response for the same input requires additional privacy budget. Decoding the same message again consumes no additional budget. If the same record also serves as an inference input, the study team must assess the combined privacy loss.

**Statistical coverage.** For fixed screening and evaluation records, all seven performance bounds hold simultaneously with probability at least 96%. This probability refers to the noise added to the screening and evaluation statistics. The guarantee covers all candidates fixed before evaluation and up to five scheduled evaluations. The two privacy guarantees follow separately from the properties of their mechanisms.

**Inconclusive results.** A candidate cannot qualify if any requirement remains inconclusive. For example, CertHead cannot certify recall if the noisy statistics cannot establish that the evaluation set contains a positive case.

**Authorization.** Before each prediction, the service checks whether the selected model still has valid authorization. Authorization permits evaluation under human supervision. If authorization expires, the service withholds predictions until it authorizes a qualifying model.

**Limitations.** The certificates give no guarantee of future accuracy, fairness across subgroups, regulatory compliance or the security of the entire system.

[Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html) · [Certificate definitions and calculations](https://mohitkumarrostock.github.io/CertHead/certificates.html) · [Subgroup performance and review capacity](https://mohitkumarrostock.github.io/CertHead/assurance.html) · [Limitations](https://mohitkumarrostock.github.io/CertHead/limitations.html)

<a id="model-selection-and-authorization"></a>

<a id="which-model-can-the-service-use"></a>

## Model selection and authorization

The evaluation determines which candidates qualify. A separate selection rule determines which qualifying model the service authorizes. The **Model selection** view shows how these two decisions differ.

Certificates 7 and 8 compare each candidate with the public reference model on the same records. For Certificate 7, the lower bound on reference risk must be positive. CertHead subtracts the candidate’s expected squared error from 95% of the reference model’s expected squared error on each record. The lower confidence bound on the mean of these paired differences must be at least zero.

For Certificate 8, expected savings equal the reference model’s expected cost minus the candidate’s expected cost. The study plan specifies the costs of a missed positive case, a review and a false alarm.

<a id="when-does-the-service-replace-an-authorized-model"></a>

### Evidence for replacing an authorized model

A replacement decision compares a qualifying alternative with the model already in use. A positive saving relative to the public reference model alone does not establish that switching models would reduce expected cost.

**Illustration with historical measurements.** The [wind study](https://mohitkumarrostock.github.io/CertHead/wind.html) used measurements from four ENGIE turbines at La Haute Borne, available through OpenOA. The candidates used wind speed and the public reference model used wind direction. The comparison therefore includes the effect of using different features.

The study team clipped measured power to the range from 0 to 1,600 kW and divided the result by 1,600 kW. A measured value of at least 800 kW defined a positive case. The plan limited expected review workload to 45%. It assigned 5 cost units to each missed positive case and 0.1 units to each review. A false alarm incurred an additional cost of 1 unit. The study did not measure financial savings at the site.

In this simulation, the same alternative had to qualify in two consecutive periods under the same cost assumptions. In each period, the lower bound on its additional expected savings had to exceed 1 cost unit per 1,000 records. The study evaluated 12 models in five periods. In 12 of the 60 reports, the candidate met all nine requirements. The service selected one qualifying model in each period and switched models once.

The **Authorization expiry** view shows the simulated requests before, during and after a nine-day gap in authorization. The 14-day delay applied to evaluation labels. A separate 48-hour delay applied to the measured outcome for each issued prediction.

<a id="explore-the-six-examples"></a>

<a id="three-interactive-experiments"></a>

<a id="prediction-error-review-capacity-and-delayed-labels"></a>

<a id="what-happens-when-scores-vary-staff-are-busy-or-answers-arrive-late"></a>

## Prediction error, review capacity and delays

The **Experiments** view presents three questions. The first two use synthetic examples. The third uses a simulation based on historical measurements. Each calculation appears after the reader selects an answer. The examples run in the browser. The Space accepts no data uploads, sends no answers to a server and cannot authorize predictions.

<a id="1-prediction-error"></a>

<a id="1-does-it-matter-when-the-scores-are-averaged"></a>

### 1. Expected squared error

For one input, different randomized messages can produce different scores. Is the expected squared error the same as the squared error of the mean score? The experiment shows both calculations for a fixed input and a binary label.

<a id="what-can-nine-passes-leave-unresolved"></a>

<a id="2-human-review-capacity"></a>

<a id="2-how-often-will-the-review-team-run-out-of-slots"></a>

### 2. Probability of exceeding review capacity

Certificate 9 bounds the expected fraction flagged for review. A separate staffing calculation gives the probability that review requests exceed the available slots in a batch. In this example, a team has 33 review slots for a batch of 100 inputs. Each slot allows the team to review one case. Would one additional slot reduce the probability of exceeding capacity to 5% or less?

The model divides the range of one feature into two intervals. The probability of a review request depends on which interval contains the input’s feature value. The experiment and the **Review demand** view both start with 22 inputs in the upper interval, 78 in the lower interval and 33 review slots.

The **Workload limit** view illustrates the upper confidence bound in Certificate 9. The **Review demand** view illustrates the separate staffing target.

<a id="3-delayed-labels"></a>

<a id="3-what-if-the-correct-answer-arrives-after-permission-expires"></a>

### 3. Delayed observations and authorization

If authorization expires before the next evaluation, the service must withhold predictions until it can authorize a model. In this example, a model uses wind speed to estimate a turbine’s active power. The label is the power measured for the same turbine during the same ten-minute interval. How many predictions must the service withhold if authorization expires before the labels arrive?

The wind study simulated a 14-day delay for the third evaluation. All other delays in this experiment are hypothetical. The exercise assumes four requests per day. It also assumes that the service authorizes a qualifying model before the first request on the day the labels arrive.

<a id="when-can-a-language-service-rely-on-private-review"></a>

## Illustration with language-model services

**Review decisions.** The study examines how a language service requests human review and assesses failures among requests that receive no review. The coordinator observes a randomized instruction at a scheduled time. The request and the proposed answer remain local. The privacy guarantee limits how much the probability of either instruction can change when the local information changes.

For a specified distribution of requests, the expected fraction sent for review must be at most 20%. Among unreviewed requests, the probability of an incorrect, incomplete or withheld answer must be at most 5%. A separate assessment limits what its decision reveals about any one assessment record. These requirements are separate from the nine certificates in v2.1.0.

The [research report and replay](https://github.com/MohitKumarRostock/CertHead/tree/main/research/language-services) describe three laboratory decisions. A service that returned dates and citations received approval under simulated retrieval faults. Direct extraction returned identical answers. Both assessments of a procedure retrieval service withheld approval.

The [interactive study](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) shows how the mix of requests affects expected review workload. It specifies no staffing level. The [standalone demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead/resolve/main/language-services.html?download=true) also runs offline.

<a id="independent-evaluation-of-the-prediction-model"></a>

<a id="what-can-another-team-check"></a>

## Independent verification

The [reproduction guide](https://mohitkumarrostock.github.io/CertHead/reproduce.html) explains how to verify the installation, reconstruct five model decisions and test whether the verifier detects a change to a copy of the evidence. The [evaluation kit](https://mohitkumarrostock.github.io/CertHead/evaluation.html) requires Python 3.10 or later. The [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) accepts successful, unsuccessful and incomplete attempts.

**For independent reviewers.** The [independent review worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) contains two mathematical exercises and a separate privacy review. Reviewers derive the minimum prediction risk and compare the probabilities of each possible message across input indices. The worksheet asks them to record both results before consulting examples, code or reference answers.

These commands install CertHead v2.1.0 and check the evidence included in the package.

```sh
python -m pip install certhead-ai==2.1.0
python -I -m certhead verify
```

The expected evidence identifier is `3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29`. The [verification procedure](https://mohitkumarrostock.github.io/CertHead/validation.html) lists the expected results. Reproducing the recorded decisions cannot establish whether the original measurements were accurate or whether the privacy proofs are correct.

[Independent evaluation opportunities](https://mohitkumarrostock.github.io/CertHead/participate.html) · [Evaluation results](https://mohitkumarrostock.github.io/CertHead/dashboard.html) · [Guide to the evidence](https://mohitkumarrostock.github.io/CertHead/evidence.html)

<a id="discussion-and-confidential-reporting"></a>

<a id="where-can-i-ask-a-question-or-report-a-concern"></a>

## Public discussion and confidential reporting

The [Space discussion](https://huggingface.co/spaces/MohitKumarRostock/CertHead/discussions/1) welcomes questions about the examples. The [Community Calls invitation](https://discuss.huggingface.co/t/when-should-a-trustworthy-ai-system-withhold-a-prediction/194550) asks reviewers to explain a gap in authorization. Public comments should exclude records, credentials, logs and personal details. The [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy) covers suspected privacy violations, incorrect certificates and unauthorized predictions.

## Attribution

- **CertHead project (2026).** [*Joint Privacy and Risk Certification for Trustworthy AI*](https://mohitkumarrostock.github.io/CertHead/research/12.5/). Research Release 12.5, 29 December 2026. [Research kit](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.5) · [BibTeX](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.5/CITATION.bib) · [Original 12.5 release](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5)
- **Original research** by Mohit Kumar and Somayeh Kargaran (2026). [Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework](https://arxiv.org/abs/2612.36569). [Version 1](https://arxiv.org/abs/2612.36569v1).
- **Software** by Mohit Kumar (2026). [CertHead 2.1.0](https://doi.org/10.5281/zenodo.25585259).
- Copyright 2026 Mohit Kumar. Original code [Apache 2.0](https://github.com/MohitKumarRostock/CertHead/blob/main/LICENSE), original documentation [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Third-party material](https://github.com/MohitKumarRostock/CertHead/blob/main/THIRD_PARTY.md).
