# Joint privacy and risk certification for trustworthy AI

**Research software RC2 · `certhead-unified 0.1.0rc2` · 29 December 2026**

Can a service improve on two procedures used separately when it can ask for help on at most one case in five? The [RC2 study](https://mohitkumarrostock.github.io/CertHead/research/12.19/) identifies situations in which no permitted rule can meet the privacy, error and cost requirements. The experiment uses the [v2.1.0 predictor](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0).

[Review protocol](https://mohitkumarrostock.github.io/CertHead/research-evaluation.html) · [Manuscript](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19.pdf) · [Interactive evidence](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-Explorer.html) · [Offline research kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) · [Source and checksums](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.19)

## Decision and observation

Two procedures propose answers for each case in a fixed register. Five independent draws with replacement form a batch. A rule can select one position for intervention or skip the call. Each case has a binary indicator of eligibility.

The observer sees the instruction. For two inputs that differ in one eligibility indicator, the probability of each instruction under either input must be at most four times its probability under the other. Overall error and error among cases without a call must each be strictly below 20%. The rule must also meet the capacity limits and cost less than either procedure used alone. The assessment covers every permitted change to the reference answers.

A preliminary test examines necessary conditions for each way of assigning eligibility. If the test excludes every assignment, the family is infeasible. Other cases require a full assessment. On 120 artificial registers, exact optimization confirmed all 79 preliminary exclusions. Of the remaining 41 registers, 35 admitted a feasible rule and six did not.

A shared error occurs when both procedures give the wrong answer. Under the study’s intervention, capacity and price assumptions, the largest feasible share of shared errors for fixed reference answers and registers of at most 5,000 cases is 342/1,801. In the 1,801-case example, replacing one correct agreement with a shared error increases the count from 342 to 343 and makes the requirements infeasible.

## Illustration with language models

Two quantized FLAN-T5 models each ranked three fixed responses. A prediction model estimated the probability of a primary error. The observer in this experiment saw five randomized messages and the instruction derived from them. With the predictor and decision rule fixed, the same factor of four applies to that observation when one assigned bit changes. The result excludes fitting records, prompts, response text and logs.

The two models were both wrong on five of 15 artificial assessment requests in one presentation order and four in the other. A rule that selects between their answers cannot correct a shared error. Even the smaller count implies an error rate of at least 4/15, above 20%. The two presentations used the same cases. This experiment gives no population risk bound for free-form generation.

## Reproducibility and independent review

The [offline kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) contains three versioned Python wheels, source files, proofs, tests and recorded evidence. The commands run from a clean extraction with CPython 3.12 or 3.13 and require no installation.

```sh
python -ISB check.py --quick
python -ISB run.py pipeline
python -ISB check.py
```

The browser displays stored results. The commands recompute decisions from recorded scores. Running the models again requires separate local files. The project tested the software on one Linux host. These checks establish neither external replication nor prospective service performance. The [review protocol](evaluation/README.md) provides a procedure for recording predictions before execution and retaining any disagreements.

[Risk under imperfect reference information](../12.5/README.md) · [RC3 study](../12.26/README.md) · [Fixed-encoder prediction](../../docs/certificates.md) · [Joint assessment in v2.2.0](../../docs/joint.md) · [Citation and reuse](../../docs/citation.md)

## Contents of this release

[Source code](kit/source) · [Research kit](kit) · [Scientific findings](RELEASE.md) · [Checksums](SHA256SUMS) · [Software tests](qualification) · [Third-party materials](kit/THIRD_PARTY.md)

The ZIP archive identifies the software and inputs for reproduction. The qualification records describe tests by the project team. Completed evaluation forms and the coordinator’s intake records belong in a private return channel.
