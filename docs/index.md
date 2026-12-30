---
title: Joint privacy and risk certification for trustworthy AI
description: CertHead assesses privacy, errors and cost for the same AI decision. A language-model study illustrates when a second source can help and what a call reveals.
hide: [toc]
---

<a id="certhead-risk-and-privacy-certificates-for-trustworthy-ai"></a>

<div class="ch-hero ch-home" markdown="1">

<div class="ch-label">CertHead v2.2.0 &nbsp; / &nbsp; Python 3.10+</div>

<a id="how-much-can-an-ai-decision-reveal"></a>

# Joint privacy and risk certification for <span class="ch-name">trustworthy AI</span>

CertHead assesses whether an AI system can meet its performance requirements while limiting what its decisions reveal. Each certificate identifies the evidence, assumptions and limits of the conclusion.

<div class="ch-links" markdown="1">

[How to read a certificate](guide.md) [Language-model example](language-models.md)

</div>
</div>

An AI service may reduce errors by asking for help. Even when the request text stays private, the call can reveal that the service lacks a record. An accurate prediction can also send more cases to reviewers than they can handle.

**Joint certification** asks whether the same model or decision rule meets the requirements for privacy and performance together. The assessment specifies what an observer can see, how errors affect the people using the service and which costs enter the comparison.

<a id="what-makes-a-prediction-eligible-for-use"></a>
<a id="how-does-certhead-adapt-a-model-to-a-new-task"></a>
<a id="how-does-certhead-train-a-task-specific-model"></a>
<a id="what-do-the-nine-certificates-establish"></a>
<a id="two-decisions-a-certificate-can-support"></a>

## Which decision are you assessing?

<div class="ch-lessons ch-tracks" markdown="1">
<div markdown="1">

**Prediction**

<a id="which-model-meets-the-requirements"></a>

### Can a model meet the requirements?

A model might flag a case for human review or estimate a quantity such as power output. CertHead checks how well the model performs, how much review it needs and what information it discloses.

[First prediction](tutorial.md) · [Nine requirements explained](certificates.md) · [How privacy works](privacy.md)

</div>
<div markdown="1">

**Intervention**

<a id="when-does-a-second-procedure-help"></a>

### When should a service ask for help?

A rule that changes how a service responds is called an intervention. CertHead checks a rule for contacting a second source. The answer depends on what that source can supply and what the call reveals.

[How a call changes risk](joint.md) · [Interactive examples](https://huggingface.co/spaces/MohitKumarRostock/CertHead)

</div>
</div>

<a id="intervention-under-uncertain-dependence"></a>

<a id="illustration-with-two-sources-of-evidence"></a>

## Why two sources can fail together

Consider 80 requests. Each of two sites lacks ten records. If the two lists of missing answers are identical, the second site cannot fill a single gap. If the lists do not overlap, it has all 10 answers the first site lacks. Knowing each site’s rate of missing records cannot distinguish these two situations.

In the [worked example](joint.md), the service can make at most one call for every five requests. The **instruction** identifies which request receives help or says that no call is made. A study can reach three conclusions.

| Decision | What it means in this example |
| --- | --- |
| **Supported** | The evidence limits how often both sites lack the answer. The rule meets the privacy, risk and cost requirements throughout the allowed range. |
| **Unresolved** | The evidence allows more overlap. The rule could pass or fail depending on how often the gaps coincide. |
| **Excluded** | The observer also learns which site supplied the answer. Under an allowed pattern of delays this can reveal the very fact the rule was meant to protect. |

A reviewer can verify the calculation in all three cases. A verified record can therefore explain why a rule failed.

## Illustration with a language-model service

A model judged whether a passage supported a statement. The service needed the passage before it could return the judgment. A second site could supply a missing passage. It could not correct an error in the judgment itself.

The [study of 2,147 recorded judgments](language-models.md) combines observed errors with assumptions about missing passages, delays and costs. When the observer sees only the call instruction, the rule meets all requirements under those assumptions. Revealing which site supplied the answer makes the same rule fail the privacy test.

**What is the call worth?** The smallest expected saving is about 0.008461 units per 1,000 requests. One unit is the cost assigned to one failure. An extra charge of 0.089 units per 1,000 calls removes the assurance of a saving. The result identifies a price worth investigating before a service team commits to a second source.

[Compare charges](intervention/cost.html) · [Assess a proposed use](application.md) · [Reproduce the study](language-models.md#reproducible-assessment)

The example concerns a decision to seek help. Claims about generated text or financial returns in a working service require separate evidence.

<a id="from-research-to-software"></a>
<a id="scientific-basis-of-the-risk-and-privacy-guarantees"></a>
<a id="when-may-a-model-issue-a-prediction"></a>

<a id="interpretation-of-a-guarantee"></a>

## What does a certificate establish?

**Privacy.** A mathematical guarantee names the information being protected and everything the observer can see. A guarantee about a single call instruction leaves answer text, repeated messages and service logs outside its scope.

**Performance.** For the separate prediction assessment, [seven performance bounds](foundations.md) hold together with probability at least 96% under the stated assumptions. The evaluation records stay fixed. The probability refers to the random noise added to protect those records during screening and evaluation. Accuracy on future requests requires separate evidence.

**Permission to operate.** An organization still has to check whether the system in use matches the assessment. The [monitoring guide](operations.md) explains when to withhold a prediction or repeat an assessment.

<a id="would-28-review-slots-be-enough"></a>
<a id="how-likely-is-review-demand-to-exceed-capacity"></a>

<a id="illustration-of-review-capacity"></a>

## Illustration of demand for human review

A team has 28 review slots for every 100 cases. In a [simulated study](assurance.md), the average demand is below capacity. Yet about one batch in three requires more reviews than the team can provide. The calculation assumes a fixed mix of two groups and independent random decisions.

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

## Where to begin

- [Read a certificate](guide.md) and follow one example without installing software.
- [Assess a proposed use](application.md) and [compare costs](intervention/cost.html) under different assumptions.
- [Explore recorded language-model judgments](joint.md#illustration-with-language-model-judgments) or [check a model selection decision](wind.md).
- [Review the evidence independently](evaluate.md) or [choose an earlier study](participate.md).

The [Python package](https://pypi.org/project/certhead-ai/2.2.0/) has no third-party runtime dependencies. These commands install and identify the current release in a fresh virtual environment.

~~~sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
~~~

[First numerical prediction](quickstart.md) · [Releases and downloads](releases.md) · [Scientific evidence](evidence.md) · [Citation and reuse](citation.md) · [GitHub](https://github.com/MohitKumarRostock/CertHead)
