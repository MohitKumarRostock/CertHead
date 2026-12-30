<a id="joint-privacy-and-risk-certification-for-trustworthy-ai"></a>

## Can better evidence change a decision about automation?

Could an operator rule out every available review rule before spending money on training?

A service must handle a minimum share of cases automatically. It can also ask for human review. In this study the service knows only which group a case belongs to. For each case, it makes a fresh random choice using a probability set for that group. The recipient sees only the instruction to act or request review.

### How much do mistakes in the reference answers matter?

Risk is the probability of a defect among cases handled automatically. The rule must limit how much more likely either instruction is in one group than in another. A reference check flags possible defects, but some judgments may be wrong. The analysis considers every pattern of defects consistent with the evidence and the allowed number of errors.

The **favorable risk** is the lowest risk attainable by any permitted rule under the most favourable possible pattern. If even this risk exceeds the limit, no permitted rule works.

The **robust risk** is the smallest worst-case risk a single rule can achieve. If it meets the limit, one rule works for every possible pattern. Between these two conclusions the decision remains open. Even if each pattern allows a solution, the same solution may fail when the pattern changes.

### What changes for future cases?

The service must be fixed before an independent assessment begins. The report states when a sample of requests and independent audits can limit the probability of approving a service that fails a requirement. An operator still needs to check how the service limits disclosure and whether the conditions of use hold.

### Illustrations with language models and industrial records

A request for review and a generated answer can reveal different information. The privacy result for the instruction does not extend to the answer. In a second illustration, a rule for semiconductor tests has access only to the month of each test. A rule that also uses sensor measurements needs a separate assessment.

The study compares ways of obtaining reliable judgments. The examples give no estimate of performance or financial savings in an operating service.

[Report](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/CertHead-Research-12.5.pdf) · [Interactive study](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/CertHead-Research-12.5.html) · [Research kit](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/CertHead-Research-12.5-Kit.zip) · [Proposed pilot](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/CertHead-Research-12.5-Pilot.pdf) · [File checksums](https://github.com/MohitKumarRostock/CertHead/releases/download/research-12.5/DOWNLOADS.sha256)

[Reproduction instructions and citation](https://github.com/MohitKumarRostock/CertHead/tree/research-12.5/research/12.5) · [Study of review instructions](https://mohitkumarrostock.github.io/CertHead/language-services/) · [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0)

The report was prepared with AI assistance and has not undergone independent scientific review. The findings confer no operating permission.

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
