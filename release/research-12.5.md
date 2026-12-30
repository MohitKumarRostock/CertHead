<a id="joint-privacy-and-risk-certification-for-trustworthy-ai"></a>

<a id="can-better-evidence-change-a-decision-about-automation"></a>

## The effect of reference errors on automated decisions

**CertHead · Joint privacy and risk certification for trustworthy AI**

The reliability of an automated decision depends in part on how accurately reviewers can identify defects in the outcomes. Even if a reference judgment is available for every case, errors in those judgments can leave the actual risk uncertain. CertHead derives two exact bounds for this setting.

An AI service must process a minimum proportion of requests automatically. The remaining requests receive human review. The decision rule uses only the group to which each request belongs. It assigns each group a probability of automatic processing and draws a fresh random decision for each request. The recipient observes only the instruction to proceed automatically or refer the case for review.

<a id="how-much-do-mistakes-in-the-reference-answers-matter"></a>

### Risk bounds for a fixed population

**Risk** is the probability of a defect among automatically processed requests. The privacy requirement limits how much the probability of either instruction can differ between groups. A reference judgment indicates whether a case appears defective. Because reference judgments may be wrong, the analysis considers all patterns of actual defects consistent with the observations and the permitted number of judgment errors.

The **favorable risk** is the minimum risk over all permitted rules and all admissible patterns of defects. If this minimum exceeds the risk limit, every permitted rule fails.

The **robust risk** is the smallest worst-case risk that one rule can attain across all admissible patterns. If this bound meets the limit, at least one rule meets the requirement for every such pattern. If only the favorable risk meets the limit, the evidence leaves the decision unresolved. A rule that succeeds under one pattern of defects may fail under another.

<a id="what-changes-for-future-cases"></a>

### Statistical assessment of future cases

Claims about future requests require a separate statistical assessment. The service must be fixed before the independent assessment begins. Under the stated sampling and audit assumptions, the test limits the probability of approving a service that fails a requirement. The operator must separately verify the privacy mechanism and conditions of use.

### Illustrations with language models and industrial records

MiniLM, a language model, ranked the sections of a manual by relevance to a task. A response counted as complete if it contained all required sections. Selecting the five highest-ranked headings yielded 1,539 complete responses across 1,733 combinations of tasks and manuals. Direct lookup in an index of required sections yielded 1,620. The index used the task identifier and imposed no limit on the number of headings. These counts measure completeness of retrieval. They do not establish the correctness of advice generated from the retrieved text.

The privacy result concerns the review instruction. A generated answer may disclose additional information and requires a separate analysis.

In the illustration with historical semiconductor tests, the rule has access only to the month of each test. A rule that also uses sensor measurements would require a different assessment.

<a id="what-would-the-evidence-be-worth"></a>

### Evidence for a training decision

The bounds can inform a decision about funding model training. If every rule that uses the permitted information fails, training another rule from the same family cannot meet the requirements. An operator can avoid that expenditure only if training would change the rule alone and the commitment can still be cancelled. Any potential saving must also account for the cost of obtaining reliable reference judgments. The proposed pilot compares methods of obtaining these judgments using hypothetical prices.

[Report](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/CertHead-Research-12.5.pdf) · [Interactive study](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/CertHead-Research-12.5.html) · [Research kit](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/CertHead-Research-12.5-Kit.zip) · [Proposed pilot](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/CertHead-Research-12.5-Pilot.pdf) · [File checksums](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/DOWNLOADS.sha256)

[Reproduction instructions and citation](https://github.com/MohitKumarRostock/CertHead/tree/research-12.5/research/12.5) · [Study of review instructions](https://mohitkumarrostock.github.io/CertHead/language-services/) · [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0)

The report was prepared with AI assistance and has not undergone independent scientific review. The findings confer no operating permission.

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
