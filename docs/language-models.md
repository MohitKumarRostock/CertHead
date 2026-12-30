---
title: Privacy, risk and cost in a language-model service
description: An illustration with 2,147 recorded judgments shows how disclosing the source of an answer or changing a fee can affect the decision to retrieve evidence from a second site.
---

# Privacy, risk and cost in a language-model service

The following illustration separates two causes of failure in a language-model service. The model may incorrectly judge whether a passage supports a statement. Alternatively, the service may be unable to return a correct judgment because the required passage is unavailable.

Suppose a service stores the same judgment at two sites and requires the passage before returning it. The service can contact the second site to retrieve a passage missing at the first. Each such contact is a **call**. Changing sites cannot correct a mistaken judgment. The study assesses whether the benefit of recovering passages justifies the cost of the calls and whether an observer can infer which passages the first site lacks.

[How to read a certificate](guide.md) · [Compare costs](intervention/cost.html) · [Reproduce the calculation](#reproducible-assessment)

<a id="what-does-the-evidence-establish"></a>

## Recorded judgments and errors

The study used 2,147 passage and statement pairs from the validation set of the [Stanford Natural Language Inference corpus](https://aclanthology.org/D15-1075/) (SNLI). A quantized [DeBERTa-v3-small classifier](https://huggingface.co/Xenova/nli-deberta-v3-small/tree/6bc2a55c7c0f7e2bc68de60bb248e523e2612abb) judged whether the passage implied the statement. This binary task is called **entailment classification**. The reference answer was positive for entailment and negative for both contradiction and neutral cases.

The recorded decision rule, called **N0**, predicted entailment when the model assigned it a probability of at least one half. The study grouped the pairs by the fraction of distinct words in the statement that also occurred in the passage. Pairs with less than half of these words in common formed the low-overlap group. The remaining pairs formed the high-overlap group.

| Recorded observations | Low overlap | High overlap |
| --- | ---: | ---: |
| Judgments | 1,127 | 1,020 |
| Errors against the reference answers | 60 | 61 |
| Observed error rate | 5.32% | 5.98% |

The [archived study](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/ATTRIBUTION.txt) documents the model, case selection and procedure for reconstructing these counts from recorded scores. The calculation uses 60/1,127 and 61/1,020 as fixed error probabilities. The judgments provide no estimate of the quality of generated text or of performance on future requests. The frequency of missing records, the delays and the charges are **assumptions about a hypothetical service**.

<a id="a-decision-that-can-reveal-information"></a>

## Retrieval of evidence and disclosure of information

The service handles five requests together. It may contact the second site for at most one of the five. For each request, the first site signals whether it lacks the record. Each signal correctly reports availability with probability 4/5 and reverses the report with probability 1/5. These choices are independent. The service uses the signals to choose whether to call and which request to select. Even a request whose signal reports an available record can receive a call.

The service switches to the second site only if the response arrives on time and the signal indicated that the first site lacked the record. An incorrect signal can therefore cause the service to replace an available answer with a missing one. A wrong or missing answer counts as a failure.

The protected fact is whether the first site has the record for one request. The service uses the five signals internally. The observer sees only the instruction identifying the selected request or indicating that no call occurs. For two batches that differ only in the protected fact, the probability of any observable event in either batch is at most 17/8 times its probability in the other. This [privacy factor of 2.125](joint.md#privacy-of-the-decision-to-contact-a-second-site) applies to one instruction. An observer who also sees the signals would have a privacy factor of 4.

If the observer sees the instruction and learns which site the service used, the result also depends on delays. The limit on the overall fraction of late calls allows delays to be concentrated on a rare type of batch. A switch to the second site can then be possible in one batch and impossible in the other. [No finite privacy factor](privacy.md#disclosure-when-a-service-consults-a-second-source) covers that observation under the stated assumptions. The guarantee for the instruction alone excludes answer text, logs, timing traces and repeated decisions.

<a id="conditions-of-the-assessment"></a>

## Assumptions about the service

- Each site lacks a record with probability 12% in each group. The probability that both lack the same record is at most 2% in each group.
- In each group and at each site, the probability of an error and a missing record together may differ from the product of their individual probabilities by at most 0.00025. This allows limited dependence between the two events.
- Requests are independent given their groups. The share of requests with high word overlap can range from 25% to 75%. At most 5% of calls may arrive late overall.
- The mean squared error in predicting failure at the first site must be at most 0.20. The failure probability after the decision must be below 20% overall and separately among requests without a call.
- One unit represents the assigned cost of one failure. The [cost model](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) assigns costs to failures and to using each site. The study includes additional charges of 0.0005 units per request and 0.005 units per call. The fees in the table are **in addition** to those charges.

<a id="the-same-rule-under-different-conditions"></a>

## Effect of fees and disclosure on the certificate

The rule must satisfy the privacy and risk requirements and cost less on average than **each site used alone**. The table reports the smallest expected saving across both comparisons and all conditions consistent with the evidence. The fee applies to calls to the second site. The saving is averaged over all requests, including those for which the service makes no call.

| Information visible to the observer | Extra fee per 1,000 calls | Minimum saving per 1,000 requests | Decision |
| --- | ---: | ---: | --- |
| Call instruction | 0 | +0.008461 | Supported |
| Call instruction | 0.088 | +0.000088 | Supported |
| Call instruction | 0.089 | −0.000007 | Unresolved |
| Call instruction and source of the answer | 0 | +0.008461 | Excluded |

**Cost of retrieval.** The service makes about 95.15 calls per 1,000 requests on average. A fee of 0.089 units per 1,000 calls adds about 0.008468 units per 1,000 requests. This exceeds the initial minimum saving. Some allowed conditions still yield savings, while others do not. The software compares exact fractions before rounding the figures for display.

**Disclosure of the source.** The first and last rows have identical costs and failure probabilities. The last row excludes the rule because the additional information about the source violates the privacy requirement.

The [interactive comparison](intervention/cost.html) allows readers to vary the charges. Selecting **Language-model illustration** and moving the fee per 1,000 calls from 0.088 to 0.089 reproduces the change in the cost conclusion. The full calculation below also checks privacy and risk.

## Reproducible assessment

The [evaluation kit](evaluate.md) includes the group counts and service assumptions in [check_cost.py](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/check_cost.py). The following Python example runs from the extracted kit directory with `certhead-ai==2.2.0` installed. It requires neither the original passages nor a live language model.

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

All four calculations verify. The results identify what follows from the supplied evidence. Verification cannot establish whether the assumptions hold in a particular service.

<a id="evidence-for-an-investment-decision"></a>

## Evidence for a commercial decision

A service team can compare the proposed rule with its existing process while operators retain control. The study would measure how often both sites lack the same record and how often the second site responds in time. It would also document which actions each recipient can observe. Staff time, access fees and the consequences of a failure determine whether the saving matters in local currency.

The small positive result in the first row warrants particular caution. The demonstration establishes neither a financial return nor the privacy of generated text. A claim about a deployed service requires a [study of that service](application.md), including a plan for uncertainty and a decision by the responsible operator.

[Mathematical foundations](foundations.md) · [How the rule works](joint.md) · [Related studies](releases.md) · [Citations](citation.md)
