<a id="joint-privacy-and-risk-certification-for-trustworthy-ai"></a>

# Can a service automate decisions when reference judgments may be wrong?

**CertHead · Joint privacy and risk certification for trustworthy AI**

**Research Release 12.5 · 29 December 2026**

A service must handle a minimum share of requests automatically. It may refer the others for human review. In this study the rule knows only the group to which a request belongs. For each request, the service makes a fresh random choice using the probability of automatic handling set for that group. The recipient sees only the instruction to act or seek review.

Risk is the probability of a defect among requests handled automatically. The privacy requirement limits how much more likely an instruction can be in one group than in another. A reference check flags possible defects. Because that check can be wrong, the analysis considers every pattern of actual defects consistent with the evidence and the allowed number of mistakes.

The **favorable risk** is the lowest risk attainable when both the rule and the pattern of defects are as favorable as the evidence allows. If even this risk exceeds the limit, no permitted rule works.

The **robust risk** is the lowest worst-case risk attainable by a single rule. If this risk meets the limit, one rule works for every compatible pattern. If only the favorable risk meets the limit, the decision remains open. A rule that works for one pattern may fail for another.

The [interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) compares risks using exact fractions before rounding them for display. The project checked all 2,045,610 settings for this fixed population.

For example, at the initial settings the favorable risk is 6.8% and the robust risk is 11.1%. The 8% limit lies between them. A rule may work, but the available evidence cannot identify one that works in every permitted situation.

A separate statistical test concerns future cases. The service must be fixed before an independent assessment. Under the report’s sampling and audit assumptions, the test limits the probability of approving a service that fails a requirement.

## Illustration with a language model

A language model ranked sections of a manual for a stated task. On 1,733 combinations of tasks and manuals, the five highest-ranked headings from MiniLM yielded 1,539 complete responses. Direct lookup in an index of required sections yielded 1,620. The index had access to the task identifier and no limit on the number of headings. The comparison measures the presence of required sections. It cannot establish that advice written from those sections would be correct.

## Could better evidence prevent unnecessary training costs?

Before paying to train a new review rule, an operator can ask whether any rule using the permitted information could meet the requirements. Ruling them all out could avoid expenditure only if the training would change the review rule alone and the operator can still cancel it. The value of the assessment depends on the cost of obtaining reliable evidence.

The privacy guarantee covers only the instruction. A transmitted answer needs its own analysis. The nine requirements in v2.1.0 concern a separate prediction task. The authors used AI assistance. The report has not undergone independent peer review. The examples give no permission to operate and establish no financial savings.

[Research report](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5.pdf) · [Reproduction and citation](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.5) · [Proposed pilot](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Pilot.pdf) · [Research archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5) · [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · [Joint assessment in v2.2.0](https://mohitkumarrostock.github.io/CertHead/joint.html)

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
