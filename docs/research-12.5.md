<a id="joint-privacy-and-risk-certification-for-trustworthy-ai"></a>

<a id="can-a-service-automate-decisions-when-reference-judgments-may-be-wrong"></a>

# Risk bounds for automation with imperfect reference judgments

**CertHead · Joint privacy and risk certification for trustworthy AI**

**Research Release 12.5 · 29 December 2026**

An AI service may process routine cases automatically and refer others for human review. The assessment depends on reference judgments that identify possible defects. If these judgments are sometimes incorrect, the true risk remains uncertain. CertHead derives two exact risk bounds for a service that must process a minimum share of cases automatically while limiting what the referral decision reveals.

[Research report](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5.pdf) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [Reproducibility kit](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Kit.zip) · [Proposed pilot](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Pilot.pdf)

<a id="feasibility-before-training"></a>

<a id="can-the-evidence-rule-out-every-option-before-training"></a>

## Risk bounds before model training

The population consists of a fixed list of cases in known groups. The rule assigns each group a probability of automatic processing. A fresh random draw for each case determines whether to proceed automatically or refer the case for review. The recipient sees only this instruction.

A permitted rule must satisfy two conditions. The expected proportion of automatically processed cases must reach the required minimum. For either instruction, the probability in one group must be at most a specified multiple of its probability in any other group.

**Risk** is the probability of a defect among automatically processed cases. The evidence specifies a range for the number of flagged cases in each group and a limit on the number of incorrect reference judgments. A *compatible assignment* is a pattern of actual defects consistent with this evidence.

The first bound describes the most favorable pattern of defects. The second accounts for every pattern consistent with the evidence.

- The **favorable risk** is the minimum risk over all permitted rules and all admissible patterns of defects. If this minimum exceeds the risk limit, every permitted rule fails.
- The **robust risk** is the smallest worst-case risk that one rule can attain across all admissible patterns. If this bound meets the limit, at least one rule meets the requirement for every such pattern.

Theorems 2 and 3 give exact formulas for these two quantities.

| Finding | Test against the risk limit | Meaning |
|---|---|---|
| All rules excluded | Even the favorable risk exceeds the limit. | Every permitted rule fails under every compatible pattern of defects. |
| A rule supported | The robust risk meets the limit. | At least one rule works across all compatible patterns. |
| Unresolved | The favorable risk meets the limit but the robust risk exceeds it. | A rule that succeeds under one pattern of defects may fail under another. |

Section 6 of the report illustrates this distinction with two cases. If the service knows which of the two may be defective, it can select a rule with risk at most 20%. A single rule that must cover both possibilities has worst-case risk of at least 50%. At a risk limit of 30%, each possibility admits a solution, but no single solution covers both.

The [interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/#study) uses two groups of 100 hypothetical cases. Even with known counts of flagged cases, the favorable risk of 6.8% and robust risk of 11.1% leave the decision unresolved at an 8% limit. The [reproduction guide](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.5) analyzes a different example. The counts for three groups of 50 cases include random noise. The evidence in that example excludes every permitted rule.

<a id="independent-assessment-of-a-fixed-service"></a>

<a id="what-would-a-claim-about-future-requests-require"></a>

## Statistical evidence for future requests

The assessment of future requests starts by specifying which users and cases the service will handle. The service must be fixed before an independent assessment begins. Section 8 assumes that cases are independent draws from the same population and that audits are random and independent. Among cases handled automatically, the study also requires bounds on how often the reference check detects a real defect and how often it raises a false alarm.

Under these conditions, a test based on a finite sample limits the chance of approving a service that fails a requirement. The published decision has two outcomes. Replacing one complete assessment record can change the probability of either outcome only by a bounded factor. This property is called pure differential privacy.

The operator must also verify that the service follows the specified privacy rule and meets the conditions of use. Staffing decisions require evidence about peak demand in addition to the expected review rate.

## Illustrations with language models and industrial records

The privacy analysis concerns the information a coordinator receives from a randomized review instruction. Disclosure of a generated answer requires a separate privacy analysis.

MiniLM, a language model, ranked the sections of a manual by relevance to a task. A response counted as complete if it contained all required sections. Selecting the five highest-ranked headings yielded 1,539 complete responses across 1,733 combinations of tasks and manuals. Direct lookup in an index of required sections yielded 1,620. The index used the task identifier and imposed no limit on the number of headings. These counts measure completeness of retrieval. They do not establish the correctness of advice generated from the retrieved text.

In a second illustration, a rule uses only the month of each historical semiconductor test. An assessment of another rule that also uses sensor measurements would need to account for the additional information.

<a id="prospective-evaluation-of-decision-value"></a>

<a id="when-could-this-evidence-change-a-spending-decision"></a>

## Evidence for a training decision

The bounds can inform a decision about funding model training. If every rule that uses the permitted information fails, training another rule from the same family cannot meet the requirements. An operator can avoid that expenditure only if training would change the rule alone and the commitment can still be cancelled. Any potential saving must also account for the cost of obtaining reliable reference judgments. The [proposed pilot](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Pilot.pdf) compares ways to obtain evidence, including direct assessment by experts. Prices are hypothetical. Industrial performance and actual savings remain unmeasured.

[Research archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5) · [Review instructions and service risk](https://mohitkumarrostock.github.io/CertHead/language-services/) · [Prediction with an existing feature extractor](certificates.md) · [Joint assessment in v2.2.0](joint.md)
