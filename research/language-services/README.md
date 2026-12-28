# Joint privacy and risk certificates for trustworthy language-model services

**CertHead · Phase 12.0 · Public research report · 28 December 2026**

How can a language service limit what a request for human review reveals while controlling the probability of failure among unreviewed requests?

CertHead assesses a fixed service under a specified distribution of requests. The assessment identifies the evidence an answer must contain, the information each observer receives and the conditions for approval.

[Read the report](CertHead-Phase-12.0.pdf) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) · [Download the research kit](https://github.com/MohitKumarRostock/CertHead/raw/main/research/language-services/CertHead-Phase-12.0-Kit.zip) · [Inspect the replay](replay/README.md) · [Citation](CITATION.bib)

This is an experimental extension. The [stable CertHead v2.1.0 release](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) covers prediction heads for classification and bounded regression. Its package, interface and guarantees remain unchanged.

## What does the coordinator learn?

The service keeps the request and answer local. An external coordinator sees one randomized instruction at a scheduled time. It indicates whether to reserve human review. The coordinator does not see the request, response, identity, retrieval traffic or subsequent handling.

For either instruction, its probability in one local state is at most **7.38 times** its probability in any other state in the same time slot. A state includes the request, the proposed answer and the result of the evidence check.

## Which risks does the service assess?

**Review workload.** The expected fraction of requests sent for review must be at most **20%**. An individual batch can exceed that fraction.

**Failure without review.** Among requests that receive no review, the probability of an incorrect, incomplete or withheld answer must be at most **5%**. A withheld answer counts as a failure if nobody reviews it.

These limits belong to the research study. They give no assurance about the outcome of human review.

## How does the assessment reach a decision?

The assessment plan specifies the service, the reference used to check answers and the sampling procedure before any requests are drawn. The assessor observes independent requests and releases one decision. Replacing one assessment record can change the probability of either decision by a factor of at most **8/3**.

If any required condition fails, the probability of approval is at most **5%** for that fixed assessment under its sampling assumptions. This probability concerns the statistical decision. The failure rate above concerns unreviewed requests. Section 7 of the report gives the additional assumptions needed when one observer sees both the instruction and the decision.

## What do the laboratory examples illustrate?

The examples use public sources and simulated requests. An assessment can withhold approval even when the observed rates fall below the limits. No decision authorized deployment.

| Recorded experiment | Draws | Reviews | Failures among unreviewed | Decision |
| --- | ---: | ---: | ---: | --- |
| Verified date and citation under simulated retrieval faults | 1,000 | 160 | 17 of 840 | Approved under the specified simulation |
| Complete procedure sections using the MiniLM sentence encoder | 2,000 | 387 | 37 of 1,613 | Approval withheld |
| Same method with savings required over both alternatives | 2,000 | 358 | 38 of 1,642 | Approval withheld |

The date service used a fixed publication index, uniform requests and an 8% simulated retrieval fault rate. Direct extraction gave the same answers. In the procedure example, the verifier already held a mapping from known tasks to required sections. Direct lookup recovered 1,620 of 1,733 complete responses. Restricting the search to the five highest-ranked headings from MiniLM recovered 1,539.

The expected review rate for the service using MiniLM was 18.58% when all task and manual pairs had equal weight. Giving each manual equal weight and then sampling uniformly within it raised the rate to 20.29%. The interactive illustration varies this distribution. The two recorded assessments remain fixed.

The report also asks when a review rule with perfect information about errors could meet the limits without changing the proposed answers. The examples concern missing links between source sections and the relevance of support citations.

## Which conclusions require further evidence?

The source checks concern specified sections. They do not assess the meaning of generated advice, the quality of human corrections or the operational privacy of a live system. Reported costs are illustrative. Independent expert and industrial validation remain open.

## How can a reader check the results?

The extracted research kit contains the report, its LaTeX source, a standalone browser experiment, the public replay and an optional reconstruction from the specified manuals and encoder. Opening `index.html` in the extracted directory starts the offline edition. The replay uses Python 3.12 and the standard library. The following commands run in the extracted directory or in the repository's research/language-services directory.

```sh
python3 -IB replay/replay.py
python3 -IB replay/test_replay.py
python3 -IB replay/replay.py --json
```

A successful check reproduces all three recorded decisions, including the two refusals. Reproduction cannot issue a certificate. The original simulated draws are public for reproducibility. Publishing such records for a confidential service would disclose information outside the stated privacy model.

## Research record and reuse

The [report](CertHead-Phase-12.0.pdf) gives the mathematical assumptions and proofs. The [archived release](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.0) preserves the research record. The [source study](source-study/README.md) identifies the optional inputs and reconstruction procedure. The project used AI assistance for research, implementation and writing. The consolidated report has not undergone external peer review.

The [project notice](NOTICE) identifies the underlying work and third-party sources. The project distributes original code under Apache-2.0 and original documentation under CC BY 4.0. The archive excludes raw manual text, third-party model weights and customer records. For scientific feedback, the [project discussions](https://github.com/MohitKumarRostock/CertHead/discussions) are public. Private records, logs and unpublished assessment draws should stay with their custodian.
