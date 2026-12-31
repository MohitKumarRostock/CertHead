---
title: Privacy, risk and cost in a language-model service
description: A document review example separates recorded classification errors from the estimated benefits, costs and privacy implications of retrieving a missing passage.
---

# Privacy, risk and cost in a language-model service

The [CertHead framework](foundations.md) assesses privacy and risk for the same decision rule. In this application, a service must decide when to retrieve evidence from a second source. The assessment also accounts for the cost of each request.

A research report states that 120 of the 150 people who enrolled completed a study. A reader wants to check the claim that everyone who enrolled finished. A language model should judge the claim unsupported. A document review service returns its judgment with the original passage so the reader can check the evidence.

The model evaluates each claim once. The service stores the judgment and passage at two sites. If the first site loses access to its copy, the second site may still have the passage. Retrieving that copy allows the service to return a correct judgment with its evidence. If the judgment is wrong, both sites hold the same error.

A request counts as **one failure** if the judgment is wrong, the passage is missing or both. A **call** asks the second site for its copy. Every call costs money and can reveal information about which passages the first site lacks.

The example combines recorded judgments with assumptions about a hypothetical service. Under those assumptions, the minimum expected reduction relative to the first site alone is **6.887 failures per 1,000 requests**. Additional operating charges absorb almost the entire benefit.

[Joint assessment](joint.md) · [Cost comparison](intervention/cost.html) · [Purchasing decision](application.md#illustration-of-a-purchasing-decision)

<a id="what-does-the-evidence-establish"></a>

## Recorded judgments and errors

A passage **entails** a statement if the information in the passage suffices to establish it. In the example, the report entails that more than 100 participants finished. It contradicts the claim that everyone finished. It gives no information about participants’ occupations. A claim about their occupations could therefore be true and still lack support in this passage.

The [study](research/12.26/CertHead-Phase-12.26.pdf#page=10) used a [DeBERTa-v3-small classifier](https://huggingface.co/Xenova/nli-deberta-v3-small/tree/6bc2a55c7c0f7e2bc68de60bb248e523e2612abb) with reduced numerical precision. The archived rule, N0, predicted entailment when the model assigned it a probability of at least 0.5. The reference labels counted both neutral and contradictory pairs as unsupported.

The researchers grouped passage and statement pairs by **word overlap**. A pair has high overlap when at least half of the distinct words in the statement also occur in the passage. The table shows errors divided by judgments, reconstructed from the [archived scores](https://github.com/MohitKumarRostock/CertHead/blob/c5c9cbdd162869eca9fb6e0b385e0c1605e429a7/research/12.26/CertHead-Phase-12.25-RC3.zip).

| Source and partition | Low overlap | High overlap | All pairs |
|---|---:|---:|---:|
| [SNLI](https://aclanthology.org/D15-1075/) validation | 60/1,127 (5.32%) | 61/1,020 (5.98%) | 121/2,147 (5.64%) |
| [SciTail](https://cdn.aaai.org/ojs/12022/12022-13-15550-1-2-20201228.pdf) training | 127/606 (20.96%) | 83/394 (21.07%) | 210/1,000 (21.00%) |

The main example uses selected validation pairs from the Stanford Natural Language Inference corpus (SNLI). The [selection procedure](https://github.com/MohitKumarRostock/CertHead/blob/c5c9cbdd162869eca9fb6e0b385e0c1605e429a7/research/12.26/ATTRIBUTION.txt) removed duplicate passages after normalizing the text within each source. The [model card](https://huggingface.co/cross-encoder/nli-deberta-v3-small#training-data) lists SNLI among the training datasets. Exposure to individual validation pairs remains unknown. The researchers divided the SciTail training pairs by overlap after the original assessment.

### Limits of retrieval

CertHead 2.2.0 treats each observed group error fraction as a fixed error probability. The proposed service requires a failure probability below 20%. With the SciTail fractions, both groups exceed 20% even if every passage is available. This excludes the rule for every mixture of those groups. With the SNLI fractions, the result also depends on which passages each site lacks.

The observations describe classification of supplied pairs. Assessing generated text, performance on future requests or the benefit of retrieving evidence in an operating service requires additional measurements.

<a id="a-decision-that-can-reveal-information"></a>

## Retrieval of evidence and disclosure of information

If the service called only for missing passages, a call would reveal that the first site lacked the passage. To limit disclosure, the first site randomizes its report of availability. For each request it reports the true status with probability 4/5 and the opposite status with probability 1/5, independently across requests.

The [selection rule](joint.md#decision-rule-for-consulting-a-second-source) uses five reports to choose at most one request for a call. With the other four reports fixed, a report of absence makes a call four times as likely as a report of availability. Both types of call incur a charge.

The service switches to the second site when the selected report indicates absence and the response arrives on time. Otherwise it retains the first site’s result. A call and a switch therefore have different consequences. A late call costs money even though the service keeps the original result. An incorrect report of absence can cause a switch away from the only site that has the passage.

### Information available to an observer

The privacy test compares what an observer could see in two batches that differ only in whether the first site has one requested passage. A **privacy factor** of *B* means that every observable event is at most *B* times as likely in either batch as in the other. This must hold for every such pair of batches.

The agreement permits a factor of at most 17/8 for one decision. The **instruction** identifies the selected request or records that no call occurs. The availability reports and the identity of the site ultimately used convey additional information.

| Information visible to the observer | Privacy factor | Requirement |
|---|---:|---|
| Instruction alone | 17/8 | Met |
| Instruction and all five reports | 4 | Failed |
| Instruction and identity of the site used | No finite bound | Failed |

For example, the chance of a report of absence rises from 1/5 to 4/5 when the passage becomes unavailable. An observer who sees that report can distinguish the two situations more readily than an observer who sees only the instruction.

The last row depends on the assumption that at most 5% of calls arrive late overall. Delays could prevent every switch in one rare type of batch while allowing a switch in a batch differing only in the availability of one passage. Seeing a switch would then rule out the first situation entirely. The [privacy analysis](joint.md#privacy-of-the-decision-to-contact-a-second-site) covers one decision. Passage text, logs, timing traces and repeated observations require separate analysis.

<a id="conditions-of-the-assessment"></a>

## Assumptions about the service

The archive supplies judgment errors. The remaining inputs describe the proposed service. In particular, the benefit of a second site depends on how often the two sites lack the *same* passage.

| Input | Assumption in the SNLI example |
|---|---|
| Availability | Within each group, each site lacks 12% of passages. Both sites lack the same passage in at most 2% of requests. |
| Mixture of requests | Between 25% and 75% of requests have high word overlap. The distribution of errors and missing passages within each group stays fixed as this share varies. Requests are independent given their groups. |
| Delivery | At most 5% of calls arrive late overall. The delays may affect the calls that would have prevented failures. |

The analysis also allows judgment errors and missing passages to occur together. In a group with error probability *e*, the probability of both a wrong judgment and an absence at either specified site must lie within 0.00025 of 0.12 × *e*. This allows a small departure from independence at each site.

Three events can occur on a request. The judgment can be wrong, the first site can lack the passage and the second site can lack it. The [joint assessment](joint.md#dependence-between-errors-and-missing-answers) allows every assignment of nonnegative probabilities to the eight combinations of these events that sums to one and meets the stated constraints.

## Reliability and operating cost

The service uses the randomized report to forecast whether the first site alone would fail. The forecast is 0 for a report of availability and 0.5 for a report of absence. The [squared prediction error](foundations.md#contribution-of-randomization-to-prediction-error) compares this forecast with the actual failure indicator, which equals 1 for failure and 0 for success. The language model’s separate entailment score measures support for the statement.

| Quantity assessed with the SNLI fractions | Maximum | Requirement |
|---|---:|---:|
| Mean squared error of the failure forecast | 0.133146 | At most 0.20 |
| Failure probability after the decision | 16.4462% | Below 20% |
| Failure probability among requests without a call | 16.1070% | Below 20% |

Each maximum covers the permitted distributions, group shares and delays. All three meet their limits. The last row describes requests for which the service never calls the second site. A late call still counts as a call.

### Failures prevented and failures caused by retrieval

The service makes **95.147526 calls in expectation per 1,000 requests**. At one distribution yielding the smallest improvement over the first site, 75% of requests have high word overlap. The following calculation shows how delays and incorrect reports reduce the benefit.

| Effect of switching sites | Expected failures per 1,000 requests |
|---|---:|
| Failures prevented if all calls arrive on time | +15.55398 |
| Failures caused by switching to a site without the passage | −3.90945 |
| Potential corrections lost to delays | −4.75738 |
| Minimum net reduction relative to the first site | **6.887149** |

One cost unit represents the assigned cost of a failure. The [price model](joint.md#requirements-for-certification) scales both site charges by a common multiplier from 0 to 1. At the highest price, the first site costs 0.01 units per request and the second costs 0.02 per call. The first-site charge is the same with and without the rule and cancels in that comparison.

| Additional cost relative to the first site | Basis | Units per 1,000 requests |
|---|---|---:|
| Operating the rule | 0.004 + 0.0005 per request | 4.500000 |
| Calling the second site | 0.02 + 0.005 per call | 2.378688 |
| Total additional cost | All eligible requests | 6.878688 |

The minimum expected saving against the first site is **0.008461 cost units per 1,000 requests**. Against the second site it is **1.516200** in the same units. Each comparison uses the same requests, prices and conditions for both procedures. The smaller saving limits how much the buyer can pay in additional fees. All calculations use exact fractions before rounding for display.

Capacity also matters. A [schedule requiring one call per block of ten](joint.md#why-the-schedule-changes-the-decision) raises expected calls to 100 per 1,000 requests. These additional calls follow reports of availability and cannot trigger a switch. They increase charges and the number of late calls permitted under the 5% limit. The minimum saving against the first site falls to −0.355474 units per 1,000 requests. The decision becomes **unresolved**.

### Relation to the earlier study

The [earlier study](research/12.26/CertHead-Phase-12.26.pdf#page=10) assumed that, within each group, a judgment error was independent of the pair of absences. Applying version 2.2.0 to the same recorded judgments shows how prices and assumptions about dependence affect the comparison.

| Conditions | Minimum saving against the first site in units per 1,000 requests |
|---|---:|
| Earlier prices and independence from the pair of absences | 1.182867 |
| Additional charges of 0.0005 per request and 0.005 per call, with the same independence assumption | 0.207129 |
| Same additional charges, with the dependence allowed in the current example | 0.008461 |

The smaller saving follows from the revised assumptions. The underlying classifications remain unchanged.

<a id="the-same-rule-under-different-conditions"></a>

## Effect of fees and disclosure on the certificate

CertHead tests privacy, the three reliability requirements and strict cost savings against each site. A distribution for each group must satisfy all performance requirements together across the permitted operating conditions. When privacy holds, the rule is **supported** if every compatible pair of distributions qualifies, **unresolved** if only some qualify and **excluded** if none qualify. A privacy violation also excludes the rule.

The table gives the smaller of the two minimum savings. The supplier charges a fee per 1,000 *calls*. The service measures savings per 1,000 *requests*.

| Observer sees | Extra fee per 1,000 calls | Minimum saving per 1,000 requests | Decision |
|---|---:|---:|---|
| Instruction | 0 | +0.008461 | Supported |
| Instruction | 0.088 | +0.000088 | Supported |
| Instruction | 0.089 | −0.000007 | Unresolved |
| Instruction and site used | 0 | +0.008461 | Excluded |

At 95.147526 expected calls per 1,000 requests, a fee of 0.089 adds about 0.008468 units per 1,000 requests. Some permitted distributions still yield a saving. Others fail the cost test. Disclosing the site used leaves costs unchanged but violates privacy. The [interactive comparison](intervention/cost.html) reproduces the fee calculation under **Language-model illustration**.

## Reproducible assessment

The [evaluation kit](evaluate.md) supplies the SNLI counts and service assumptions in [check_cost.py](https://github.com/MohitKumarRostock/CertHead/blob/c5c9cbdd162869eca9fb6e0b385e0c1605e429a7/evaluation/2.2.0/check_cost.py). The example runs in the extracted kit directory with [certhead-ai 2.2.0](https://pypi.org/project/certhead-ai/2.2.0/). It recomputes the four decisions from aggregate counts. A separate [archive check](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/check_commercial.py) recounts the errors from stored scores. Neither calculation runs the classifier.

~~~python
from fractions import Fraction
from certhead import joint
from check_cost import examples

_, case, terms = next(row for row in examples() if row[0] == "language")
for observer, fee in [
    ("instruction_only", "0"),
    ("instruction_only", "0.088"),
    ("instruction_only", "0.089"),
    ("instruction_and_supplier", "0"),
]:
    charge = Fraction(terms["per_call"]) + Fraction(fee) / 1000
    agreement = dict(terms, observer=observer, per_call=str(charge))
    record = joint.issue(case, agreement)
    receipt = joint.verify(case, agreement, record)
    saving = min(Fraction(record["minima"][key]["margin"])
                 for key in ("primary", "alternative"))
    print(observer, fee, f"{float(1000 * saving):+.6f}",
          receipt["status"], receipt["verified"])
~~~

<a id="evidence-for-an-investment-decision"></a>

## Evidence for a commercial decision

All four records verify, including the exclusion. Verification checks the calculation for the supplied inputs. An independent field study would still need to establish whether the proposed service satisfies the assumptions about errors, absences, delays and disclosure.

A [purchasing decision](application.md) also depends on eligible volume and fixed costs. In the example, one million eligible requests at $100 per failure yield a minimum expected operating saving of $846.11. A $1,000 integration charge brings the minimum first-year saving to −$153.89.

[Intervention results · 2.2.0](intervention-results.md) · [Mathematical foundations](foundations.md) · [Related studies](releases.md) · [Citations](citation.md)
