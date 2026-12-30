---
title: How to read a CertHead certificate
description: A first example explains what changes a privacy or risk decision, how to read the result and when further evidence is needed.
---

# How to read a CertHead certificate

CertHead evaluates privacy and risk together. Its certificate describes **one decision under stated conditions**. A model that performs well on a test set can still disclose information through a message. A service that keeps messages private can still make too many mistakes. CertHead asks whether the same decision meets both requirements.

## A first example

A service has to check a supporting record before it can answer a request. Two sites hold copies of the same information. The first site sometimes lacks the record. A rule decides when to ask the second site for help. CertHead calls that change to the usual way of answering an **intervention**.

Suppose that 80 requests arrive. The first site lacks ten records and the second also lacks ten. How many gaps could the second site fill?

| Which ten records are missing at the second site? | How many of the first site's gaps could it fill? |
| --- | --- |
| The same ten | None |
| Five of the same ten | Five |
| Ten different records | All ten |

This table counts opportunities to help. A service may have time for only a few calls. Some answers may arrive late or be wrong. The [software example](joint.md) includes those limits.

## What does the observer learn?

If a service asks for help only when a record is missing, a call reveals that the first site lacks the record. Even a message with no request text can disclose that fact.

One way to limit disclosure is to introduce chance into the decision. The service can sometimes call when the record is present and sometimes skip the call when it is missing. This can protect information, but it can also waste calls or miss a chance to help.

A **privacy factor** limits how much the chance of an observable event can change when one protected fact changes. Suppose that switching one fact changes the chance of a particular instruction from 10% to 15%. That event is 1.5 times as likely. To establish a factor of 1.5 for the whole rule, the same limit would have to hold for **every** observable event and every allowed change in either direction. One example cannot establish the guarantee.

## What can go wrong?

**Risk** is the average loss under the conditions being assessed. A loss assigns a consequence to an outcome. If an incorrect or missing answer counts as one failure and a correct answer counts as zero, the average loss is the failure probability. When the task is predicting a number, a common loss is the square of the prediction error. A large error then matters more than a small one.

**Cost** can include fees for help, time spent on review and the consequences of failure. The [cost illustration](intervention/cost.html) uses the cost of one failure as its unit. A saving of 0.01 units per 1,000 requests means one hundredth of the assigned cost of a failure across those 1,000 requests. The financial value depends on the organization.

## What should I look for in the result?

For the rule that requests help, the evidence may leave several explanations possible. In the example above, knowing how many records each site lacks leaves the overlap unknown. CertHead checks the possibilities that agree with the evidence.

| Result in the software | How to read it | A useful next question |
| --- | --- | --- |
| `supported` | The rule meets the privacy requirement and passes the risk and cost tests in every allowed case. | Can we show that these assumptions hold at our site? |
| `unresolved` | Privacy passes. Some possible explanations meet the performance requirements and others fail. | Can we measure how often both sites lack the same record? |
| `excluded` | Privacy fails, or no explanation fits the evidence and meets every performance requirement. | Which requirement fails, and would changing the rule or the information disclosed address it? |

**Verification** checks whether the calculation follows from the supplied evidence and requirements. It can confirm an exclusion. **Authorization** is a separate decision about whether a service may operate. The operator must also justify the evidence and the conditions of use.

## What if the task is to choose a prediction model?

For [private prediction](tutorial.md), a fixed part of a model converts an input into numbers called features. A smaller model uses them to make the prediction. The first part is the **encoder** and the second is the **prediction head**. The software checks [nine requirements](certificates.md) for the same head. A model qualifies only if it passes all nine.

The three outcomes above belong to the assessment of a rule for seeking help. The [guide to uncertainty](limitations.md) explains why a prediction assessment can also be inconclusive and what each result means.

## Where does the evidence come from?

- A **mathematical guarantee** follows from specified assumptions. It applies to the protected change and the observations named in the proof.
- A **statistical guarantee** states what could vary in repeated assessments and how often a bound can fail. The prediction example concerns random noise applied to fixed records.
- A **recorded result** describes what happened in a particular study. The [language-model illustration](joint.md#illustration-with-language-model-judgments) combines archived judgments with assumptions about a service.
- A **service study** requires evidence from the proposed setting. A [study plan](application.md) identifies the comparison, the permitted observations and who is responsible for the decision.

## Illustration with a language-model service

If both sites rely on the same model judgment, a second site may have the missing passage but share the same error. The [language-model example](language-models.md) uses recorded judgments to show why a rule can reduce expected cost under stated assumptions and still disclose too much. The example concerns the request for help. The privacy of generated text requires separate evidence.

[Try the interactive examples](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Install the software](quickstart.md) · [Find the relevant release](releases.md)
