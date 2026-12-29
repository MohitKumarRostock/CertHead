# Joint privacy and risk certification for trustworthy AI

**Public research candidate · Phase 12.20 · 29 December 2026**

The [Phase 12.19 research software](https://mohitkumarrostock.github.io/CertHead/research/12.19/) connects the stable predictor with a private intervention and a separate calculation that verifies the resulting evidence. The archived version is `certhead-unified 0.1.0rc2`. The stable software retains version 2.1.0.

[Review protocol](https://mohitkumarrostock.github.io/CertHead/research-evaluation.html) · [Manuscript](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19.pdf) · [Interactive evidence](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-Explorer.html) · [Offline research kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) · [Source and checksums](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.19)

## Decision and observation

Suppose two procedures propose an answer to each case. A rule may select one of five positions for an intervention or skip. An observer sees this instruction. When one eligibility bit changes, the probability of any instruction may increase by at most a factor of four in either direction. The rule must also limit overall error and error among uncalled cases, observe the capacity limits and improve on each procedure used alone after charges. These requirements apply to a specified finite register and every allowed change to the recorded reference answers.

The preliminary calculation checks necessary conditions on each eligibility map. It can exclude the whole family. An unresolved result requires full assessment. On 120 artificial registers, exact optimization confirmed all 79 preliminary exclusions. Of the remaining 41, six were infeasible and 35 feasible.

## Illustration with language models

Two quantized FLAN-T5 models ranked three fixed responses. The stable predictor estimated primary error. In this illustration, the observer sees five randomized messages and a subsequent instruction derived from those messages. Changing one assigned bit gives a probability factor of four for that observation. Fitting records, prompts, answer text and logs are outside its scope.

Both answers were wrong on five of 15 assessment requests in the original presentation and four in the second. Either count rules out an error rate below one fifth. Each presentation used the same cases. These results concern a restricted choice among replies. They supply no population bound for free-form generation.

## Reproducibility and independent review

The [offline kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) contains three pinned wheels, editable sources, proofs, tests and the stored evidence. A clean extraction with CPython 3.12 or 3.13 supports the following commands without installation.

```sh
python -ISB check.py --quick
python -ISB run.py pipeline
python -ISB check.py
```

The browser shows stored evidence. The Python commands recompute the findings from stored scores. Fresh model execution requires separate local files. Internal checks cover one Linux host. Independent review and prospective service validation remain open. The [review protocol](evaluation/README.md) records expectations before execution and retains any disagreement.

[Earlier research](../12.5/README.md) · [Stable prediction requirements](../../docs/certificates.md) · [Citation and reuse](../../docs/citation.md)

## Contents of this release

[Source tree](kit/source) · [Preserved kit](kit) · [Release notes](RELEASE.md) · [Checksums](SHA256SUMS) · [Internal qualification](qualification) · [Third-party materials](kit/THIRD_PARTY.md)

The archive preserves the preparation record and original identifiers. Phase 12.20 publishes those exact files for evaluation. The ZIP is the reference for reproduction. The project trials in the qualification directory are internal rehearsals. The coordinator's blank intake ledger is intended for private use only.
