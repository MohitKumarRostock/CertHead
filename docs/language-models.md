---
title: Privacy, risk and cost in a language-model service
description: An illustration with 2,147 recorded judgments shows how disclosing the source of an answer or changing a fee can affect a decision to request help.
---

# Privacy, risk and cost in a language-model service

**An illustration of joint privacy and risk certification for trustworthy AI**

A language model judges whether a passage supports a statement. Suppose that a service must have the supporting record before it can return that judgment. When the record is missing, a second site may have a copy. Is it worth asking for help, and what could someone learn from the call?

Both sites use the same judgment. A call can restore access to a record. If the model misread the passage, switching sites cannot correct the error. This distinction matters when deciding whether a service needs better access to evidence or a more accurate model.

[How to read a certificate](guide.md) · [Compare costs](intervention/cost.html) · [Reproduce the calculation](#reproducible-assessment)

## What does the evidence establish?

The study used 2,147 recorded judgments on the [Stanford Natural Language Inference corpus](https://aclanthology.org/D15-1075/). Two groups differed in how many words the passage and statement shared.

| Recorded observations | First group | Second group |
| --- | ---: | ---: |
| Judgments | 1,127 | 1,020 |
| Errors against the reference answers | 60 | 61 |
| Observed error rate | 5.32% | 5.98% |

The calculation uses the two fractions, 60/1,127 and 61/1,020, as fixed error probabilities. It does not estimate the error rate on a future stream of requests. The frequency of missing records, the delays and the charges are **assumptions about a hypothetical service**.

## A decision that can reveal information

The service handles five requests together. It can ask the second site about one request or make no call. For each request, the first site signals whether it lacks the record. Each signal reports the truth with probability 4/5 and the opposite with probability 1/5. These choices are independent. The service uses the signals to choose whether to call and which request to select. Even a request whose signal reports an available record can receive a call.

The service switches to the second site only if the call arrives on time and the signal reported a gap. A misleading signal can therefore cause the service to give up an available answer. A wrong or missing answer counts as a failure.

The protected fact is whether the first site has the record for one request. An observer sees which request receives a call or that no call occurs. If two batches differ only in the protected fact, the probability of any visible event in either batch is at most 17/8 times its probability in the other. The **privacy factor** is therefore 2.125 for this observation. The guarantee concerns one decision about the five requests.

If the observer also learns which site supplied the answer, a permitted pattern of delays can make an event possible in one batch and impossible in the other. No finite privacy factor then suffices. A guarantee for the call instruction alone leaves the answer text, logs, timing traces and repeated decisions outside its scope.

## The same rule under different conditions

The rule must limit failures, meet the privacy requirement and cost less on average than **each site used alone**. The table gives the smallest expected saving across both comparisons and all conditions consistent with the evidence. One unit equals the cost assigned to one failure.

| Information visible to the observer | Extra fee per 1,000 calls | Minimum saving per 1,000 requests | Decision |
| --- | ---: | ---: | --- |
| Call instruction | 0 | +0.008461 | Supported |
| Call instruction | 0.088 | +0.000088 | Supported |
| Call instruction | 0.089 | −0.000007 | Unresolved |
| Call instruction and source of the answer | 0 | +0.008461 | Excluded |

**Why does the fee matter?** The service makes about 95.15 calls per 1,000 requests on average. A fee of 0.089 units per 1,000 calls adds about 0.008468 units per 1,000 requests. This exceeds the initial minimum saving. Some allowed conditions still yield savings, while others do not. The software compares exact fractions before rounding the figures for display.

**Why can a saving coexist with exclusion?** Revealing the source leaves the cost calculation unchanged. It changes what the observer learns. A rule must meet both requirements in the same setting.

The [interactive comparison](intervention/cost.html) allows readers to vary the charges. Selecting **Language-model illustration** and moving the fee per 1,000 calls from 0.088 to 0.089 reproduces the change in the cost conclusion. The full calculation below also checks privacy and risk.

## Conditions of the assessment

- Each site lacks a record with probability 12% in each group. The probability that both lack the same record is at most 2% in each group.
- In each group and at each site, the probability of an error and a missing record together may differ from the product of their individual probabilities by at most 0.00025. This allows limited dependence between the two events.
- Requests are independent given their groups. The share of requests from the second group can range from 25% to 75%. At most 5% of calls may arrive late overall.
- The mean squared error in predicting failure at the first site must be at most 0.20. The failure probability after the decision must be below 20% overall and separately among requests without a call.
- The [cost model](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) assigns costs to failures and to using each site. The study includes additional charges of 0.0005 units per request and 0.005 units per call. The fees in the table are **in addition** to those charges.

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

## Evidence for an investment decision

A service team can compare the proposed rule with its existing process while operators retain control. The first measurements are how often both sites lack the same record, which calls arrive in time and which actions each recipient can observe. Staff time, access fees and the consequences of a failure determine whether the saving matters in local currency.

The small positive result in the first row warrants particular caution. The demonstration establishes neither a financial return nor the privacy of generated text. A claim about a deployed service requires a [study of that service](application.md), including a plan for uncertainty and a decision by the responsible operator.

[Mathematical foundations](foundations.md) · [How the rule works](joint.md) · [Related studies](releases.md) · [Citations](citation.md)
