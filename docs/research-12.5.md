# Joint privacy and risk certification for trustworthy AI

**CertHead Research Release 12.5, Revision 1 · 29 December 2026**

[Research report](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5.pdf) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [Reproducibility kit](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Kit.zip) · [Proposed pilot](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Pilot.pdf)

CertHead studies whether an AI service can limit what a message reveals about an input, handle a required share of cases automatically and control the error rate among those cases. A certificate identifies the service, the population, the observations available to each recipient and the assumptions on which the guarantee depends.

## Feasibility before training

Consider a fixed population partitioned into known groups. For each case the service uses its group and fresh randomness to decide whether to act automatically or request review. The recipient sees only this instruction. Each permitted rule must limit disclosure and meet the minimum expected share of automatic actions. Risk is the probability of a defect conditional on automatic handling.

Reference judgments may disagree with the true labels. Theorems 2 and 3 give exact risk bounds under the stated intervals for reference counts and a limit on disagreements. The favorable bound is the smallest risk attainable for any compatible assignment of true labels. The robust bound is the smallest worst-case risk attainable by a single rule.

| Finding | Evidence |
|---|---|
| Family excluded | Even the favorable bound exceeds the risk limit. |
| One rule supported | The robust bound is at or below the limit. One rule meets the requirements for every compatible assignment. |
| Unresolved | At least one assignment admits a qualifying rule, but no single rule qualifies across all assignments. |

Every assignment can admit a different rule while the evidence remains unresolved. Section 6 gives a two-case example. The [interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/#study) starts unresolved for 200 hypothetical cases with known reference counts. The [reproduction guide](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.5) also describes a separate example with noisy counts for three groups of 50 cases.

## Independent assessment of a fixed service

A claim about future cases requires a specified population and a service fixed before independent assessment. Under the sampling, audit and reference assumptions of Section 8, a finite-sample test limits the probability of false approval. Its published binary decision satisfies pure differential privacy under replacement of one complete assessment record. Operational authorization also requires verification of the privacy mechanism and the conditions of use. The research calculators grant no operating permission.

## Illustrations with language models and industrial records

A recipient who obtains a generated answer observes different information from a coordinator who receives only a randomized review instruction while the answer remains local. A privacy result for the instruction alone does not cover a disclosed answer.

With a known task key, direct lookup returned 1,620 structurally complete responses on 1,733 manual–task pairs. MiniLM ranking with at most five headings returned 1,539. The comparison concerns coverage of required source sections. It leaves the correctness of free-form advice open.

A second illustration uses only the recorded month of a historical semiconductor test. A service with access to sensor measurements would belong to a different family. The study supplies no prospective evidence about its performance.

## Prospective evaluation of decision value

If planned training would change only the review rule, a valid exclusion could affect a pending investment. The [proposed pilot](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Pilot.pdf) compares alternatives, including the direct use of expert judgments, and accounts for expenditure still avoidable. Costs are hypothetical. Independent review, industrial validation and evidence of realized savings remain open.

[Original 12.5 release](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5) · [Phase 12.0 archive](https://mohitkumarrostock.github.io/CertHead/language-services/) · [Nine requirements of stable software v2.1.0](certificates.md)
