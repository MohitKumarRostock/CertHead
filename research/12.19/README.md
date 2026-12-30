<a id="joint-privacy-and-risk-certification-for-trustworthy-ai"></a>

<a id="when-do-shared-mistakes-rule-out-a-second-opinion"></a>

# Limits on error reduction when two sources make the same mistakes

**CertHead · Joint privacy and risk certification for trustworthy AI**

**Research software RC2 · `certhead-unified 0.1.0rc2` · 29 December 2026**

A service that selects between two proposed answers must fail whenever both answers are incorrect. The proportion of shared errors therefore sets a lower bound on the error rate of every selection rule. The [RC2 study](https://mohitkumarrostock.github.io/CertHead/research/12.19/) identifies conditions under which no permitted rule can meet all requirements. The language-model experiment uses the [v2.1.0 predictor](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0).

[Review protocol](https://mohitkumarrostock.github.io/CertHead/research-evaluation.html) · [Manuscript](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19.pdf) · [Interactive evidence](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-Explorer.html) · [Offline research kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) · [Source and checksums](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.19)

<a id="decision-and-observation"></a>

<a id="what-can-the-service-decide-and-what-can-the-recipient-see"></a>

## Decision rule and privacy requirement

Each case in a fixed population has two proposed answers. For each decision, the service draws five cases independently with replacement. A binary indicator specifies whether each case is eligible for a consultation with the second source. A randomized rule can select one of the five positions for a consultation, called a **call**, or make no call.

The recipient sees only the instruction identifying the selected position or stating that no call occurs. If the eligibility of one position changes, the probability of any given instruction must increase by no more than a factor of four. The same bound applies in the reverse direction.

The error rate must remain below 20% both overall and among cases without a call. The rule must also meet the limits on calls and cost less than each source used alone. All requirements must hold for every correction of the reference answers allowed in the study.

<a id="how-often-can-the-preliminary-test-rule-out-every-option"></a>

## Necessary conditions for a feasible rule

For each assignment of eligibility, the preliminary test evaluates conditions that every successful rule must satisfy. If every assignment violates a necessary condition, no permitted rule can succeed. Otherwise a full calculation is needed.

The preliminary test excluded all permitted rules for 79 of 120 synthetic lists of cases. The full calculation confirmed all 79 exclusions. Of the remaining 41 lists, 35 admitted a rule that met every requirement and six did not.

For equally weighted lists of at most 5,000 cases with fixed reference answers, the largest fraction of shared errors compatible with a solution is **342/1,801** under the specified prices and limits on calls. In the example with 1,801 cases, a rule satisfies the requirements at 342 shared errors. Changing one case from two correct answers to two incorrect answers raises the count to 343. Every permitted rule then fails.

## Illustration with language models

Two FLAN-T5 models ranked three prepared responses to each of 15 synthetic requests. Both models used reduced numerical precision. A predictor estimated the probability that the first model would select an incorrect response.

In this experiment, the recipient observes five randomized messages and the resulting instruction. With the predictor and rule held fixed, the factor of four applies to the probability of each observable event when one assigned binary value changes. This guarantee excludes training records, prompts, answer text and logs.

The models made five shared errors in one presentation order and four in the other. Even the lower count implies an error rate of at least 4/15 for any choice between their answers. This exceeds the 20% limit. The result concerns these prepared responses and does not establish a population error bound for newly generated answers.

<a id="which-information-matters-when-comparing-suppliers"></a>

## Evidence for comparing suppliers

A comparison of suppliers requires results from both suppliers on the same requests. Separate accuracy estimates cannot establish the frequency of shared errors. If these errors alone violate the limit, a different rule for selecting the supplier cannot meet the requirement. The operator would need another source of evidence or a different method of producing answers.

<a id="reproducibility-and-independent-review"></a>

<a id="how-can-another-team-check-the-findings"></a>

## Reproduction from recorded scores

The [offline kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) includes three Python installation files called wheels, source code, proofs, tests and recorded results. The commands below run from the top level of a freshly extracted kit with CPython 3.12 or 3.13. They need no installation.

```sh
python -ISB check.py --quick
python -ISB run.py pipeline
python -ISB check.py
```

The browser displays recorded results. The commands recompute decisions from saved scores. Repeating model inference requires additional local files. The project tested the software on one Linux computer. Reproduction by an independent team and assessment on future requests require separate evidence. The [review protocol](evaluation/README.md) describes how to record a prediction before running the software and how to report a disagreement.

[When reference answers may be wrong](../12.5/README.md) · [RC3 study](../12.26/README.md) · [Prediction with an existing feature extractor](../../docs/certificates.md) · [Privacy, risk and cost in v2.2.0](../../docs/joint.md) · [Citation and reuse](../../docs/citation.md)

## Contents of this release

[Source code](kit/source) · [Research kit](kit) · [Scientific findings](RELEASE.md) · [Checksums](SHA256SUMS) · [Software tests](qualification) · [Third-party materials](kit/THIRD_PARTY.md)

The ZIP archive contains the software and inputs used for the calculations. The test records describe the project’s own checks. Evaluators and coordinators exchange completed forms and assessment records privately.
