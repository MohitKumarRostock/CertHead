<a id="joint-privacy-and-risk-certification-for-private-intervention"></a>

<a id="when-do-shared-mistakes-rule-out-a-second-opinion"></a>

# Limits on error reduction when two sources make the same mistakes

**CertHead · Joint privacy and risk certification for trustworthy AI**

**CertHead Research 12.19 · Research software `certhead-unified 0.1.0rc2`**

A service that selects between two proposed answers must fail whenever both answers are incorrect. The proportion of cases in which both sources err therefore sets a lower bound on the error rate of any selection rule. The study combines the [CertHead v2.1.0 predictor](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) with a rule for consulting a second source. The rule must also limit what the consultation reveals about an individual case.

In a preliminary test on 120 synthetic lists of cases, the necessary conditions excluded all permitted rules for 79 lists. The full calculation confirmed these 79 exclusions. Of the remaining 41 lists, 35 admitted a rule that met every requirement and six did not. These counts characterize the test cases. They provide no estimate of the benefit of a second source in an operating service.

[Review protocol](https://mohitkumarrostock.github.io/CertHead/research-evaluation.html) · [Manuscript](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19.pdf) · [Interactive evidence](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-Explorer.html) · [Offline research kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) · [Source and checksums](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.19)

<a id="what-the-calculation-establishes"></a>

<a id="what-must-a-rule-achieve"></a>

## Decision rule, observable information and requirements

Each case in a fixed population has two proposed answers. For each decision, the service draws five cases independently with replacement. A binary indicator specifies whether each case is eligible for a consultation with the second source. A randomized rule can select one of the five positions for a consultation, called a **call**, or make no call.

The recipient sees only the instruction identifying the selected position or stating that no call occurs. If the eligibility of one position changes, the probability of any given instruction must increase by no more than a factor of four. The same bound applies in the reverse direction.

The error rate must remain below 20% both overall and among cases without a call. The rule must also meet the limits on calls and cost less than each source used alone. All requirements must hold for every correction of the reference answers allowed in the study.

For equally weighted lists of at most 5,000 cases with fixed reference answers, the largest fraction of shared errors compatible with a solution is **342/1,801** under the specified prices and limits on calls. In the example with 1,801 cases, a rule satisfies the requirements at 342 shared errors. Changing one case from two correct answers to two incorrect answers raises the count to 343. Every permitted rule then fails.

## Illustration with language models

Two FLAN-T5 models ranked three prepared responses to each of 15 synthetic requests. Both models used reduced numerical precision. The models made five shared errors in one presentation order and four in the other. Even the lower count implies an error rate of at least 4/15 for any choice between their answers. This exceeds the 20% limit.

In this experiment, the recipient observes five randomized messages and the resulting instruction. With the predictor and rule held fixed, the factor of four applies to the probability of each observable event when one assigned binary value changes. This guarantee excludes training records, prompts, answer text and logs.

<a id="what-evidence-would-a-service-operator-need"></a>

## Evidence for comparing suppliers

A comparison of suppliers requires results from both suppliers on the same requests. Separate accuracy estimates cannot establish the frequency of shared errors. If these errors alone violate the limit, a different rule for selecting the supplier cannot meet the requirement. The operator would need another source of evidence or a different method of producing answers.

<a id="reproduction"></a>

<a id="how-can-readers-repeat-the-calculation"></a>

## Reproduction from recorded scores

The archive `CertHead-Phase-12.19-RC2.zip` includes three Python installation files called wheels, source code, tests, the manuscript, the interactive study and the evaluation materials. The following commands use CPython 3.12 or 3.13 in the top-level directory of the extracted kit.

```sh
python -ISB check.py --quick
python -ISB run.py pipeline
python -ISB check.py
```

The commands recompute decisions from recorded scores. The language-model guide identifies six additional files needed to repeat model inference. The complete kit supports offline installation. The separate wheel and source archive permit inspection of the implementation.

<a id="evidence-and-limitations"></a>

<a id="which-results-has-the-project-checked"></a>

## Scope of verification

The project compared complete verification records for two Python versions on a single Linux x86-64 computer. The tests also covered recovery of the prior software environment. An independent evaluator can specify a synthetic case before execution using `evaluation/README.md`. The [source and proofs](https://github.com/MohitKumarRostock/CertHead/tree/research-12.19-rc2/research/12.19/kit) and [registration materials](https://github.com/MohitKumarRostock/CertHead/tree/research-12.19-rc2/research/12.19/evaluation) accompany the [archived study](https://mohitkumarrostock.github.io/CertHead/research/12.19/). External review and validation in an operating service require separate evidence. Verification grants no permission to operate.

The [research software](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.19/CITATION.cff), [scientific paper](https://arxiv.org/abs/2612.36569v1) and [v2.1.0 predictor](https://doi.org/10.5281/zenodo.25585259) have separate citations. The Apache License 2.0 covers project code. CC BY 4.0 covers original documentation and teaching materials. Third-party notices apply to their respective components.

[Scientific findings](https://github.com/MohitKumarRostock/CertHead/blob/research-12.19-rc2/research/12.19/RELEASE.md) · [Checksums](https://github.com/MohitKumarRostock/CertHead/blob/research-12.19-rc2/research/12.19/SHA256SUMS) · [Citation](https://github.com/MohitKumarRostock/CertHead/blob/research-12.19-rc2/research/12.19/CITATION.cff) · [Attribution](https://github.com/MohitKumarRostock/CertHead/blob/research-12.19-rc2/research/12.19/kit/THIRD_PARTY.md)

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
