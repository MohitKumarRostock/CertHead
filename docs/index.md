---
title: Joint privacy and risk certification for trustworthy AI
description: CertHead assesses privacy, prediction risk and the cost of seeking assistance. Explore a reproducible decision and the evidence required for a service evaluation.
hide: [toc]
---

<a id="certhead-risk-and-privacy-certificates-for-trustworthy-ai"></a>

<div class="ch-hero ch-home" markdown="1">

<div class="ch-label">CertHead v2.2.0 &nbsp; / &nbsp; Python 3.10+</div>

# Joint privacy and risk certification for <span class="ch-name">trustworthy AI</span>

CertHead assesses whether an AI system can meet its performance requirements while limiting what a recipient learns about a protected input.

<div class="ch-links" markdown="1">

[Reproduce a decision](joint.md) [Evaluate an application](application.md)

</div>
</div>

A service can make accurate predictions yet reveal sensitive information through its actions. Asking another procedure for help, for example, can reveal that the primary procedure lacks an answer. A joint assessment considers the outcome and the disclosure for the same rule.

<a id="what-makes-a-prediction-eligible-for-use"></a>
<a id="how-does-certhead-adapt-a-model-to-a-new-task"></a>
<a id="how-does-certhead-train-a-task-specific-model"></a>
<a id="what-do-the-nine-certificates-establish"></a>

[Research and industry evaluation](evaluate.md) · [Interactive cost comparison](intervention/cost.html)

## Two decisions a certificate can support

<div class="ch-lessons ch-tracks" markdown="1">
<div markdown="1">

**Private prediction**

### Which model meets the requirements?

A fixed encoder converts an input into features. A prediction model uses these features to classify a case or estimate a bounded quantity. CertHead checks seven performance requirements and two privacy requirements for the same model.

[Nine requirements](certificates.md) · [Privacy mechanisms](privacy.md)

</div>
<div markdown="1">

**Private intervention**

### When does a second procedure help?

A service can request an alternative answer. CertHead checks whether a fixed rule reduces cost, controls failures and limits what an observer can infer, even when the available evidence does not determine how errors and absences coincide.

[Joint assessment](joint.md) · [Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead)

</div>
</div>

<a id="intervention-under-uncertain-dependence"></a>

## Illustration with two sources of evidence

Suppose each procedure lacks an answer on one request in eight. When both lack an answer on the same requests, the second procedure cannot fill those gaps. The frequency of simultaneous absence and the information disclosed to the recipient can each change the decision.

In this synthetic example, an instruction specifies which position to call or whether to skip the call. The first two assessments differ only in the largest permitted probability of simultaneous absence in each group. The third restores the original limit and reveals who supplied the answer.

| Limit | Recipient sees | What the evidence establishes |
| --- | --- | --- |
| 1/51 | Instruction | **Supported.** Every compatible distribution meets the risk and cost limits. The instruction meets the privacy requirement. |
| 1/48 | Instruction | **Unresolved.** Some distributions meet the limits and others fail. |
| 1/51 | Instruction and supplier | **Excluded.** A permitted delay pattern can reveal a protected difference, despite the favorable performance result. |

All three records verify. Verification confirms the calculation under the [specified assumptions](joint.md). Operational use requires separate authorization.

<a id="from-research-to-software"></a>
<a id="scientific-basis-of-the-risk-and-privacy-guarantees"></a>
<a id="when-may-a-model-issue-a-prediction"></a>

## Interpretation of a guarantee

**Mathematical guarantees.** A privacy claim specifies what can change in an input and everything a recipient observes. A bound for one randomized instruction cannot establish privacy for answer text, repeated messages or service logs.

**Statistical guarantees.** In the fixed-encoder assessment, the seven performance bounds hold simultaneously with probability at least 96% for the fixed evaluation records under the [stated assumptions](foundations.md). This probability concerns noise added to the screening and evaluation statistics. Future performance requires additional evidence.

**Operational evidence.** Verification of a recorded decision cannot determine whether a service still uses the assessed model, population, privacy mechanism or review process. The [monitoring guide](operations.md) describes the checks for continued use.

<a id="would-28-review-slots-be-enough"></a>
<a id="how-likely-is-review-demand-to-exceed-capacity"></a>

## Illustration of review capacity

A team has 28 review slots per batch of 100 cases. In a [synthetic example](assurance.md) with a fixed mix of two input groups and independently randomized decisions, the expected workload falls below capacity. Demand still exceeds capacity in about one batch in three.

<div class="ch-compare" markdown="1">
<div markdown="1">

**27.16**

Expected reviews per batch

</div>
<div markdown="1">

**33.17%**

Probability of more than 28 reviews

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

## Software and reproducible studies

The current [Python distribution](https://pypi.org/project/certhead-ai/2.2.0/) runs without third-party runtime dependencies. A fresh virtual environment keeps the installation separate from previous studies.

~~~sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
~~~

- [Installation and joint assessment](joint.md) reproduce the three decisions above.
- [Classification](tutorial.md) and [regression](quickstart.md) illustrate private prediction with synthetic data.
- [Selection and authorization](wind.md) reproduce five decisions from a historical simulation.
- [Language-model judgments](joint.md#illustration-with-language-model-judgments) illustrate the effect of assumptions about missing evidence.

[Releases and downloads](releases.md) · [Independent evaluation](participate.md) · [Scientific evidence](evidence.md) · [Citation and reuse](citation.md) · [GitHub](https://github.com/MohitKumarRostock/CertHead)
