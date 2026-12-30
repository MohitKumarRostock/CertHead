---
title: How to read a CertHead certificate
description: An example with two sources of evidence illustrates how to interpret a certificate for privacy, risk and cost.
---

# How to read a CertHead certificate

A CertHead certificate describes a specific prediction model or decision rule. It identifies the requirements that apply, the evidence used to assess them and the assumptions on which the result depends. The same rule can qualify in one setting and fail in another if the information available to an observer changes.

When a second site may have a missing record, the benefit of a call depends on which records the two sites lack in common.

<a id="a-first-example"></a>

## Illustration of access to supporting records

Suppose a service must check a record before returning an answer. The service normally relies on a single site. A proposed change would allow it to request the record from a second site. We refer to this change in the procedure as an **intervention** and to each request sent to the second site as a **call**.

Of 80 records needed to answer 80 requests, each site lacks ten. The value of access to the second site depends on which records it holds.

| Records missing at both sites | Records the second site can supply out of the ten missing at the first |
| --- | --- |
| Ten | None |
| Five | Five |
| None | All ten |

These counts describe the maximum number of records the service could recover. The [worked assessment](joint.md) also considers limits on the number of calls, delays in receiving a response and errors in the underlying answer.

<a id="what-does-the-observer-learn"></a>

## Information disclosed by a decision

Suppose a coordinator sees which requests the service directs to the second site. If the service makes a call only when the first site lacks a record, the coordinator can infer that the record is missing without seeing its contents.

A randomized rule can sometimes direct a request to the second site even when the first site has the record. It can also leave some requests unanswered when the record is missing. The first possibility increases the cost of retrieval. The second can increase the risk of failure.

A **privacy factor** limits the ratio between the probabilities of an observable event before and after a specified change to protected information. Suppose that the absence of one record increases the probability of a particular instruction from 10% to 15%. That event is 1.5 times as likely. To establish a factor of 1.5 for the whole rule, the same limit would have to hold for **every** observable event and every allowed change in either direction. The comparison for a single instruction establishes only one of these inequalities.

<a id="what-can-go-wrong"></a>

## Risk and cost

A **loss** assigns a numerical value to the consequence of each outcome. **Risk** is the expected loss under the conditions of the assessment. If an incorrect or missing answer counts as one failure and a correct answer counts as zero, the average loss is the failure probability. When the task is predicting a number, a common loss is the square of the prediction error. A large error then matters more than a small one.

**Cost** can include fees for retrieving a record, time spent on review and the consequences of failure. The [cost illustration](intervention/cost.html) uses the cost of one failure as its unit. A saving of 0.01 units per 1,000 requests means one hundredth of the assigned cost of a failure across those 1,000 requests. The [purchasing example](application.md#illustration-of-a-purchasing-decision) shows why a reduction in operating cost may still leave the buyer unable to recover a fixed integration charge.

<a id="what-should-i-look-for-in-the-result"></a>

## Interpretation of an intervention certificate

The separate counts of missing records in the illustration allow several patterns of overlap. CertHead considers every pattern of missing records and errors consistent with the evidence. For each pattern, the rule must meet the requirements across the full range of operating conditions under consideration.

| Result | Interpretation | Evidence to examine |
| --- | --- | --- |
| `supported` | The rule meets the privacy requirement and meets the risk and cost limits for every compatible pattern. | Evidence that the service satisfies the assumptions. |
| `unresolved` | The privacy requirement holds. Some compatible patterns satisfy all risk and cost requirements and others do not. | The frequency with which both sites lack the same record. |
| `excluded` | The rule fails the privacy requirement or no compatible pattern meets all risk and cost requirements. | The failed requirement and the evidence explaining the failure. |

**Verification** checks whether the calculation follows from the supplied evidence and requirements. An exclusion can therefore be a verified result. **Authorization** is a separate decision about whether a service may operate. The operator must also justify the evidence and the conditions of use.

<a id="what-if-the-task-is-to-choose-a-prediction-model"></a>

## Selection of a prediction model

For [private prediction](tutorial.md), a fixed part of a model converts an input into numbers called features. A smaller model uses them to make the prediction. The first part is the **encoder** and the second is the **prediction head**. The software checks [nine requirements](certificates.md) for the same head. A model qualifies only if it passes all nine.

The three outcomes in the table apply to an intervention. The [guide to uncertainty](limitations.md) explains why a prediction assessment can also be inconclusive and what each result means.

<a id="where-does-the-evidence-come-from"></a>

## Types of evidence

- A **mathematical guarantee** follows from specified assumptions. It applies to the protected change and the observations named in the proof.
- A **statistical guarantee** states what could vary in repeated assessments and how often a bound can fail. The prediction example concerns random noise applied to fixed records.
- A **recorded result** describes what happened in a particular study. The [language-model illustration](joint.md#illustration-with-language-model-judgments) combines archived judgments with assumptions about a service.
- A **service study** requires evidence from the proposed setting. A [study plan](application.md) identifies the comparison, the permitted observations and who is responsible for the decision.

## Illustration with a language-model service

A language model judges whether a passage implies a statement. A second site may supply a missing passage. Both sites use the same judgment, so an error persists at either site. The [language-model study](language-models.md) separates recorded judgments from assumptions about access, delays and prices. The [purchasing calculation](application.md) shows why a rule can reduce expected operating cost yet fail to recover a fixed installation cost.

## Examples with CertHead 2.2.0

The [Hugging Face Space](https://huggingface.co/spaces/MohitKumarRostock/CertHead) displays stored intervention results. The [2.2.0 intervention kit](evaluate.md) recomputes them. Both examples below use [version 2.2.0](quickstart.md#install-certhead). The earlier [2.1.0 prediction kit](evaluation.md) reproduces model selection in its own environment.

| Question | Example |
| --- | --- |
| Can a second site supply missing evidence at an acceptable cost while limiting disclosure? | The [intervention example](joint.md#reproducible-calculation) uses synthetic data. The [language-model study](language-models.md#reproducible-assessment) uses archived judgments and the same intervention kit. |
| Can a classifier detect enough faults within the inspection team's capacity? | The [prediction tutorial](tutorial.md) compares the fraction of faults detected with the fraction of all cases sent for review. |

The [release directory](releases.md) identifies the software and evidence needed to reproduce earlier studies.
