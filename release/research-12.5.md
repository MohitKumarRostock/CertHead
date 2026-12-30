<a id="joint-privacy-and-risk-certification-for-trustworthy-ai"></a>

## Can better evidence change a decision about automation?

**CertHead · Joint privacy and risk certification for trustworthy AI**

A reference judgment is an answer used to assess a system. If some judgments are wrong, even a complete list of them can leave the risk of automation uncertain. CertHead derives two exact bounds that identify what the evidence can establish.

A service must handle a minimum share of requests automatically. It may refer the others for human review. In this study the rule knows only the group to which a request belongs. For each request, the service makes a fresh random choice using the probability of automatic handling set for that group. The recipient sees only the instruction to act or seek review.

### How much do mistakes in the reference answers matter?

Risk is the probability of a defect among requests handled automatically. The privacy requirement limits how much more likely an instruction can be in one group than in another. A reference check flags possible defects. Because that check can be wrong, the analysis considers every pattern of actual defects consistent with the evidence and the allowed number of mistakes.

The **favorable risk** is the lowest risk attainable when both the rule and the pattern of defects are as favorable as the evidence allows. If even this risk exceeds the limit, no permitted rule works.

The **robust risk** is the lowest worst-case risk attainable by a single rule. If this risk meets the limit, one rule works for every compatible pattern. If only the favorable risk meets the limit, the decision remains open. A rule that works for one pattern may fail for another.

### What changes for future cases?

The service must be fixed before an independent assessment begins. The report states when a sample of requests and independent audits can limit the probability of approving a service that fails a requirement. An operator still needs to check how the service limits disclosure and whether the conditions of use hold.

### Illustrations with language models and industrial records

A language model ranked sections of a manual for a stated task. On 1,733 combinations of tasks and manuals, the five highest-ranked headings from MiniLM yielded 1,539 complete responses. Direct lookup in an index of required sections yielded 1,620. The index had access to the task identifier and no limit on the number of headings. The comparison measures the presence of required sections. It cannot establish that advice written from those sections would be correct.

A request for review and a generated answer can reveal different information. The privacy result for the instruction does not extend to the answer. In a second illustration, a rule for semiconductor tests has access only to the month of each test. A rule that also uses sensor measurements needs a separate assessment.

### What would the evidence be worth?

Before paying to train a new review rule, an operator can ask whether any rule using the permitted information could meet the requirements. Ruling them all out could avoid expenditure only if the training would change the review rule alone and the operator can still cancel it. The value of the assessment depends on the cost of obtaining reliable evidence. The proposed pilot compares ways to obtain that evidence. Its prices are hypothetical.

[Report](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/CertHead-Research-12.5.pdf) · [Interactive study](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/CertHead-Research-12.5.html) · [Research kit](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/CertHead-Research-12.5-Kit.zip) · [Proposed pilot](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/CertHead-Research-12.5-Pilot.pdf) · [File checksums](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/DOWNLOADS.sha256)

[Reproduction instructions and citation](https://github.com/MohitKumarRostock/CertHead/tree/research-12.5/research/12.5) · [Study of review instructions](https://mohitkumarrostock.github.io/CertHead/language-services/) · [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0)

The report was prepared with AI assistance and has not undergone independent scientific review. The findings confer no operating permission.

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
