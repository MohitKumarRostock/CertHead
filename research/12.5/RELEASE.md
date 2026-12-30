<a id="joint-privacy-and-risk-certification-for-trustworthy-ai"></a>

# Can a service automate decisions when reference judgments may be wrong?

**Research Release 12.5 · 29 December 2026**

A service must handle a minimum share of cases automatically. It can also ask for human review. In this study the service knows only which group a case belongs to. For each case, it makes a fresh random choice using a probability set for that group. The recipient sees only the instruction to act or request review.

Risk is the probability of a defect among cases handled automatically. The rule must limit how much more likely either instruction is in one group than in another. A reference check flags possible defects, but some judgments may be wrong. The analysis considers every pattern of defects consistent with the evidence and the allowed number of errors.

The **favorable risk** is the lowest risk attainable by any permitted rule under the most favourable possible pattern. If even this risk exceeds the limit, no permitted rule works.

The **robust risk** is the smallest worst-case risk a single rule can achieve. If it meets the limit, one rule works for every possible pattern. Between these two conclusions the decision remains open. Even if each pattern allows a solution, the same solution may fail when the pattern changes.

The [interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) compares risks using exact fractions before rounding them for display. The project checked all 2,045,610 settings for this fixed population.

A separate statistical test concerns future cases. The service must be fixed before an independent assessment. Under the report’s sampling and audit assumptions, the test limits the probability of approving a service that fails a requirement.

The privacy guarantee covers only the instruction. A transmitted answer needs its own analysis. The nine requirements in v2.1.0 concern a separate prediction task. The authors used AI assistance. The report has not undergone independent peer review. The examples give no permission to operate and establish no financial savings.

[Research report](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5.pdf) · [Reproduction and citation](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.5) · [Proposed pilot](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Pilot.pdf) · [Research archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5) · [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · [Joint assessment in v2.2.0](https://mohitkumarrostock.github.io/CertHead/joint.html)

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
