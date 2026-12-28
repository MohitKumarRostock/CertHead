# Joint privacy and risk certificates for trustworthy language-model services

**CertHead · Phase 12.0 · Public research report · 28 December 2026**

Can a language service keep a request local, ask for human review when necessary and limit failures among the requests left without review? This study combines a private review instruction, a check of the evidence supporting each response and a separate statistical decision on service performance.

[Read the report](CertHead-Phase-12.0.pdf) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) · [Download the research kit](https://github.com/MohitKumarRostock/CertHead/raw/main/research/language-services/CertHead-Phase-12.0-Kit.zip) · [Inspect the replay](replay/README.md) · [Citation](CITATION.bib)

This is an experimental extension. The [stable CertHead v2.1.0 release](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) covers prediction heads for classification and bounded regression. Its package, interface and guarantees remain unchanged.

## What did the assessments establish?

The workload limit was 20% of requests. The risk limit was 5% of requests left without review. An unanswered request that bypasses review counts as a failure.

| Recorded experiment | Draws | Reviews | Failures among unreviewed | Decision |
| --- | ---: | ---: | ---: | --- |
| Verified date and citation under simulated retrieval faults | 1,000 | 160 | 17 of 840 | Approved for that laboratory law |
| Complete procedure sections with MiniLM | 2,000 | 387 | 37 of 1,613 | Approval withheld |
| Same method with savings required over both alternatives | 2,000 | 358 | 38 of 1,642 | Approval withheld |

Direct extraction gave the same answers as the approved date service. In the second study, the verifier already held a complete mapping from known tasks to source sections. Direct lookup recovered 1,620 of 1,733 responses. Limiting the search to MiniLM's five highest-ranked headings recovered 1,539. Giving each task equal weight required 18.58% expected review for MiniLM. Giving each manual equal weight raised it to 20.29%. The interactive study explores this dependence without changing the recorded decisions.

The report also shows when even perfect error identification cannot rescue fixed proposals through private referral. It presents separate results for a missing-link task and for support citations. No assessment was repeated to seek approval.

## How can a reader check the results?

The extracted research kit contains the report, its LaTeX source, a standalone browser experiment, the public replay and an optional reconstruction from the specified manuals and encoder. Opening `index.html` in the extracted directory starts the offline edition. The replay uses Python 3.12 and the standard library. The following commands run in the extracted directory or in the repository's research/language-services directory.

```sh
python3 -IB replay/replay.py
python3 -IB replay/test_replay.py
python3 -IB replay/replay.py --json
```

A successful check reproduces all three recorded decisions, including the two refusals. It issues no new certificate. The original simulated draws are public for reproducibility. Publishing such records for a confidential service would disclose information outside the stated privacy model.

## What is protected?

The coordinator observes one randomized review instruction in a fixed slot. The likelihood ratio across complete local states is at most 7.38. A separate private decision protects replacement of one assessment row at ratio 8/3. Section 7 describes the conditions under which a single observer can see both. No guarantee covers exposed answer text, timing, identities, arbitrary repeated interactions or a model's training history.

The source checks concern specified sections. They do not assess the meaning of generated advice, the quality of human corrections or the operational privacy of a live system. Reported costs are illustrative. Independent expert and industrial validation remain open.

## Research record and reuse

The [report](CertHead-Phase-12.0.pdf) identifies the research questions, mathematical assumptions, evidence and limitations. The [source study](source-study/README.md) identifies the optional inputs and reconstruction procedure. The project used AI assistance for research, implementation and writing. The consolidated report has not undergone external peer review.

The [project notice](NOTICE) identifies the underlying work and third-party sources. The project distributes original code under Apache-2.0 and original documentation under CC BY 4.0. The archive excludes raw manual text, third-party model weights and customer records. For scientific feedback, the [project discussions](https://github.com/MohitKumarRostock/CertHead/discussions) are public. Private records, logs and unpublished assessment draws should stay with their custodian.
