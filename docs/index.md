---
title: Joint privacy and risk certification for trustworthy AI
description: CertHead assesses privacy, prediction risk and cost for the same decision. A language-model study shows when a second source of evidence justifies its cost.
hide: [toc]
---

<a id="certhead-risk-and-privacy-certificates-for-trustworthy-ai"></a>

<div class="ch-hero ch-home" markdown="1">

<div class="ch-label">CertHead v2.2.0 &nbsp; / &nbsp; Python 3.10+</div>

<a id="how-much-can-an-ai-decision-reveal"></a>

# Joint privacy and risk certification for <span class="ch-name">trustworthy AI</span>

CertHead is a mathematical framework and an open-source Python package for assessing privacy, risk and cost together for the same AI decision.

<div class="ch-links" markdown="1">

[How to read a certificate](guide.md) [Language-model study](language-models.md)

</div>
</div>

An AI system may achieve high predictive accuracy while disclosing sensitive information, exceeding the available capacity for human review or incurring costs that outweigh the benefits of its predictions. Assessing the suitability of the system therefore requires a joint analysis of privacy, prediction risk and operating costs.

For example, a service may refer a case to a reviewer only when the model is uncertain. Review can prevent an error, but it requires staff time. A coordinator who sees the referral can also infer that the model was uncertain, even without access to the prediction.

CertHead supports the selection of prediction models and the assessment of rules for obtaining additional evidence. Each assessment asks whether **the same model or rule meets all applicable requirements**.

A **certificate** records the requirements, the evidence and the conditions under which the conclusion holds. A separate calculation checks that conclusion against the inputs. Researchers can examine the mathematical basis of a result. Service operators can identify which disclosure, cost or measurement would change a decision before committing to a new procedure.

[Scientific foundations](foundations.md) · [Assessment of a proposed use](application.md) · [Installation and first prediction](quickstart.md#install-certhead)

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

Knowing how often each source fails leaves the benefit undetermined. The same problem arises when the data allow one pattern of errors and missing records to meet the risk limit and a different pattern to meet the cost limit. CertHead determines whether **the same pattern meets both limits** by considering all distributions consistent with the evidence. It also checks the privacy requirement for the information available to the observer.

| Outcome | Interpretation |
| --- | --- |
| **Supported** | The rule satisfies the privacy requirement and meets the risk and cost requirements for every pattern consistent with the evidence. |
| **Unresolved** | The privacy requirement holds. The rule meets the risk and cost requirements for some patterns and fails for others. |
| **Excluded** | The rule fails the privacy requirement, or no pattern consistent with the evidence satisfies all risk and cost requirements. |

The [worked example](joint.md) shows how measuring the frequency of simultaneous absences can resolve uncertainty about an intervention. The [mathematical analysis](foundations.md#dependence-between-failures-at-two-sources) explains how the verifier checks a reported bound without repeating the optimization.

## Illustration with a language-model service

A language model, DeBERTa-v3-small, judged whether a passage supported a statement. The [study](language-models.md) uses 2,147 of these recorded judgments. In the hypothetical service, the same judgment is stored at two sites. A second site can supply a missing passage, but it cannot correct an error in the shared judgment. The study specifies assumptions about missing passages, response times and prices.

For each batch of five requests, the service can contact the second site for at most one request. It uses randomized reports of passage availability to decide which request to select, if any. The protected fact is whether the first site has the passage for one request.

**What the observer sees can change the decision.** If the observer sees only the selection instruction, the rule meets all requirements at the original prices. If the observer also learns which site supplied the answer, the rule fails the privacy requirement under the assumed limits on delays. The failure rates and costs are identical in these two comparisons.

### Implications for a purchasing decision

At the original prices, the smallest expected saving relative to either site alone is about 0.008461 times the cost of a failure per 1,000 requests. At an additional fee of 0.089 such units per 1,000 calls, the evidence allows both savings and losses.

For one million eligible requests and an assumed cost of $100 per failure, the original minimum saving amounts to about **$846**. An additional fixed cost of $1,000 would exceed that amount. A buyer who requires a positive minimum saving could therefore decline the offer even though the rule qualifies at the original prices. The figures illustrate a purchasing criterion. Actual returns require data from the intended service.

[Cost comparison](intervention/cost.html) · [Purchasing calculation](application.md#illustration-of-a-purchasing-decision) · [Reproducible calculation](language-models.md#reproducible-assessment)

<a id="from-research-to-software"></a>
<a id="scientific-basis-of-the-risk-and-privacy-guarantees"></a>
<a id="when-may-a-model-issue-a-prediction"></a>

<a id="interpretation-of-a-guarantee"></a>

<a id="what-does-a-certificate-establish"></a>

## Guarantees and their scope

**Mathematical guarantee.** A privacy bound limits how much a change in protected information can alter the probability of an event visible to the observer. In the language-model illustration, the privacy result concerns the instruction to contact the second site for one group of requests. It does not cover generated text, repeated decisions or service logs.

**Statistical guarantee.** Risk is the expected loss associated with a decision. If a failure incurs a loss of one and a success a loss of zero, risk equals the probability of failure. In the separate assessment of scheduled predictions, the [seven performance bounds](foundations.md) hold simultaneously with probability at least 96% under the stated assumptions. The records remain fixed. The probability refers to the random noise used to protect them during screening and evaluation. Estimating performance on future cases requires additional evidence.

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

The [introductory guide](guide.md) explains how to interpret a certificate. The [assessment of a proposed use](application.md) identifies the evidence needed to [compare costs](intervention/cost.html) with those of the current procedure.

Reproducible studies cover [language-model judgments](joint.md#illustration-with-language-model-judgments) and [model selection from turbine measurements](wind.md). The [evaluation protocol](evaluate.md) and [study directory](participate.md) specify the materials for each assessment. The [results register](dashboard.md) distinguishes project tests from independent reports. A successful software test establishes reproducibility under the tested conditions. A claim of commercial benefit requires evidence from the intended service.

The [Python package](https://pypi.org/project/certhead-ai/2.2.0/) requires Python 3.10 or later and has no third-party runtime dependencies. The following commands install the package in a fresh virtual environment and display its version.

~~~sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
~~~

[First numerical prediction](quickstart.md) · [Releases and downloads](releases.md) · [Scientific evidence](evidence.md) · [Citation and reuse](citation.md) · [GitHub](https://github.com/MohitKumarRostock/CertHead)
