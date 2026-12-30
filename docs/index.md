---
title: Risk and Privacy Certificates for Trustworthy AI
description: CertHead evaluates privacy and risk for a specified prediction or intervention. The assessment distinguishes uniform support from uncertainty and exclusion.
hide: [toc]
---

<div class="ch-hero ch-home" markdown="1">

<div class="ch-label">CertHead v2.2.0 &nbsp; / &nbsp; Python 3.10+</div>

# <span class="ch-name">CertHead —</span> Risk and Privacy Certificates for Trustworthy AI

CertHead assesses whether an AI system meets specified requirements for privacy and risk. A certificate identifies the protected input, what a recipient can observe, the population to which the risk applies and the assumptions needed for the conclusion.

<div class="ch-links" markdown="1">

[Joint assessment](joint.md) [Nine prediction requirements](certificates.md) [Scientific foundations](foundations.md) [Research candidate RC3](https://mohitkumarrostock.github.io/CertHead/research/12.26/) [Research Release 12.5](https://mohitkumarrostock.github.io/CertHead/research/12.5/)

</div>
</div>

**Private intervention.** Version 2.2.0 evaluates a fixed rule for seeking assistance. The [joint assessment](joint.md) determines whether all, some or none of the distributions consistent with the evidence satisfy the risk and cost requirements. It also tests a privacy bound for the specified observation.

**Private prediction.** Version 2.2.0 retains the prediction interfaces of v2.1.0. CertHead supports binary classification and bounded regression. For a fixed set of labeled records, it bounds the expected squared prediction error. Central differential privacy protects individual records during screening, training and evaluation. Local differential privacy limits what a recipient can infer about an input from one authorized randomized message under a fixed model.

## Earlier research and illustrations

**[Integrated research candidate 0.1.0rc3](https://mohitkumarrostock.github.io/CertHead/research/12.26/)** assesses private prediction and intervention under limits on risk, call capacity and cost. A language-model illustration shows when complementary access to evidence helps and when the same rule fails. The project has checked the calculations internally. Independent technical evaluation remains open.

[Review package](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Review.zip) · [Qualification study](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26.pdf) · [Interactive illustration](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-Demonstration.html) · [Offline software](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-RC3.zip) · [Earlier candidate RC2](https://mohitkumarrostock.github.io/CertHead/research/12.19/)

**[Research Release 12.5, Revision 1](https://mohitkumarrostock.github.io/CertHead/research/12.5/)** derives two exact risk bounds for a fixed population with known groups, a randomized review instruction and imperfect reference judgments. The first determines when the evidence excludes every permitted rule. The second determines when one rule meets the requirements under every compatible assignment of true labels. Assessing a fixed service for future use requires separate evidence.

[Research guide](research-12.5.md) · [Research report](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5.pdf) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [Reproducibility kit](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Kit.zip) · [Proposed pilot](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Pilot.pdf)

**Language-model illustration.** The [original Phase 12.0 study](https://mohitkumarrostock.github.io/CertHead/language-services/) examines what a review instruction discloses when responses remain local. Its three simulated decisions are unchanged. The research studies do not alter the nine software requirements.

<div class="ch-paths" markdown="1">

[Assumptions and limits](limitations.md)
[Privacy guarantees](privacy.md)
[Interactive illustrations](https://mohitkumarrostock.github.io/CertHead/demo/)
[Validation and reproducibility](evidence.md)
[Independent evaluation](participate.md)

</div>

## Intervention under uncertain dependence

Suppose two procedures can supply the same answer. Each lacks the answer on one request in eight. When the gaps coincide, asking the alternative procedure cannot recover a missing answer. When they rarely coincide, a timely call may justify its cost.

In a synthetic illustration, a bound of **1/51** on the probability of simultaneous absence in each group supports the intervention when the recipient sees only the instruction. Relaxing that bound to **1/48** leaves the decision unresolved. With the original bound, revealing which procedure supplied the answer violates the privacy requirement under the stated delay model.

[Reproduce the three decisions](joint.md) · [Scope of the prediction guarantees](limitations.md)

<a id="what-makes-a-prediction-eligible-for-use"></a>

<a id="how-does-certhead-adapt-a-model-to-a-new-task"></a>

## How does CertHead train a task-specific model?

An **encoder** converts an input into numerical features. A **prediction head** uses these features to predict a target. CertHead trains the prediction head while keeping the encoder fixed.

In binary classification, the target takes one of two values. In bounded regression, the target lies within a specified numerical range.

For scheduled evaluations in CertHead v2.1.0, each prediction head uses one feature. The evaluation plan divides the range of that feature into two to four intervals. The encoder, preprocessing steps, feature and interval boundaries must be chosen independently of the protected records.

Before training, CertHead uses a screening dataset to assess whether a model could achieve the required reduction in prediction risk relative to a reference model. If screening allows training, CertHead adds noise to summary statistics from the training set and uses those statistics to fit candidate prediction heads. Each candidate remains fixed throughout evaluation on separate labeled datasets.

At inference, the input and its features remain on the device. The prediction head assigns a numerical index to each feature interval. The device finds the interval containing the observed feature value. It then uses **randomized response** to send either the assigned index or an alternative. The recipient converts the transmitted index into a prediction score. That score determines whether the case is flagged for review.

![The device checks authorization before sending a randomized message. A reviewer can reproduce the evaluation separately.](flow.svg)

[Using a pretrained encoder](own-data.md#choose-an-encoder) · [System architecture](architecture.md) · [Monitoring and recertification](operations.md)

## What do the nine certificates establish?

A certificate states a mathematical guarantee and the assumptions under which it holds. Seven certificates bound model performance. Two specify the differential privacy guarantees. One prediction head must meet all nine requirements. CertHead evaluates all seven performance measures on the same labeled records.

<div class="ch-evidence" markdown="1">
<details open markdown="1">
<summary><span>01–02</span> Prediction error <b>2 checks</b></summary>

**1. Prediction risk.** The same input can yield different predictions because the device randomizes the message. For each record, CertHead averages the squared prediction error over the possible messages, weighted by their probabilities. Prediction risk is the mean of these expected errors across the evaluation set. Its upper bound must be at most 0.10.

Binary targets take the values 0 and 1. For regression, CertHead clips the target to the specified range and rescales it to [0, 1] before computing the squared error.

**2. Excess risk** measures how much the candidate’s risk exceeds the lowest risk achievable by a predefined family of prediction rules on the same evaluation set. The upper bound on this difference must be at most 0.01. The family includes every permitted assignment of output indices to the specified feature intervals.

</details>
<details markdown="1">
<summary><span>03–04</span> Differential privacy <b>2 guarantees</b></summary>

Both mechanisms provide pure differential privacy (δ = 0). The privacy budget ε limits how much a change in one protected record or input can affect the distribution of the output. For any set of possible outputs, the probability of that set can increase by a factor of at most exp(ε).

**3. Central differential privacy** protects individual records used for screening, training and evaluation. The guarantee applies when one record at a fixed position is replaced (ε ≤ 1). Each record can contribute to only one of these releases.

**4. Local differential privacy** protects the input at inference. The guarantee applies to one authorized randomized message under a fixed model (ε ≤ 2). Reusing a record or sending further randomized messages requires a separate calculation of privacy loss.

</details>
<details markdown="1">
<summary><span>05–09</span> Detection, cost and review workload <b>5 checks</b></summary>

A normalized score of at least 0.5 triggers review. In binary classification, the class label determines whether a case is positive. For the calculation of recall and the false positive rate in regression, a case is positive if its target is at or above the midpoint of the specified range.

| Certificate | Quantity | Requirement |
|---|---|---|
| 5. Recall | Expected fraction of positive cases flagged | Lower bound ≥ 70% |
| 6. False positive rate | Expected fraction of negative cases flagged | Upper bound ≤ 20% |
| 7. Relative risk reduction | Reduction in prediction risk relative to a public reference model with positive risk | At least 5%, with both models evaluated on the same records using a paired comparison |
| 8. Expected cost savings | Expected cost of the reference model minus that of the candidate | Lower bound > 0 |
| 9. Expected review workload | Expected fraction of all cases flagged for review | Upper bound at or below the limit in the evaluation plan |

</details>
</div>

For the fixed evaluation datasets, **all seven performance bounds hold simultaneously with probability at least 96%**. This probability refers to the noise added to the statistics for differential privacy. It describes how often the bounds cover the performance measures if the noise is drawn repeatedly with the records held fixed.

A model cannot qualify if it fails any requirement or if the evidence leaves any requirement unresolved. Even when all nine requirements hold, the evaluation does not establish accuracy on future inputs, fairness across subgroups or the safety of autonomous decisions.

[The nine requirements](certificates.md) · [Privacy assumptions](privacy.md) · [Scope and limitations](limitations.md)

<a id="from-research-to-software"></a>

## Scientific basis of the risk and privacy guarantees

Mohit Kumar and Somayeh Kargaran developed the mathematical framework in [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). The [scientific foundations](foundations.md) explain when a bound on prediction risk extends from an evaluation sample to a population.

Mohit Kumar developed CertHead.

## When may a model issue a prediction?

CertHead v2.1.0 supports up to five scheduled evaluations, including the first. Each evaluation uses a separate set of labeled records. The application starts a scheduled evaluation when all labels for that batch are available within the specified time window. The results determine whether CertHead can authorize a model, renew its authorization or select a replacement.

The service checks authorization and the remaining privacy allowance for the input before every prediction. If authorization expires, the service withholds predictions until a model is authorized again. During a **shadow evaluation**, operators compare the predictions with observed outcomes while continuing to make decisions through the existing process.

<a id="would-28-review-slots-be-enough"></a>

## How likely is review demand to exceed capacity?

Certificate 9 bounds the expected fraction of cases flagged for human review. To plan staffing, a team may also need the probability that the number of review requests will exceed its capacity.

A synthetic batch of 100 parts illustrates the distinction. The team can inspect 28 parts per batch. A sensor measurement places 20 parts in the upper feature interval and 80 in the lower interval. The model decides independently whether to flag each part. The probability of review is 369/419 (88.07%) for a part in the upper interval and 50/419 (11.93%) for a part in the lower interval.

<div class="ch-compare" markdown="1">
<div markdown="1">

**27.16**

Expected reviews per 100 inputs

</div>
<div markdown="1">

**33.17%**

Probability of more than 28 requests

</div>
</div>

In this example, the mean number of reviews is below 28. Even so, a team with 28 slots would receive at least 29 requests in about one out of three batches with this mix of parts. With 33 slots, the probability of exceeding capacity falls to 2.86%. Estimating waiting times also requires information about when requests arrive and how long each review takes.

In the [interactive demo](https://mohitkumarrostock.github.io/CertHead/demo/), the **20 upper inputs and 28 slots** option under **Review demand** reproduces this example.

<a id="try-a-task"></a>

<a id="evaluation-of-classification-and-regression-models"></a>

## How do the examples illustrate model evaluation?

<div class="ch-lessons ch-tracks" markdown="1">
<div markdown="1">

**Binary classification**

<a id="when-should-a-case-go-to-review"></a>

### How does a workload limit affect model selection?

A binary classifier must meet a limit on the expected fraction of cases flagged for review. The tutorial uses synthetic bearing temperatures to show how this limit affects model qualification.

[Run the five-minute tutorial](tutorial.md)

</div>
<div markdown="1">

**Bounded regression**

<a id="when-should-a-model-be-renewed"></a>

<a id="how-is-a-power-prediction-evaluated"></a>

### How is prediction risk evaluated for a bounded target?

CertHead evaluates a regression model on labeled records with targets in a specified range. The example compares power estimates with known values in a synthetic dataset.

[Start with a synthetic task](quickstart.md) · [Open the notebooks](community.md)

</div>
</div>

The original prediction examples use **v2.1.0** in a separate virtual environment with Python 3.10 or later. The distribution is [certhead-ai](https://pypi.org/project/certhead-ai/2.1.0/) and the import name is `certhead`. The PyPI distribution named `certhead` is unrelated.

```sh
python -m pip install certhead-ai==2.1.0
python -m certhead verify
```

<a id="what-can-another-team-verify"></a>

## Which model decisions can an independent team reproduce?

The command `python -m certhead verify` reconstructs model selection and authorization decisions from published statistics. The [worked example](wind.md) covers five evaluations in a simulation using historical wind turbine measurements. In each period, the selected model met all nine requirements. During a nine-day interval between the expiry of one authorization and the next decision, the service withheld 36 predictions.

The output `"verified": true` confirms that the recorded decisions can be reproduced. The value `"deployable": false` indicates that the report cannot authorize predictions. Verification uses the statistics included in the package and consumes no additional privacy budget.

A [separate retrospective analysis](assurance.md) examined five additional safeguards. One safeguard required a probability of at most 5% that demand would exceed 45 reviews in a batch of 100 inputs. This limit had to hold for every possible mix of inputs. In all five periods, the [available evidence](evidence.md) was insufficient to establish that the model met this requirement. The analysis estimated review demand from recorded statistics. It did not measure queue lengths.

[Reproduce model selection decisions](reproduce.md) · [Inspect authorization decisions](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Check the method independently](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) · [Plan an application](participate.md)

[Evaluation kit](evaluation.md) · [Reported results](dashboard.md) · [Python API](api.md) · [Hugging Face](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Source code](https://github.com/MohitKumarRostock/CertHead) · [v2.1.0 software DOI](https://doi.org/10.5281/zenodo.25585259) · [Cite CertHead](citation.md)

[v2.1.0 PDF manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) · [v2.1.0 HTML manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.html)
