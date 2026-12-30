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

CertHead assesses whether a prediction model or decision rule meets its privacy, risk and cost requirements together. The open-source Python package records the evidence, the assumptions and the conclusion in a certificate.

<div class="ch-links" markdown="1">

[Language-model study](language-models.md) [Intervention assessment · 2.2.0](evaluate.md)

</div>
</div>

A document review service uses a language model to decide whether a passage supports a claim. For example, a report stating that 120 people completed a study supports the claim that more than 100 completed it. The service returns each judgment with the original passage so that readers can check the evidence.

The service stores the same judgment at two sites. If the first site loses access to the passage, the second may still have a copy. Retrieving that copy can prevent a missing answer. An error in the model’s judgment persists at both sites.

Each request to the second site incurs a charge. If the service contacted the second site only for missing passages, each contact would reveal that the first site lacked the passage. CertHead 2.2.0 assesses a rule that sometimes requests a passage even when it is available locally. The assessment measures the effect on disclosure, failures and expected cost.

[How to read a certificate](guide.md) · [Intervention results](intervention-results.md) · [Prediction study · 2.1.0](evaluation.md)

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

A **call** is a request to the second site. The rule specifies when to call and when to use the response. CertHead compares the rule with each site used alone and assesses what an observer can infer from the decision.

[Intervention criteria](joint.md) · [Interactive examples](https://huggingface.co/spaces/MohitKumarRostock/CertHead)

</div>
</div>

<a id="intervention-under-uncertain-dependence"></a>

<a id="illustration-with-two-sources-of-evidence"></a>

<a id="why-two-sources-can-fail-together"></a>

## Incomplete evidence and uncertainty

Separate absence rates cannot determine how often the second site has a passage that the first site lacks. The [introductory example](guide.md#a-first-example) shows how the answer can differ even when each site lacks the same number of records.

The [joint assessment](joint.md#joint-feasibility-under-incomplete-evidence) divides requests into two groups. In each group, a probability table describes which judgments are wrong and which passages each site lacks. Several pairs of tables may fit the evidence. A pair qualifies if it meets all five risk and cost requirements throughout the allowed ranges of group proportions, prices and delays. A separate privacy test covers the information visible to the specified observer.

| Decision | Meaning for valid inputs |
|---|---|
| **Supported** | Privacy holds and every compatible pair qualifies. |
| **Unresolved** | Privacy holds and some, but not all, compatible pairs qualify. |
| **Excluded** | Privacy fails or no compatible pair qualifies. |

An inconsistent case file gives no decision. A verified record can report any of the three decisions, including exclusion.

## Illustration with a language-model service

**Recorded judgments.** A quantized DeBERTa-v3-small classifier assessed 2,147 passage and statement pairs from the validation set of the Stanford Natural Language Inference corpus. A pair has high word overlap if the passage contains at least half of the distinct words in the statement. The classifier made 60 errors in 1,127 low-overlap pairs and 61 in 1,020 high-overlap pairs. The [study](language-models.md#recorded-judgments-and-errors) treats these two observed fractions as fixed error probabilities.

**Hypothetical service.** Each site lacks the passage with probability 12% in each group. Both lack it with probability at most 2%. At most 5% of calls arrive late overall. With up to one call per five requests, the [full assessment](joint.md#illustration-with-language-model-judgments) gives a minimum expected reduction of 6.887149 failures per 1,000 requests against the first site. The model assigns one cost unit to a failure. At the highest price, additional charges absorb 6.878688 units per 1,000 requests.

**Disclosure.** The observer sees which request triggers a call, if any. Changing the availability of one passage at the first site changes the probability of any such instruction by a factor of at most 17/8 in either direction. At the original prices the rule is supported. If the observer also learns which site supplied the result, the same costs and failure probabilities apply. The overall delay limit then permits disclosures that violate the privacy requirement, so the rule is excluded.

### Implications for a purchasing decision

The rule must save money against each site used alone. The smaller of the two minimum expected savings is **0.008461 cost units per 1,000 requests**. A supplier surcharge of 0.088 units per 1,000 calls preserves support. At 0.089, only some compatible distributions qualify and the result is unresolved.

At an illustrative $100 per failure, the original minimum operating saving is $846.11 for one million eligible requests. A one-time integration cost of $1,000 reduces the first-year minimum to **−$153.89**. At two million requests it rises to **+$692.23**, provided the service conditions remain unchanged. Evidence from the intended service is needed to estimate actual returns.

[Fee comparison](intervention/cost.html) · [Purchasing calculation](application.md#illustration-of-a-purchasing-decision) · [Volume and supplier terms](intervention/purchasing.html) · [Reproducible calculation](language-models.md#reproducible-assessment)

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

Reproducible studies cover [language-model judgments](joint.md#illustration-with-language-model-judgments) and [model selection from turbine measurements](wind.md). The [evaluation protocol](evaluate.md) and [study directory](participate.md) specify the materials for each assessment. The [intervention register](intervention-results.md) and the [prediction register](dashboard.md) distinguish project tests from independent reports. A successful software test establishes reproducibility under the tested conditions. A claim of commercial benefit requires evidence from the intended service.

The [Python package](https://pypi.org/project/certhead-ai/2.2.0/) requires Python 3.10 or later and has no third-party runtime dependencies. The following commands assume a fresh virtual environment. They install the package and display its version.

~~~sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
~~~

[First numerical prediction](quickstart.md) · [Releases and downloads](releases.md) · [Scientific evidence](evidence.md) · [Citation and reuse](citation.md) · [GitHub](https://github.com/MohitKumarRostock/CertHead)
