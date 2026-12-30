---
title: Privacy, risk and cost in a language-model service
description: Archived language-model judgments illustrate when a second site can reduce failures, how much an additional call can cost and which disclosures invalidate the privacy guarantee.
---

# Privacy, risk and cost in a language-model service

A service checks whether a passage supports a statement. It can return its judgment only if it can also supply the passage. A second site stores the same judgment and may retain a copy of the passage when the first site loses access. Retrieving that copy can restore a correct answer. An error in the shared judgment persists at either site.

In the main example, the minimum expected reduction relative to the first site alone is **6.887 failures per 1,000 requests**. Operating charges absorb nearly all of that benefit. The error counts come from archived judgments. The reduction in failures and the saving depend on assumptions about a hypothetical service.

[Joint assessment](joint.md) · [Cost comparison](intervention/cost.html) · [Purchasing decision](application.md#illustration-of-a-purchasing-decision)

<a id="what-does-the-evidence-establish"></a>

## Recorded judgments and errors

A quantized [DeBERTa-v3-small classifier](https://huggingface.co/Xenova/nli-deberta-v3-small/tree/6bc2a55c7c0f7e2bc68de60bb248e523e2612abb) assessed whether a passage implied a statement. This relation is called **entailment**. The archived rule, N0, predicted entailment when the model assigned it a probability of at least one half. The reference was positive for entailment and negative for neutral or contradictory pairs. A passage can fail to support a true statement.

The [study](research/12.26/CertHead-Phase-12.26.pdf#page=10) used pairs from the Stanford Natural Language Inference corpus (SNLI) and SciTail. Word overlap is the fraction of distinct statement words that occur in the passage. Pairs with at least half of these words in common form the high-overlap group. The table gives errors divided by judgments, reconstructed from the [archived scores](https://github.com/MohitKumarRostock/CertHead/blob/c5c9cbdd162869eca9fb6e0b385e0c1605e429a7/research/12.26/CertHead-Phase-12.25-RC3.zip).

| Source and partition | Low overlap | High overlap | All pairs |
|---|---:|---:|---:|
| [SNLI](https://aclanthology.org/D15-1075/) validation | 60/1,127 (5.32%) | 61/1,020 (5.98%) | 121/2,147 (5.64%) |
| [SciTail](https://cdn.aaai.org/ojs/12022/12022-13-15550-1-2-20201228.pdf) training | 127/606 (20.96%) | 83/394 (21.07%) | 210/1,000 (21.00%) |

The main example uses the SNLI validation pairs. The [selection procedure](https://github.com/MohitKumarRostock/CertHead/blob/c5c9cbdd162869eca9fb6e0b385e0c1605e429a7/research/12.26/ATTRIBUTION.txt) excluded repeated premises after normalization within each source. The [model card](https://huggingface.co/cross-encoder/nli-deberta-v3-small#training-data) lists SNLI among the training datasets. Exposure to individual validation pairs remains unknown. The researchers grouped the SciTail training cases by overlap after the original assessment.

### Limits of retrieval

The calculations in CertHead 2.2.0 treat each group’s observed error fraction as its error probability. The service must keep the overall failure probability below 20%. With the SciTail fractions, even perfect access leaves more than 20% of judgments wrong in each group. The rule is therefore **excluded** for every group mixture. With the SNLI fractions, the outcome depends on which passages the sites lack and how the service uses the second site.

These results concern the classification of supplied pairs. Assessing the factual accuracy of generated text or performance on future requests requires separate evidence.

<a id="a-decision-that-can-reveal-information"></a>

## Retrieval of evidence and disclosure of information

The first site reports whether it lacks the passage for each of five requests. A positive report indicates absence. A negative report indicates availability. Each report is truthful with probability 4/5 and reversed with probability 1/5, independently across requests. The [selection rule](joint.md#decision-rule-for-consulting-a-second-source) uses the five reports to choose at most one request for contact with the second site. Each contact is a **call**.

For fixed reports on the other four requests, a positive report makes selection four times as likely as a negative report. Either type of call incurs a charge. The service switches sites only after a positive report and a timely response. A false positive can therefore replace an available passage with a missing one. A wrong judgment or a missing passage counts as one failure, even when both occur.

### Information available to an observer

The protected fact is whether the first site has the passage for one request. Two batches are neighbors if they differ only in this fact. A **privacy factor** of <i>B</i> means that the probability of each observable event in one batch is at most <i>B</i> times its probability in the other. The inequality must hold in both directions for every neighboring pair. The agreement sets a ceiling of 17/8 for a single decision. The table gives the exact factors for the specified observations.

| Information visible to the observer | Privacy factor | Requirement |
|---|---:|---|
| Selected request or instruction to make no call | 17/8 | Met |
| Instruction and all five reports | 4 | Failed |
| Instruction and identity of the site used | No finite bound | Failed |

The last result follows from the overall limit on late calls. Delays can concentrate on rare batches and prevent every switch in one batch while allowing a switch in a neighboring batch. An observer who learns the site used could then distinguish those batches on seeing a switch. The [privacy analysis](joint.md#privacy-of-the-decision-to-contact-a-second-site) covers neither repeated decisions nor disclosures through text, logs or timing traces.

<a id="conditions-of-the-assessment"></a>

## Assumptions about the service

- In each group, each site lacks a passage with probability 12%. Both sites lack it with probability at most 2%.
- For each site in each group, the joint probability of a judgment error and an absence differs from the product of their probabilities by at most 0.00025. The probability that the judgment is wrong and both sites lack the passage may take any value consistent with the stated bounds and nonnegative probabilities for all eight combinations of errors and absences.
- Requests are independent given their groups. The high-overlap share ranges from 25% to 75%. Each group retains the same distribution of errors and absences as this share varies.
- At most 5% of calls arrive late overall. The calculation allows delays to affect the calls that would have prevented failures.

## Reliability and operating cost

The service uses each report to predict failure at the first site. A negative report gives a forecast of 0 and a positive report gives 0.5. These forecasts concern the availability and correctness of the answer. The language model’s entailment score concerns the relation between the two texts.

| Quantity assessed with the SNLI fractions | Maximum | Requirement |
|---|---:|---:|
| Mean squared error of the failure forecast | 0.133146 | At most 0.20 |
| Failure probability after the decision | 16.4462% | Below 20% |
| Failure probability among requests without a call | 16.1070% | Below 20% |

The calculation maximizes each quantity over the permitted distributions, group shares and delays. The last test covers requests that receive no call. A call that arrives late still counts as a call.

### Failures prevented and failures caused by retrieval

The rule makes 95.147526 calls in expectation per 1,000 requests. At one distribution attaining the smallest improvement over the first site, 75% of requests have high overlap. If every response arrived on time, switches would prevent 15.55398 failures and cause 3.90945. Delays can prevent 4.75738 of the beneficial switches. The minimum expected reduction per 1,000 requests is therefore

**15.55398 − 3.90945 − 4.75738 ≈ 6.88715 failures.**

One cost unit represents the assigned cost of one failure. The [price model](joint.md#requirements-for-certification) scales site charges by a common multiplier between 0 and 1. At the highest price, the first site costs 0.01 units per request and the second costs 0.02 per use. The first-site charge cancels in the comparison with that site alone.

| Additional cost relative to the first site | Basis | Units per 1,000 requests |
|---|---|---:|
| Operating the rule | 0.004 + 0.0005 per request | 4.500000 |
| Calling the second site | 0.02 + 0.005 per call | 2.378688 |
| Total additional cost | All eligible requests | 6.878688 |

The minimum expected saving against the first site is **0.008461 cost units per 1,000 requests**. Against the second site it is **1.516200**. Each comparison uses the same requests, prices and operating conditions for both procedures before minimizing the difference. The comparison with the first site therefore determines how much the service can afford to pay in additional fees.

### Relation to the earlier study

The [earlier assessment](research/12.26/CertHead-Phase-12.26.pdf#page=10) assumed that, within each group, judgment errors were independent of the pair of absences. With that assumption and the earlier prices, version 2.2.0 gives a minimum saving of 1.182867 units per 1,000 requests against the first site. Adding 0.0005 per request and 0.005 per call reduces the saving to 0.207129. Allowing the dependence specified above reduces it to 0.008461. The recorded judgments are identical throughout.

<a id="the-same-rule-under-different-conditions"></a>

## Effect of fees and disclosure on the certificate

The assessment tests privacy, the three risk limits and strict cost savings against both sites. The table shows the smaller of the two minimum savings. Fees and savings use the same cost unit but have different denominators.

| Observer sees | Extra fee per 1,000 calls | Minimum saving per 1,000 requests | Decision |
|---|---:|---:|---|
| Instruction | 0 | +0.008461 | Supported |
| Instruction | 0.088 | +0.000088 | Supported |
| Instruction | 0.089 | −0.000007 | Unresolved |
| Instruction and site used | 0 | +0.008461 | Excluded |

An extra fee of 0.089 adds about 0.008468 units per 1,000 requests. Some permitted distributions still yield a saving while others fail the cost test. Disclosing the site used leaves costs unchanged but violates the privacy requirement. The [interactive comparison](intervention/cost.html) illustrates the fee calculation under **Language-model illustration**.

## Reproducible assessment

The [evaluation kit](evaluate.md) supplies the SNLI counts and service assumptions in [check_cost.py](https://github.com/MohitKumarRostock/CertHead/blob/c5c9cbdd162869eca9fb6e0b385e0c1605e429a7/evaluation/2.2.0/check_cost.py). This example runs in the extracted kit directory with [certhead-ai 2.2.0](https://pypi.org/project/certhead-ai/2.2.0/). It recomputes the four decisions from the aggregate counts without running the classifier.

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

All four records verify, including the excluded case. The decisions use exact fractions before rounding. Verification establishes that the calculation follows from its inputs. A [purchasing decision](application.md) also depends on eligible volume, fixed costs and evidence that local errors, absences, delays and disclosures satisfy the assumptions.

[Intervention results · 2.2.0](intervention-results.md) · [Mathematical foundations](foundations.md) · [Related studies](releases.md) · [Citations](citation.md)
