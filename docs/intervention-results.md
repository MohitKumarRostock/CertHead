---
title: Evidence for intervention decisions in CertHead 2.2.0
description: Software checks, independent review and service evidence support different conclusions about the decision to obtain a missing record from a second site.
---

# Evidence for intervention decisions in CertHead 2.2.0

The [intervention assessment](joint.md) applies the CertHead framework to a rule for consulting a second source of evidence. The rule must limit what an observer can infer, meet the risk limits and reduce expected cost relative to each source used alone.

This register distinguishes evidence for the calculation from evidence that the assumptions hold in a service. The [prediction register](dashboard.md) covers a separate study in version 2.1.0. Its counts apply only to that protocol.

A reviewer undertaking an independent derivation can begin with the [worksheet without solutions](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/worksheet.md). A dated derivation and a statement of prior exposure distinguish an independent calculation from a comparison with known results.

## Evidence by study and version

| Evidence | Scope of the result | Record |
|---|---|---|
| Software release | Installation and release tests of version 2.2.0 under the tested configurations | [Distribution check](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) and [release tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) |
| Original intervention study | Three synthetic decisions, installation and three checks of deliberate changes | [Project runs](https://github.com/MohitKumarRostock/CertHead/actions/runs/52714939453) and [original archive](intervention/CertHead-2.2.0-Evaluation.zip) |
| Language-model calculations | Four decisions from archived error counts and one check of an altered record | [Assessment kit](evaluate.md#reproducibility-of-the-software-decisions) and [exact reference values](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/language.json) |
| Mathematical review | A five-request rule with timely calls and correct available answers | [Exercise](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/worksheet.md) and [project derivation](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/solution.md) |
| Prospective service assessment | Paired observations, independent judgments, delays, costs and disclosures under a specified workload | [Study plan](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/field-plan.md) |

The first three rows concern reproducibility. The mathematical exercise uses simpler assumptions than the software examples. The service protocol describes evidence to collect. This register attributes no independent replication, measured service improvement or realized financial return to any of these materials.

### What a reproduction establishes

Recomputing a decision from aggregate counts tests the assessment procedure. A recount applies the published classification threshold to the stored scores and totals the errors using the archived group labels. Verifying the word overlap for each pair would require the original text. A fresh model run requires the original inputs, a specified model revision and a record of the inference settings. An assessment in a service additionally needs observed passage availability, delays and costs.

The [report form](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/report.md) separates the outcome of a check from the decision being tested. Each report identifies the date, software version, input archive and the part of this sequence that the evaluator performed.

## Reference decisions for the language-model study

A document review service returns a model’s judgment with the passage that readers need to check it. Two sites store the same judgment. The rule determines when the first site calls the second for a copy of the passage and when the service uses the reply.

The [recorded judgments](language-models.md#recorded-judgments-and-errors) contain 60 errors in 1,127 low-overlap pairs and 61 in 1,020 high-overlap pairs from SNLI validation. The [case and agreement](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/language.json) specify how the service would use those fractions. The observer sees one instruction identifying a selected request or indicating no call. In the last row the observer also learns which site the service used.

| Observer sees | Extra fee per 1,000 calls | Minimum saving per 1,000 requests | Decision |
|---|---:|---:|---|
| Instruction | 0 | +0.008461 | Supported |
| Instruction | 0.088 | +0.000088 | Supported |
| Instruction | 0.089 | −0.000007 | Unresolved |
| Instruction and site used | 0 | +0.008461 | Excluded |

One unit is the assigned cost of one failure. The saving is the smaller of the two minimum expected savings against the sites used separately. The permitted privacy factor is 17/8. The added disclosure in the last row violates that requirement under the aggregate limit on late calls. All four records verify. An input that fails validation yields no decision.

The [purchasing example](application.md#illustration-of-a-purchasing-decision) adds an illustrative one-time cost. At one million eligible requests and $100 per failure, a $1,000 integration charge reduces the first-year minimum from $846.11 to −$153.89. A commercial assessment requires local evidence for costs, outcomes and operating conditions.

## Independent reports and service evidence

A report identifies the study, software version, archive checksum, checks attempted, outcomes, prior exposure and assistance received. A blocked run provides evidence about the obstacle. A failed comparison provides evidence of a discrepancy. Neither establishes successful reproduction. A repeat of the same attempt remains part of the same report.

Independent findings require a review of the method, the evidence and the evaluator’s relationship to the project. A service finding additionally identifies the eligible requests, incumbent procedure, uncertainty analysis and the information visible to each recipient. The [report template](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/report.md) supports local documentation. This edition includes no adjudicated external reports.

The [public form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) accepts voluntary, nonconfidential summaries. Records, prompts, responses, private logs, identifiers and commercial terms remain outside public reports. Suspected faults in privacy, security or certification follow the [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy).
