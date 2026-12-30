# Joint privacy and risk certification for trustworthy AI

**Research Release 12.5 · 29 December 2026**

Can a service handle a required share of cases automatically, limit disclosure and keep the probability of a defect among those cases at or below a specified limit? When reference judgments can be wrong, two exact bounds identify which conclusions the evidence supports.

[Research report](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5.pdf) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [Reproducibility kit](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Kit.zip) · [Proposed pilot](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Pilot.pdf)

## Feasibility before training

The study considers a fixed population partitioned into known groups. A rule uses only the group of each case and fresh randomness to choose between automatic action and review. The recipient sees only the instruction. Each permitted rule limits the probability ratio for either instruction across groups and meets a minimum expected share of automatic actions. Risk is the probability of a defect conditional on automatic action.

The evidence specifies intervals for the number of cases flagged in each group and an upper bound on disagreements between reference judgments and true labels. An assignment of true labels is compatible if it satisfies these constraints.

The **favorable risk** is the minimum risk over all permitted rules and compatible assignments. The **robust risk** is the minimum, over permitted rules, of the largest risk across compatible assignments. Theorems 2 and 3 give exact expressions for these quantities.

| Finding | Comparison with the risk limit | Interpretation |
|---|---|---|
| Family excluded | The favorable risk exceeds the limit. | Every permitted rule fails under every compatible assignment. |
| One rule supported | The robust risk is at or below the limit. | At least one rule meets the requirements under every compatible assignment. |
| Unresolved | The favorable risk is at or below the limit and the robust risk exceeds it. | Some assignment admits a qualifying rule. No single rule qualifies across all assignments. |

The distinction matters even when every assignment admits a rule. In the two-case example in Section 6, the location of a possible defect determines which rule qualifies. If that location is known, the minimum risk is at most 20%. If one rule must cover both possible locations, its worst-case risk is at least 50%. A 30% limit therefore leaves the decision unresolved.

The [interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/#study) starts with known reference counts in two groups of 100 hypothetical cases. At an 8% limit, the favorable risk of 6.8% and robust risk of 11.1% leave the decision unresolved. The [reproduction guide](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.5) gives a separate example in which noisy counts for three groups of 50 cases exclude the family.

## Independent assessment of a fixed service

A claim about future cases requires a specified population and a service fixed before independent assessment. Section 8 assumes independent, identically distributed cases, independent random audits and bounds on the sensitivity and false alarm rate of the reference judgments among automatic cases. Under these conditions, a finite-sample test controls the probability of false approval. Its published binary decision satisfies pure differential privacy under replacement of one complete assessment record.

Operational authorization requires separate evidence that the service implements the specified privacy mechanism and satisfies the conditions of use. An expected review rate alone cannot establish that enough reviewers will be available.

## Illustrations with language models and industrial records

A coordinator who sees only a randomized instruction learns different information from a recipient who receives a generated answer. The privacy result for the instruction does not extend to the answer.

On 1,733 equally weighted pairs of manuals and tasks with a known task key, direct lookup returned 1,620 structurally complete responses. The MiniLM sentence encoder ranked headings and returned 1,539 complete responses when limited to five headings. The comparison measures coverage of required source sections. It leaves the correctness of free-form advice open.

A second illustration uses only the month of a historical semiconductor test. A service that also observes sensor measurements belongs to a different family and requires its own assessment.

## Prospective evaluation of decision value

An exclusion can inform a training decision if the proposed change affects only the review rule and the operator can still cancel the expenditure. The [proposed pilot](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Pilot.pdf) compares the cost of obtaining evidence under alternative designs, including direct expert assessment. Costs are hypothetical. The study establishes neither realized savings nor industrial performance.

[Research archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5) · [Review instructions and service risk](https://mohitkumarrostock.github.io/CertHead/language-services/) · [Fixed-encoder prediction](certificates.md) · [Joint assessment in v2.2.0](joint.md)
