<a id="joint-privacy-and-risk-certification-for-trustworthy-ai"></a>

# Can a service automate decisions when reference judgments may be wrong?

**CertHead · Joint privacy and risk certification for trustworthy AI**

**Research Release 12.5 · 29 December 2026**

A reviewer has flagged possible mistakes in a set of decisions. If some of those judgments are wrong, can an AI service still handle enough cases automatically, limit the information revealed by a request for review and keep the risk of a defect low? CertHead gives two exact risk bounds for this question.

[Research report](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5.pdf) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [Reproducibility kit](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Kit.zip) · [Proposed pilot](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Pilot.pdf)

<a id="feasibility-before-training"></a>

## Can the evidence rule out every option before training?

The population is a fixed list of cases in known groups. A rule assigns each group a probability of automatic handling. For each case, a fresh random draw determines whether the service acts or asks for review. The recipient sees only this instruction.

To qualify for consideration, the rule must meet two conditions. The expected share of automatic actions must reach the required minimum. For either instruction, the ratio of its probabilities in any two groups must stay within the privacy limit.

**Risk** is the probability of a defect among cases handled automatically. To estimate what is possible, the study uses a range for the number of flagged cases in each group. It also sets a limit on how many reference judgments may be wrong. Any pattern of actual defects that fits this evidence is called a *compatible assignment*.

The following two questions can have different answers when the true defects are unknown.

- **Favorable risk.** How low could the risk be if both the rule and the pattern of defects were as favorable as the evidence allows?
- **Robust risk.** If the service must choose one rule now, what is the lowest upper limit on risk it can guarantee across every compatible pattern?

Theorems 2 and 3 give exact formulas for these two quantities.

| Finding | Test against the risk limit | Meaning |
|---|---|---|
| All rules excluded | Even the favorable risk exceeds the limit. | Every permitted rule fails under every compatible pattern of defects. |
| A rule supported | The robust risk meets the limit. | At least one rule works across all compatible patterns. |
| Unresolved | The favorable risk meets the limit but the robust risk exceeds it. | A rule works under some conditions. No single rule works under all of them. |

Consider the two cases in Section 6 of the report. If the service knows which case may be defective, it can choose a rule with risk at most 20%. A rule that must cover both possible locations has worst-case risk of at least 50%. A limit of 30% therefore leaves the question open. Each possible situation allows a solution, but the service cannot tell which solution to use.

The [interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/#study) starts with two groups of 100 hypothetical cases. The numbers flagged are known. At an 8% limit, the favorable risk of 6.8% and robust risk of 11.1% leave the decision unresolved. The [reproduction guide](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.5) uses a different example. Random noise affects the counts for three groups of 50 cases. Here the evidence rules out every permitted option.

<a id="independent-assessment-of-a-fixed-service"></a>

## What would a claim about future requests require?

The assessment of future requests starts by specifying which users and cases the service will handle. The service must be fixed before an independent assessment begins. Section 8 assumes that cases are independent draws from the same population and that audits are random and independent. Among cases handled automatically, the study also requires bounds on how often the reference check detects a real defect and how often it raises a false alarm.

Under these conditions, a test based on a finite sample limits the chance of approving a service that fails a requirement. The published decision has two outcomes. Replacing one complete assessment record can change the probability of either outcome only by a bounded factor. This property is called pure differential privacy.

An operator still needs evidence that the service follows the specified privacy rule and meets the conditions of use. Average demand for review cannot establish that enough reviewers will be available at a busy time.

## Illustrations with language models and industrial records

The privacy analysis concerns what a coordinator learns from a randomized instruction. A recipient who reads a generated answer can learn more. The answer requires its own privacy analysis.

A language model ranked sections of a manual for a stated task. On 1,733 combinations of tasks and manuals, the five highest-ranked headings from MiniLM yielded 1,539 complete responses. Direct lookup in an index of required sections yielded 1,620. The index had access to the task identifier and no limit on the number of headings. The comparison measures the presence of required sections. It cannot establish that advice written from those sections would be correct.

A second example uses historical semiconductor tests. The rule knows only the month of each test. A rule that can also use sensor measurements would have different information and would need its own assessment.

<a id="prospective-evaluation-of-decision-value"></a>

## When could this evidence change a spending decision?

Before paying to train a new review rule, an operator can ask whether any rule using the permitted information could meet the requirements. Ruling them all out could avoid expenditure only if the training would change the review rule alone and the operator can still cancel it. The value of the assessment depends on the cost of obtaining reliable evidence. The [proposed pilot](https://mohitkumarrostock.github.io/CertHead/research/12.5/CertHead-Research-12.5-Pilot.pdf) compares ways to obtain evidence, including direct assessment by experts. The prices are hypothetical. Actual savings and performance in industry remain unmeasured.

[Research archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5) · [Review instructions and service risk](https://mohitkumarrostock.github.io/CertHead/language-services/) · [Prediction with an existing feature extractor](certificates.md) · [Joint assessment in v2.2.0](joint.md)
