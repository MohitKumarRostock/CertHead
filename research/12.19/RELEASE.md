<a id="joint-privacy-and-risk-certification-for-private-intervention"></a>

# When do shared mistakes rule out a second opinion?

**CertHead Research 12.19 · Research software `certhead-unified 0.1.0rc2`**

A service can ask a second source for help. If both sources often make the same mistakes, even the best rule for choosing between their answers can fail. This study combines the [CertHead v2.1.0 predictor](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) with a rule that limits what the request for help reveals.

A preliminary test considered 120 artificial lists of cases. It ruled out all permitted rules for 79 lists. The full calculation confirmed those exclusions. It found a working rule for 35 of the remaining 41 lists and ruled out every option for the other six. These counts cannot predict how often a service would benefit from help.

[Review protocol](https://mohitkumarrostock.github.io/CertHead/research-evaluation.html) · [Manuscript](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19.pdf) · [Interactive evidence](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-Explorer.html) · [Offline research kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) · [Source and checksums](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.19)

<a id="what-the-calculation-establishes"></a>

## What must a rule achieve?

Each case on a fixed list has two proposed answers. The service draws five cases independently, returning each case to the list before the next draw. An indicator marks each case as eligible or ineligible for help. A rule uses randomness to select one of the five positions for a call or to skip the call.

The recipient sees only the instruction. Consider changing the eligibility of just one position. Each possible instruction must be at most four times as likely after that change as before. The same limit applies in reverse.

A rule must keep the error rate below 20% both overall and among cases without a call. It must stay within the limits on calls and cost less than using either source alone. These requirements must hold for every correction to the reference answers that the study allows. Passing the preliminary test alone cannot establish that a rule meets all these requirements.

## Illustration with language models

Two FLAN-T5 models ranked three prepared responses to each of 15 artificial requests. Both models used reduced numerical precision. The models were both wrong on five requests in one presentation order and four in the other. Choosing between the answers leaves at least four errors in 15 cases. This exceeds the 20% limit.

Here the recipient sees five randomized messages and the resulting instruction. With the predictor and rule fixed, the factor of four applies to this combined observation when one assigned binary value changes. It does not cover prompts, returned text, model training or logs.

<a id="reproduction"></a>

## How can readers repeat the calculation?

The archive `CertHead-Phase-12.19-RC2.zip` includes three Python installation files called wheels, source code, tests, the manuscript, the interactive study and the evaluation materials. The following commands use CPython 3.12 or 3.13 in the top-level directory of the extracted kit.

```sh
python -ISB check.py --quick
python -ISB run.py pipeline
python -ISB check.py
```

The commands recalculate decisions from saved scores. To run the models again, the language-model guide identifies six additional files to obtain separately. The full kit supports installation without an internet connection. Readers can inspect the implementation in the separate wheel and source archive.

<a id="evidence-and-limitations"></a>

## Which results has the project checked?

The project tested two Python versions on a single Linux x86-64 computer. It compared the full records produced by the verifier and checked whether the previous version could be restored after an upgrade. An independent evaluator can register a new artificial case before execution using `evaluation/README.md`. The [source and proofs](https://github.com/MohitKumarRostock/CertHead/tree/research-12.19-rc2/research/12.19/kit) and [registration materials](https://github.com/MohitKumarRostock/CertHead/tree/research-12.19-rc2/research/12.19/evaluation) accompany the [archived study](https://mohitkumarrostock.github.io/CertHead/research/12.19/). An external review and a study in a working service require separate evidence. The calculation grants no permission to operate.

The [research software](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.19/CITATION.cff), [scientific paper](https://arxiv.org/abs/2612.36569v1) and [v2.1.0 predictor](https://doi.org/10.5281/zenodo.25585259) have separate citations. The Apache License 2.0 covers project code. CC BY 4.0 covers original documentation and teaching materials. Third-party notices apply to their respective components.

[Scientific findings](https://github.com/MohitKumarRostock/CertHead/blob/research-12.19-rc2/research/12.19/RELEASE.md) · [Checksums](https://github.com/MohitKumarRostock/CertHead/blob/research-12.19-rc2/research/12.19/SHA256SUMS) · [Citation](https://github.com/MohitKumarRostock/CertHead/blob/research-12.19-rc2/research/12.19/CITATION.cff) · [Attribution](https://github.com/MohitKumarRostock/CertHead/blob/research-12.19-rc2/research/12.19/kit/THIRD_PARTY.md)

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
