---
title: Joint privacy and risk certification for trustworthy AI
description: CertHead is a mathematical framework for assessing privacy and risk together. It bounds prediction error and the improvement possible under stated constraints.
hide: [toc]
---

<a id="certhead-risk-and-privacy-certificates-for-trustworthy-ai"></a>

<div class="ch-hero ch-home" markdown="1">

<div class="ch-label">CertHead &nbsp; / &nbsp; Mathematical framework</div>

<a id="how-much-can-an-ai-decision-reveal"></a>

# Joint privacy and risk certification for <span class="ch-name">trustworthy AI</span>

CertHead is a mathematical framework for assessing whether the same model or decision rule meets specified privacy and risk requirements. For prediction, it also bounds how much an alternative model could reduce risk under the same constraints.

<div class="ch-links" markdown="1">

[Mathematical foundations](foundations.md) [How to read a certificate](guide.md)

</div>
</div>

## The CertHead framework

A model may predict accurately while revealing sensitive information about its input. A privacy mechanism can limit disclosure by randomizing the message sent to the recipient. That change can also affect the prediction. The relevant error is therefore the error **with the privacy mechanism in place**.

CertHead brings these questions together. A privacy guarantee limits what a specified observer can infer from a release. **Risk** is the expected loss associated with a prediction or decision. For example, if a wrong answer incurs a loss of one and a correct answer a loss of zero, risk is the probability of error.

A **certificate** records the procedure, the evidence, the assumptions and the conclusion. When the decision also affects cost or workload, the same procedure must meet those requirements as well.

## Mathematical contributions

Three papers by Mohit Kumar and Somayeh Kargaran develop the mathematical foundations of prediction in CertHead. They address complementary questions.

| Scientific question | Result |
|---|---|
| How well could any permitted model predict? | The [hierarchy of risk certificates](https://arxiv.org/abs/2611.33333v1) gives lower bounds on the least attainable risk when the input features are fixed and the rate at which predictions can change is limited. |
| Which information can a private predictor discard? | For a known distribution, the [theory of optimal private prediction](https://arxiv.org/abs/2612.17990v1) characterizes when a summary of the features preserves the smallest attainable mean squared error at a given privacy level. |
| How can a study learn from protected records? | The [paper on private task adaptation](https://arxiv.org/abs/2612.36569v1) uses statistics released under differential privacy to select a predictor. An independent assessment can bound its risk and the improvement still possible within a specified family. |

[Subsequent research on decisions under incomplete evidence](research-integrated.md) examines whether privacy, reliability and cost requirements can hold together. This question arises when the available data leave several possible explanations for the observed outcomes.

### What an improvement bound establishes

In an [illustrative calculation](foundations.md#how-much-improvement-remains-possible), the risk of the selected model is at most 0.126. Every model in the permitted family has risk at least 0.120. When both bounds hold, the reduction in risk cannot exceed **0.126 − 0.120 = 0.006**.

These bounds rule out an improvement of 0.010 within the family. They leave open whether the selected model already meets a risk limit of 0.123. The evidence can therefore settle a question about further training while leaving the model’s suitability for use unresolved.

<a id="what-makes-a-prediction-eligible-for-use"></a>
<a id="how-does-certhead-adapt-a-model-to-a-new-task"></a>
<a id="how-does-certhead-train-a-task-specific-model"></a>
<a id="what-do-the-nine-certificates-establish"></a>
<a id="two-decisions-a-certificate-can-support"></a>

<a id="which-decision-are-you-assessing"></a>

<a id="scope-of-certification"></a>

## Two forms of assessment

The open-source [Python package](api.md) implements several procedures. Two illustrate how the evidence and the decision determine the form of the certificate.

<div class="ch-lessons ch-tracks" markdown="1">
<div markdown="1">

**Prediction**

<a id="which-model-meets-the-requirements"></a>

<a id="can-a-model-meet-the-requirements"></a>

<a id="selection-of-a-prediction-model"></a>

### Scheduled prediction

At each scheduled evaluation, CertHead compares candidate models with a reference model on the same records. A single candidate must meet all nine requirements, including limits on error, disclosure and expected review workload.

Other [prediction studies](guide.md#selection-of-a-prediction-model) estimate how much a model could improve on a fixed set of records or in a population.

[First prediction](tutorial.md) · [Nine requirements explained](certificates.md) · [How privacy works](privacy.md)

</div>
<div markdown="1">

**Intervention**

<a id="when-does-a-second-procedure-help"></a>

<a id="when-should-a-service-ask-for-help"></a>

### Evaluation of an intervention

An intervention changes how a service handles a case. For example, a service may request additional evidence from a second source. CertHead assesses what that request reveals and compares the reliability and expected cost of the rule with those of each source used alone.

[Intervention criteria](joint.md) · [Interactive examples](https://huggingface.co/spaces/MohitKumarRostock/CertHead)

</div>
</div>

<a id="from-research-to-software"></a>
<a id="scientific-basis-of-the-risk-and-privacy-guarantees"></a>
<a id="when-may-a-model-issue-a-prediction"></a>

<a id="interpretation-of-a-guarantee"></a>

<a id="what-does-a-certificate-establish"></a>

## Guarantees and their scope

**Privacy.** The guarantee specifies the protected information and the observations it covers. Protecting an individual training record and protecting a message about a new input are [distinct requirements](privacy.md). Disclosing additional information can change the guarantee.

**Risk.** The [study design](api.md#population-and-fixed-pool-comparisons) determines which cases a bound covers. In the scheduled prediction study, the seven performance bounds hold together with probability at least 96% under the stated assumptions. The records are fixed. The probability concerns the noise added to protect them. Extending the conclusion to future cases requires additional evidence.

**Use in a service.** Verification checks that the conclusion follows from the supplied evidence. The [operating procedure](operations.md) determines when a qualifying model may issue predictions, when authorization expires and what evidence is needed for renewal.

## Illustration with a language-model service

A document review service uses a language model to judge whether a passage supports a claim. A report stating that 120 of 150 participants completed a study supports the claim that more than 100 finished. It contradicts the claim that everyone finished.

Readers need the original passage to check the judgment. Two sites store the same judgment. If the first site loses access to the passage, a **call** to the second may recover a copy. Recovery helps only if the judgment is correct. Every call costs money and can reveal which passage the first site lacks.

<a id="intervention-under-uncertain-dependence"></a>

<a id="illustration-with-two-sources-of-evidence"></a>

<a id="why-two-sources-can-fail-together"></a>

### Incomplete evidence and uncertainty

Separate absence rates cannot determine how often the second site has a passage that the first site lacks. The [introductory example](guide.md#a-first-example) shows how the answer can differ even when each site lacks the same number of records.

The [joint assessment](joint.md#joint-feasibility-under-incomplete-evidence) groups requests by the overlap in wording between the passage and the claim. In each group, a probability table describes which judgments are wrong and which passages each site lacks. Several pairs of tables may fit the evidence, one table for each group. A pair qualifies if it meets all five risk and cost requirements throughout the allowed ranges of group proportions, prices and delays. A separate privacy test covers the information visible to the specified observer.

| Decision | Meaning for valid inputs |
|---|---|
| **Supported** | Privacy holds and every compatible pair qualifies. |
| **Unresolved** | Privacy holds and some, but not all, compatible pairs qualify. |
| **Excluded** | Privacy fails or no compatible pair qualifies. |

An inconsistent case file gives no decision. A verified record can report any of the three decisions, including exclusion.

### Recorded results and service assumptions

**Recorded judgments.** A quantized DeBERTa-v3-small classifier assessed 2,147 passage and statement pairs from the validation set of the Stanford Natural Language Inference corpus. A pair has high word overlap if the passage contains at least half of the distinct words in the statement. The classifier made 60 errors in 1,127 low-overlap pairs and 61 in 1,020 high-overlap pairs. The [study](language-models.md#recorded-judgments-and-errors) treats these two observed fractions as fixed error probabilities.

**Hypothetical service.** Each site lacks the passage with probability 12% in each group. Both lack it with probability at most 2%. At most 5% of calls arrive late overall. With up to one call per five requests, the [full assessment](joint.md#illustration-with-language-model-judgments) gives a minimum expected reduction of 6.887149 failures per 1,000 requests against the first site. The model assigns one cost unit to a failure. At the highest price, additional charges absorb 6.878688 units per 1,000 requests.

**Disclosure.** The service sometimes requests a passage that is already available. The observer sees only which request triggers a call, if any. Changing the availability of one passage at the first site changes the probability of any such instruction by a factor of at most 17/8 in either direction. At the original prices the rule is supported. If the observer also learns which site supplied the result, the same costs and failure probabilities apply. The overall delay limit then permits disclosures that violate the privacy requirement, so the rule is excluded.

### Implications for a purchasing decision

The rule must save money against each site used alone. The smaller of the two minimum expected savings is **0.008461 cost units per 1,000 requests**. A supplier surcharge of 0.088 units per 1,000 calls preserves support. At 0.089, only some compatible distributions qualify and the result is unresolved.

At an illustrative $100 per failure, the original minimum operating saving is $846.11 for one million eligible requests. A one-time integration cost of $1,000 reduces the first-year minimum to **−$153.89**. At two million requests it rises to **+$692.23**, provided the service conditions remain unchanged. Evidence from the intended service is needed to estimate actual returns.

[Fee comparison](intervention/cost.html) · [Purchasing calculation](application.md#illustration-of-a-purchasing-decision) · [Volume and supplier terms](intervention/purchasing.html) · [Reproducible calculation](language-models.md#reproducible-assessment)

<a id="would-28-review-slots-be-enough"></a>
<a id="how-likely-is-review-demand-to-exceed-capacity"></a>

<a id="illustration-of-demand-for-human-review"></a>

## Illustration of review capacity

A limit on the expected number of referrals does not determine the probability that demand exceeds capacity. In a [simulation](assurance.md), a team can review 28 of every 100 cases. The model refers 27.16 cases on average. Even so, demand exceeds capacity in approximately one batch in three. The calculation assumes a specified mix of cases and independent referral decisions.

<div class="ch-compare" markdown="1">
<div markdown="1">

**27.16**

Average reviews per batch

</div>
<div markdown="1">

**33.17%**

Chance of more than 28 reviews

</div>
</div>

### Evidence from a wind power simulation

In a [simulation with historical turbine measurements](wind.md), a model met all nine requirements in each of five periods. The five evaluation sets contained 258,392 records in total. A [retrospective study](evidence.md#retrospective-assessment-of-model-selection) examined whether the model met performance requirements in each wind speed range and how often review demand could exceed capacity.

The prototype would have withheld predictions in all five periods. Of 15 assessments by wind speed range, six failed and nine were inconclusive. The evidence also left the probability of excess demand unresolved in each period. These additional criteria illustrate how a change in operating requirements can change the decision. They fall outside the nine standard checks.

<a id="earlier-research-and-illustrations"></a>
<a id="how-does-a-workload-limit-affect-model-selection"></a>
<a id="how-is-prediction-risk-evaluated-for-a-bounded-target"></a>
<a id="try-a-task"></a>
<a id="evaluation-of-classification-and-regression-models"></a>
<a id="when-should-a-case-go-to-review"></a>
<a id="when-should-a-model-be-renewed"></a>
<a id="how-is-a-power-prediction-evaluated"></a>
<a id="how-do-the-examples-illustrate-model-evaluation"></a>
<a id="what-can-another-team-verify"></a>
<a id="which-model-decisions-can-an-independent-team-reproduce"></a>

<a id="software-and-reproducible-studies"></a>

<a id="where-to-begin"></a>

## Software and supporting evidence

The [implementation guide](foundations.md#mathematical-results-and-their-implementation) relates the mathematical results to the calculations in CertHead 2.2.0. The [limits of certification](limitations.md) identify questions that require separate evidence.

Reproducible studies cover [language-model judgments](joint.md#illustration-with-language-model-judgments) and [model selection from turbine measurements](wind.md). The [evaluation protocol](evaluate.md) and [study directory](participate.md) specify the materials for each assessment. The [intervention register](intervention-results.md) and the [prediction register](dashboard.md) distinguish project tests from independent reports. A successful software test establishes reproducibility under the tested conditions. A claim of commercial benefit requires evidence from the intended service.

The [Python package](https://pypi.org/project/certhead-ai/2.2.0/) requires Python 3.10 or later and has no third-party runtime dependencies. The following commands assume a fresh virtual environment. They install the package and display its version.

~~~sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
~~~

[First numerical prediction](quickstart.md) · [Releases and downloads](releases.md) · [Scientific evidence](evidence.md) · [Citation and reuse](citation.md) · [GitHub](https://github.com/MohitKumarRostock/CertHead)
