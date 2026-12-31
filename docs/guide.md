---
title: How to read a CertHead certificate
description: A certificate states what the evidence establishes about a prediction model or decision rule, the privacy and risk requirements it meets and the limits of that conclusion.
---

# How to read a CertHead certificate

A prediction model may make few errors while revealing too much about its inputs. A second model may protect those inputs but make too many errors. In the [CertHead framework](foundations.md), **joint certification** requires the same model or decision rule to meet all the stated requirements.

A certificate identifies the rule under study and records what the evidence establishes under specified assumptions. The privacy guarantee depends on which information is protected and what an observer can see. The risk assessment depends on which cases the evidence covers and how errors are measured.

A **loss** assigns a numerical value to the consequence of an outcome. **Risk** is the expected loss. When an incorrect prediction incurs a loss of one and a correct prediction incurs zero, the risk is the probability of error. For a numerical prediction, the squared error gives greater weight to large errors.

<a id="what-if-the-task-is-to-choose-a-prediction-model"></a>

## Selection of a prediction model

The risk of a fitted model determines whether it meets a given error limit. A decision about further training also depends on how much better another model could perform. The difference between the fitted model’s risk and the lowest risk attainable within the permitted family is its **excess risk**.

In [private prediction](tutorial.md), a fixed **encoder** converts an input into numerical features. A **prediction head** uses those features to estimate an outcome. A study can compare different heads while keeping the encoder and privacy requirements fixed.

### Population and fixed records

A team trains a predictor and assesses it on 10,000 other cases. If the test set consists only of last month’s requests, a bound for that set describes last month’s performance. Extending the claim to a population requires evidence about how the team sampled the cases.

| Study design | Scope of the result | Source of uncertainty in the bounds |
|---|---|---|
| Population | The training and assessment records are independent draws from the same population. The bounds describe that population. | Sampling and noise added for privacy. |
| Fixed sample | A single set of noisy counts supports both fitting and assessment. The bounds cover the supplied records. | Noise in the released counts. |
| Fixed holdout | The predictor is fitted before the separate test records are read. The bounds cover those test records. | Noise in the assessment counts. |
| Fixed pool | A uniform sample drawn without replacement provides evidence about the entire specified pool, including records reserved for training. | The random partition and noise in the assessment counts. |

The [Python guide](api.md#population-and-fixed-pool-comparisons) identifies the function for each design. The choice of design determines which cases the bounds on risk and excess risk describe.

For example, a study may establish that the fitted head has risk at most 0.126 and that every head in the family has risk at least 0.120. These bounds allow an improvement of at most 0.006. They rule out a reduction of 0.010, yet leave open whether the fitted head meets a risk limit of 0.123.

### Scheduled prediction

The [scheduled procedure](api.md#scheduled-prediction) checks two privacy and seven performance requirements on a prespecified schedule. The same head must satisfy [all nine requirements](certificates.md) in one evaluation. An inconclusive requirement prevents qualification at that evaluation.

The [guide to uncertainty](limitations.md) explains what evidence could resolve an inconclusive prediction assessment and how this differs from uncertainty about a rule for obtaining additional evidence.

<a id="a-first-example"></a>

## Illustration of access to supporting records

The framework also applies to rules for obtaining additional evidence. For example, a document review service uses a language model to decide whether a passage supports a claim. Readers receive both the judgment and the passage so they can verify the answer. If the first site loses access to the passage, a second site may still hold a copy.

The rule for contacting the second site and using its response defines the **intervention**. Each request to that site is a **call**.

In a collection of 80 distinct passages, each site lacks ten. The number of passages that the second site can recover depends on how often both sites lack the same one.

| Passages missing at both sites | Passages the second site can supply out of the ten missing at the first |
| --- | --- |
| Ten | None |
| Five | Five |
| None | All ten |

These counts describe the maximum number of passages the service could recover. The [worked assessment](joint.md) also considers limits on the number of calls, delays in receiving a response and errors in the underlying answer.

<a id="what-does-the-observer-learn"></a>

## Information disclosed by a decision

A coordinator sees which requests the service directs to the second site. If the service calls only when the first site lacks a passage, the coordinator can infer that the passage is missing without seeing its contents.

A randomized rule can trigger a call even when the passage is available. These additional calls can limit what the coordinator infers, at the price of higher retrieval costs. The rule can also leave a missing passage unrecovered, which can increase the failure rate.

A **privacy factor** limits the ratio between the probabilities of an observable event before and after a specified change to protected information. For example, if the absence of one passage increases the probability of a particular instruction from 10% to 15%, that instruction is 1.5 times as likely. To establish a factor of 1.5 for the whole rule, the same limit would have to hold for **every** observable event and every allowed change in either direction. The comparison for a single instruction establishes only one of these inequalities.

<a id="what-can-go-wrong"></a>

## Risk and cost

In the document example, an incorrect judgment or a missing passage counts as one failure, even if both occur. A correct judgment with the passage counts as a success. A loss of one for failure and zero for success makes risk equal to the failure probability. Both sites store the same judgment, so recovering a passage can prevent a failure only when that judgment is correct.

**Cost** can include fees for retrieving a record, time spent on review and the consequences of failure. The [cost illustration](intervention/cost.html) uses the cost of one failure as its unit. A saving of 0.01 units per 1,000 requests means one hundredth of the assigned cost of a failure across those 1,000 requests. The [purchasing example](application.md#illustration-of-a-purchasing-decision) shows why a reduction in operating cost may still leave the buyer unable to recover a fixed integration charge.

<a id="what-should-i-look-for-in-the-result"></a>

## Interpretation of an intervention certificate

The separate counts of missing passages in the illustration allow several patterns of overlap. CertHead considers every pattern of missing passages and errors consistent with the evidence. For each pattern, the rule must meet the requirements across the full range of operating conditions under consideration.

| Result | Interpretation | Evidence to examine |
| --- | --- | --- |
| `supported` | The rule meets the privacy requirement and meets the risk and cost limits for every compatible pattern. | Evidence that the service satisfies the assumptions. |
| `unresolved` | The privacy requirement holds. Some compatible patterns satisfy all risk and cost requirements and others do not. | How often both sites lack the same passage. |
| `excluded` | The rule fails the privacy requirement or no compatible pattern meets all risk and cost requirements. | The failed requirement and the evidence explaining the failure. |

Inconsistent evidence yields no decision. **Verification** checks whether the calculation follows from the supplied evidence and requirements. An exclusion can therefore be a verified result. **Authorization** is a separate decision about whether a service may operate. The operator must also justify the evidence and the conditions of use.

<a id="where-does-the-evidence-come-from"></a>

## Types of evidence

- A **mathematical guarantee** follows from specified assumptions. A privacy proof, for example, specifies which inputs may differ and which observations the guarantee covers.
- A **statistical guarantee** states what could vary in repeated assessments and how often a bound can fail. For scheduled prediction, the probability concerns noise added during screening and evaluation with the records held fixed.
- A **recorded result** describes what happened in a particular study. The [language-model illustration](joint.md#illustration-with-language-model-judgments) combines archived judgments with assumptions about a service.
- A **service study** requires evidence from the proposed setting. A [study plan](application.md) identifies the comparison, the permitted observations and who is responsible for the decision.

## Illustration with a language-model service

In the [language-model study](language-models.md), the classifier made 121 errors on 2,147 archived pairs of passages and statements. The two sites store the same judgments, so a second copy of a passage cannot correct these errors. The study assumes particular rates of missing passages and late responses. Under the [illustrative prices and volume](application.md), a reduction in expected operating cost can still leave a buyer unable to recover the cost of integration.

## Examples with CertHead 2.2.0

The [Hugging Face Space](https://huggingface.co/spaces/MohitKumarRostock/CertHead) displays stored intervention results. The [2.2.0 intervention kit](evaluate.md) recomputes them. Both examples below use [version 2.2.0](quickstart.md#install-certhead). The earlier [2.1.0 prediction kit](evaluation.md) reproduces model selection in its own environment.

| Question | Example |
| --- | --- |
| Can a second site supply missing evidence at an acceptable cost while limiting disclosure? | The [intervention example](joint.md#reproducible-calculation) uses synthetic data. The [language-model study](language-models.md#reproducible-assessment) uses archived judgments and the same intervention kit. |
| Can a classifier detect enough faults within the inspection team's capacity? | The [prediction tutorial](tutorial.md) compares the fraction of faults detected with the fraction of all cases sent for review. |

The [release directory](releases.md) identifies the software and evidence needed to reproduce earlier studies.
