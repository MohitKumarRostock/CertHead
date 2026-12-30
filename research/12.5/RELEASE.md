<a id="joint-privacy-and-risk-certification-for-trustworthy-ai"></a>

<a id="can-a-service-automate-decisions-when-reference-judgments-may-be-wrong"></a>

# Risk bounds for automation with imperfect reference judgments

**CertHead · Joint privacy and risk certification for trustworthy AI**

**Research Release 12.5 · 29 December 2026**

An AI service must process a minimum proportion of requests automatically. The remaining requests receive human review. The decision rule uses only the group to which each request belongs. It assigns each group a probability of automatic processing and draws a fresh random decision for each request. The recipient observes only the instruction to proceed automatically or refer the case for review.

**Risk** is the probability of a defect among automatically processed requests. The privacy requirement limits how much the probability of either instruction can differ between groups. A reference judgment indicates whether a case appears defective. Because reference judgments may be wrong, the analysis considers all patterns of actual defects consistent with the observations and the permitted number of judgment errors.

The **favorable risk** is the minimum risk over all permitted rules and all admissible patterns of defects. If this minimum exceeds the risk limit, every permitted rule fails.

The **robust risk** is the smallest worst-case risk that one rule can attain across all admissible patterns. If this bound meets the limit, at least one rule meets the requirement for every such pattern. If only the favorable risk meets the limit, the evidence leaves the decision unresolved. A rule that succeeds under one pattern of defects may fail under another.

The [interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) compares the two bounds with the risk limit using exact fractions. Rounding affects only the displayed values. The project checked all 2,045,610 settings for the specified population.

At the initial settings, the favorable risk is 6.8% and the robust risk is 11.1%. A risk limit of 8% therefore leaves the decision unresolved. Some combinations of rules and defects meet the limit, but no single rule meets it under all admissible patterns.

A separate statistical test concerns future requests. For a service fixed before independent assessment, the test limits the probability of approving a service that fails a requirement under the report’s sampling and audit assumptions.

## Illustration with a language model

MiniLM, a language model, ranked the sections of a manual by relevance to a task. A response counted as complete if it contained all required sections. Selecting the five highest-ranked headings yielded 1,539 complete responses across 1,733 combinations of tasks and manuals. Direct lookup in an index of required sections yielded 1,620. The index used the task identifier and imposed no limit on the number of headings. These counts measure completeness of retrieval. They do not establish the correctness of advice generated from the retrieved text.

<a id="could-better-evidence-prevent-unnecessary-training-costs"></a>

## Evidence for a training decision

The bounds can inform a decision about funding model training. If every rule that uses the permitted information fails, training another rule from the same family cannot meet the requirements. An operator can avoid that expenditure only if training would change the rule alone and the commitment can still be cancelled. Any potential saving must also account for the cost of obtaining reliable reference judgments.

The privacy guarantee covers only the review instruction. A transmitted answer requires its own analysis. The nine requirements in v2.1.0 concern a separate prediction task.

The authors used AI assistance. The report has not undergone independent peer review. The examples establish neither financial savings nor permission to operate a service.

[Research report](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5.pdf) · [Reproduction and citation](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.5) · [Proposed pilot](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Pilot.pdf) · [Research archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5) · [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · [Joint assessment in v2.2.0](https://mohitkumarrostock.github.io/CertHead/joint.html)

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
