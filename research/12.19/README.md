<a id="joint-privacy-and-risk-certification-for-trustworthy-ai"></a>

# When do shared mistakes rule out a second opinion?

**CertHead · Joint privacy and risk certification for trustworthy AI**

**Research software RC2 · `certhead-unified 0.1.0rc2` · 29 December 2026**

If two sources give the wrong answer to the same question, choosing between them cannot correct the mistake. How often can that happen before every rule for requesting help fails? The [RC2 study](https://mohitkumarrostock.github.io/CertHead/research/12.19/) examines that limit. Its experiment uses the [v2.1.0 predictor](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). When either answer could be selected, the fraction of cases in which both are wrong sets a lower bound on the error rate.

[Review protocol](https://mohitkumarrostock.github.io/CertHead/research-evaluation.html) · [Manuscript](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19.pdf) · [Interactive evidence](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-Explorer.html) · [Offline research kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) · [Source and checksums](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.19)

<a id="decision-and-observation"></a>

## What can the service decide, and what can the recipient see?

Each case on a fixed list has two proposed answers. The service draws five cases independently, returning each case to the list before the next draw. An indicator marks each case as eligible or ineligible for help. A rule uses randomness to select one of the five positions for a call or to skip the call.

The recipient sees only the instruction. Consider changing the eligibility of just one position. Each possible instruction must be at most four times as likely after that change as before. The same limit applies in reverse.

A rule must keep the error rate below 20% overall and below 20% among cases without a call. It must respect the limits on calls and cost less than using either source alone. These requirements apply to every correction of the reference answers allowed in the study.

## How often can the preliminary test rule out every option?

For each way to assign eligibility, a preliminary test checks conditions that any successful rule must meet. If every assignment fails, the search can stop. Otherwise a full calculation is needed.

The preliminary test ruled out every option for 79 of 120 artificial lists of cases. The full calculation confirmed all 79 exclusions. Of the remaining 41 lists, 35 allowed a rule that met every requirement and six did not.

Under the study’s assumptions about calls, capacity and prices, the highest rate of joint errors compatible with any solution is **342/1,801**. This result assumes fixed reference answers and lists of at most 5,000 cases. On the example list of 1,801 cases, changing one case from two correct answers to two wrong ones raises the count to 343. No permitted rule then works.

## Illustration with language models

Two FLAN-T5 models ranked three prepared responses to each request. Both models used reduced numerical precision. A predictor estimated how likely the first model was to make a mistake.

In this experiment, the recipient could see five randomized messages as well as the instruction based on them. With the predictor and rule held fixed, changing one assigned binary value still gives a factor of four for this combined observation. This comparison leaves out training records, prompts, response text and logs.

On the same 15 artificial requests, the two models were both wrong five times in one presentation order and four times in the other. Even four shared mistakes force an error rate of at least 4/15, above the 20% limit. These counts cannot establish a population error bound for newly generated answers.

## Which information matters when comparing suppliers?

An operator comparing two suppliers needs paired results on the same requests. Their individual accuracy scores cannot establish how often both fail together. If that overlap alone breaches the error limit, changing which supplier receives a call cannot solve the problem. The operator would need a different source of evidence or a different way to answer.

<a id="reproducibility-and-independent-review"></a>

## How can another team check the findings?

The [offline kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) includes three Python installation files called wheels, source code, proofs, tests and recorded results. The commands below run from the top level of a freshly extracted kit with CPython 3.12 or 3.13. They need no installation.

```sh
python -ISB check.py --quick
python -ISB run.py pipeline
python -ISB check.py
```

The browser shows saved results. The commands recalculate the decisions from saved scores. Running the models again requires additional local files. The project tested the software on one Linux computer. External replication and performance on future requests remain open questions. The [review protocol](evaluation/README.md) explains how to record a prediction before running the software and how to report a disagreement.

[When reference answers may be wrong](../12.5/README.md) · [RC3 study](../12.26/README.md) · [Prediction with an existing feature extractor](../../docs/certificates.md) · [Privacy, risk and cost in v2.2.0](../../docs/joint.md) · [Citation and reuse](../../docs/citation.md)

## Contents of this release

[Source code](kit/source) · [Research kit](kit) · [Scientific findings](RELEASE.md) · [Checksums](SHA256SUMS) · [Software tests](qualification) · [Third-party materials](kit/THIRD_PARTY.md)

The ZIP archive contains the software and inputs used for the calculations. The test records describe the project’s own checks. Evaluators and coordinators exchange completed forms and assessment records privately.
