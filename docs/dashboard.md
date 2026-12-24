---
title: Benchmark and external validation
hide: [toc]
---

# Benchmark and validation dashboard

**CertHead 2.1.0** · [Choose an evaluation](participate.md) · [Reproduce the release](reproduce.md) · [Independent results](#phase-4-independent-reproduction) · [Run a check](validation.md) · [Submit a public summary](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) · [Download the report template](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/validation/REPORT_TEMPLATE.md)

## Phase 3 outreach

[Explore the demo](https://mohitkumarrostock.github.io/CertHead/demo/) · [Download the kit](evaluation.md) · [Report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/)

The 90-day window runs from 24 December 2026 through 23 March 2027 UTC. [View voluntary demo check-ins toward 500](https://certhead-evaluation.coyswordfish5.chatgpt.site/reach). The counter stores daily totals only. A local browser flag discourages repeats. Participation is optional, so this measure cannot establish the number of unique visitors.

A visit, a download or a private submission contributes no independent evidence by itself. The four evaluation targets below continue unchanged.

## Community reports

This register includes only reports approved for public listing. The project team reviews each submission before updating the register. A maintainer can post an approved, redacted summary on behalf of a contributor without a GitHub account. There is no automatic import from either route.

<!-- begin community report register -->

<div class="ch-metrics">
<div><strong>0</strong><span>Active reports</span></div>
<div><strong>0</strong><span>Verified reports</span></div>
<div><strong>0</strong><span>Verified independent reports</span></div>
</div>

**No external reports are listed yet.** A first contribution can cover just one check, including an inconclusive or blocked attempt.

### Phase 4 independent reproduction

[Reproduce the wind study](reproduce.md) · [How reports are reviewed](#phase-2-counting-rules)

Only verified independent reports appear here. Each row below counts reports, so repeating a run within one evaluation does not increase the count.

| V1, V2 and V4 together | Reports | Interpretation |
|---|---:|---|
| All three checks passed | 0 | Successful reproductions |
| Complete with a failure | 0 | All checks resolved, at least one failed |
| Partial or unresolved | 0 | Missing, inconclusive or blocked checks |

The first two rows contribute to the existing five-report target. The first row alone measures successful reproductions.

### Phase 2 progress

| Contribution | Verified | Target | Evidence |
|---|---:|---:|---|
| Independent reproduction reports | 0 | 5 | V1, V2 and V4 |
| Independent method reviews | 0 | 2 | V3 or V5 |
| External applications | 0 | 2 | V8 with distinct fixed encoders |
| Industrial shadow evaluations | 0 | 1 | V8 at a site during operation |

[Join Phase 2](participate.md) · [How the totals work](#phase-2-counting-rules)

### Coverage by experiment

| Experiment | Verified independent | Pass | Fail | Inconclusive | Blocked |
|---|---:|---:|---:|---:|---:|
| V1 · Installation | 0 | 0 | 0 | 0 | 0 |
| V2 · Wind replay | 0 | 0 | 0 | 0 | 0 |
| V3 · Independent calculation | 0 | 0 | 0 | 0 | 0 |
| V4 · Evidence integrity | 0 | 0 | 0 | 0 | 0 |
| V5 · Privacy accounting | 0 | 0 | 0 | 0 | 0 |
| V6 · Insufficient evidence | 0 | 0 | 0 | 0 | 0 |
| V7 · Lifecycle | 0 | 0 | 0 | 0 | 0 |
| V8 · New application | 0 | 0 | 0 | 0 | 0 |

<!-- end community report register -->

One issue counts as one report. Each experiment row counts one outcome per verified independent report for that experiment. Unattempted checks are excluded. **Verified** describes review of the evidence. A verified failure still counts as a failure.

### Phase 2 counting rules

The targets measure completed evaluations. One report can contribute to several targets, so the four totals can overlap.

- An **independent reproduction** covers V1, V2 and V4 in one report. An **independent method review** covers V3, V5 or both and counts once. Each required result must be Pass or Fail. Inconclusive and blocked attempts remain visible in the experiment table.
- **External applications** can come from independent or collaborating teams. A reviewer must verify that the registered V8 integration passed. We count the largest set of trials in which each application and each fixed encoder appear just once.
- **Industrial shadow evaluations** count distinct applications observed alongside real operations with human control. A historical replay or simulated service does not qualify. A shadow evaluation can also count toward the external application target.

A V8 pass means the integration followed its registered plan, including any required refusals. Check each report for model qualification. Only reports with approved application metadata contribute to the V8 targets.

<details markdown="1">
<summary>How independence and review are assessed</summary>

- **Submitted** reports await review. **Disputed** reports have unresolved discrepancies. Neither contributes to verified totals. **Withdrawn** reports are excluded from active totals.
- **Verified** requires a second person to check the scope, relationship, steps and evidence, then record a public review decision. The independent subset excludes collaborators, project contributors and undetermined relationships.
- A successful reproduction using CertHead and a separate implementation answer different questions. V3 requires independently derived calculations. V8 evaluates a registered application, even if the model withheld every prediction.

[Public register](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/reports.json) · [Review procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/README.md)

</details>

## Project benchmarks

These results come from the project team's checks on 24 December 2026. They are excluded from every community count. The test commands, reference data and notebooks are [available on GitHub](https://github.com/MohitKumarRostock/CertHead/tree/main/validation).

### Internal assurance study

The [validation summary](evidence.md) separates the released replay from an AI-assisted prototype evaluation. The prototype passed 50 additional tests and identified conditions that would have held all five historical cohorts under a later policy. These checks contribute **zero** independent reports. [Reproduce the synthetic calculations](assurance.md#reproduce-the-illustration-with-python).

### Reproduction kit rehearsal

On 24 December 2026 the project tested the extracted kit on Linux with Python 3.12.16. A fresh PyPI download and a saved copy of the same pinned wheel gave matching results on V1, V2 and V4. The additional reader matched all 540 published certificate classifications and the simulated nine-day gap. Both runs used the same public evidence. Neither counts as an independent report.

[Rehearsal records](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/rehearsal.json) · [Run the kit](reproduce.md)

### Historical wind replay

Can another person reconstruct the decisions without the original measurements? The verifier checked 60 candidate reports across five fixed cohorts. The service withheld 36 requests when permission expired. All counts below come from the same [recorded wind simulation](wind.md).

![Five wind assessments. Head 6 qualified twice and head 0 qualified three times. There was a nine-day authorization gap.](decisions.svg)

| Measurement | Recorded result |
|---|---|
| Labeled assessment records | 258,392 across five cohorts |
| Checks on each selected head | 9 of 9 in every cohort |
| Service outcomes | 1,525 issued and joined to labels, 370 pending and 36 withheld at expiry |
| Audit trail | 3,461 journal entries |
| Negative control | An altered report count was rejected for an evidence mismatch |
| Replay privacy expenditure | 0 |
| Deployment authority from replay | None |

[Inspect the wind study](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Machine-readable reference results](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/reference.json)

### Arithmetic and synthetic checks

| Question | Project observation | Reproduce |
|---|---|---|
| How does the leaf limit affect minimum risk? | With caps 1, 2, 3 and 4, the exact risks were 1/4, 1/4, 57/250 and 4/25. | [Standalone calculation](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/check_math.py) |
| Can each input produce every output symbol? | Both the two- and three-symbol mechanisms had normalized rows and maximum likelihood ratio 369/50. | [Channel assumptions](certificates.md) |
| What if review capacity is too small? | In one synthetic bearing trial the head qualified at 45% capacity. The 10% run suspended prediction. A separate run with 50 units per role stopped before training. | [Notebook 02](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) |
| Can the service resume after suspension? | Four synthetic power cohorts of 9,000 records each yielded certification, renewal, suspension and recertification. Old clients were denied. | [Notebook 03](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) |

These are individual synthetic trials. The randomized examples can produce different outcomes. The wind replay uses real historical measurements with simulated timing and costs. None of these checks establishes future performance, realized savings, device integrity or safety approval. [Scope and limitations](limitations.md)

## Extend the benchmark

Use [V8 in the protocol](validation.md#v8-register-a-new-application) to evaluate a new application. Register the frozen encoder, benchmark, thresholds, privacy unit, label timing and human fallback before inspecting protected results. Report all attempted cohorts, including inconclusive cases. Keep site data and sensitive diagnostics private.
