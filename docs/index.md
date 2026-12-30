---
title: Joint privacy and risk certification for trustworthy AI
description: A mathematical framework for assessing privacy, prediction risk and operating costs, with a reproducible illustration using language-model judgments.
hide: [toc]
---

<a id="certhead-risk-and-privacy-certificates-for-trustworthy-ai"></a>

<div class="ch-hero ch-home" markdown="1">

<div class="ch-label">CertHead v2.2.0 &nbsp; / &nbsp; Python 3.10+</div>

<a id="how-much-can-an-ai-decision-reveal"></a>

# Joint privacy and risk certification for <span class="ch-name">trustworthy AI</span>

CertHead is a mathematical framework for determining whether a prediction model or a decision rule satisfies specified requirements for privacy, risk and cost.

<div class="ch-links" markdown="1">

[How to read a certificate](guide.md) [Language-model example](language-models.md)

</div>
</div>

An organization selecting an AI system needs to know how often it may make an error, what information its decisions may reveal and whether it can operate within the resources available. These questions are closely related.

Consider a service that refers a case to a human reviewer only when the model is uncertain. Review may prevent an error, but it requires staff time. A coordinator who sees the referral can also infer that the model was uncertain, even without access to the prediction.

A joint assessment determines whether **the same decision rule** satisfies all applicable requirements. A rule that minimizes prediction error may require more reviews than a team can complete. A rule that reduces the number of referrals may leave too many errors undetected.

In CertHead, **risk** is the expected loss associated with a decision. When an error incurs a loss of one and a correct decision a loss of zero, risk equals the probability of error. A **privacy guarantee** limits how much a change in protected information can affect the probability of an outcome visible to a specified observer. A **certificate** records the requirements, the supporting evidence and the conditions under which the conclusion holds.

<a id="what-makes-a-prediction-eligible-for-use"></a>
<a id="how-does-certhead-adapt-a-model-to-a-new-task"></a>
<a id="how-does-certhead-train-a-task-specific-model"></a>
<a id="what-do-the-nine-certificates-establish"></a>
<a id="two-decisions-a-certificate-can-support"></a>

<a id="which-decision-are-you-assessing"></a>

## Scope of certification

<div class="ch-lessons ch-tracks" markdown="1">
<div markdown="1">

**Prediction**

<a id="which-model-meets-the-requirements"></a>

<a id="can-a-model-meet-the-requirements"></a>

### Selection of a prediction model

CertHead compares candidate models with a reference model on the same evaluation records. A candidate qualifies only if it meets all nine requirements, including limits on prediction error, disclosure and expected review workload.

[First prediction](tutorial.md) · [Nine requirements explained](certificates.md) · [How privacy works](privacy.md)

</div>
<div markdown="1">

**Intervention**

<a id="when-does-a-second-procedure-help"></a>

<a id="when-should-a-service-ask-for-help"></a>

### Evaluation of an intervention

An intervention changes how a service handles a request. For example, a service may consult a second source when evidence is unavailable. CertHead assesses the risk, cost and disclosure associated with the rule for consulting that source.

[Intervention criteria](joint.md) · [Interactive examples](https://huggingface.co/spaces/MohitKumarRostock/CertHead)

</div>
</div>

<a id="intervention-under-uncertain-dependence"></a>

<a id="illustration-with-two-sources-of-evidence"></a>

<a id="why-two-sources-can-fail-together"></a>

## Incomplete evidence and uncertainty

The value of a second source depends on whether it supplies the records that the first source lacks. Suppose a service processes 80 requests, each requiring one record. Each source lacks ten records. If both lack the same ten, the second source can recover none of them. If they lack entirely different records, it can recover all ten.

The separate rates of missing records therefore leave the potential benefit undetermined. CertHead considers the patterns of missing records and errors consistent with the evidence. For a specified intervention, the assessment distinguishes three outcomes.

| Outcome | Interpretation |
| --- | --- |
| **Supported** | The rule satisfies the privacy requirement and meets the risk and cost requirements for every pattern consistent with the evidence. |
| **Unresolved** | The privacy requirement holds. The rule meets the risk and cost requirements for some patterns and fails for others. |
| **Excluded** | The rule fails the privacy requirement, or no pattern consistent with the evidence satisfies all risk and cost requirements. |

The [worked example](joint.md) shows how a measurement of the frequency of simultaneous missing records can resolve uncertainty about an intervention.

## Illustration with a language-model service

A language model assessed whether a passage supported a statement. The [study](language-models.md) uses 2,147 recorded judgments to examine a hypothetical service that can return a judgment only when it has the supporting passage. Both sites use the same judgment. A second site can supply a missing passage, but it cannot correct a model error shared by both sites.

The service processes requests in groups of five and may contact the second site for at most one request in each group. An observer sees which request the service selects or that it selects none. The protected fact is whether the first site has the passage for a particular request.

Under the assumed conditions, the rule satisfies all requirements for this observation. If the observer also learns which site supplied the answer, the same rule fails the privacy requirement. The cost and failure rates remain unchanged. **The scope of the observation alone can determine whether the rule qualifies.**

The smallest expected saving relative to using either site alone is about 0.008461 units per 1,000 requests, where one unit represents the cost of one failed request. At an additional fee of 0.089 units per 1,000 contacts with the second site, the evidence permits both savings and losses. A commercial assessment therefore requires local estimates of fees, delays and the cost of failure.

[Cost comparison](intervention/cost.html) · [Application assessment](application.md) · [Reproducible calculation](language-models.md#reproducible-assessment)

<a id="from-research-to-software"></a>
<a id="scientific-basis-of-the-risk-and-privacy-guarantees"></a>
<a id="when-may-a-model-issue-a-prediction"></a>

<a id="interpretation-of-a-guarantee"></a>

<a id="what-does-a-certificate-establish"></a>

## Guarantees and their scope

**Mathematical guarantee.** In the language-model illustration, the privacy result concerns the instruction to contact the second site for one group of requests. It does not cover generated text, repeated decisions or service logs.

**Statistical guarantee.** In the separate prediction assessment, the [seven performance bounds](foundations.md) hold simultaneously with probability at least 96% under the stated assumptions. The records remain fixed. The probability refers to the random noise used to protect them during screening and evaluation. Estimating performance on future cases requires additional evidence.

**Operational authorization.** Verification establishes that the result follows from the supplied inputs. The operator must establish that the assumptions describe the service and determine when the model may issue predictions. The [monitoring guide](operations.md) specifies the conditions for suspending and renewing authorization.

<a id="would-28-review-slots-be-enough"></a>
<a id="how-likely-is-review-demand-to-exceed-capacity"></a>

<a id="illustration-of-review-capacity"></a>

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

The [introductory guide](guide.md) explains how to interpret a certificate. The [assessment of a proposed use](application.md) identifies the evidence needed to [compare costs](intervention/cost.html) with those of the current procedure.

Reproducible studies cover [language-model judgments](joint.md#illustration-with-language-model-judgments) and [model selection from turbine measurements](wind.md). The [independent evaluation protocol](evaluate.md) and [study directory](participate.md) specify the materials for each assessment.

The [Python package](https://pypi.org/project/certhead-ai/2.2.0/) requires Python 3.10 or later and has no third-party runtime dependencies. The following commands install the package in a fresh virtual environment and display its version.

~~~sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
~~~

[First numerical prediction](quickstart.md) · [Releases and downloads](releases.md) · [Scientific evidence](evidence.md) · [Citation and reuse](citation.md) · [GitHub](https://github.com/MohitKumarRostock/CertHead)
