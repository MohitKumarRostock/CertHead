# Joint privacy and risk certification for private intervention

**CertHead Research 12.19 · Research software `certhead-unified 0.1.0rc2`**

The experiment combines the [CertHead v2.1.0 predictor](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) with a private decision about seeking assistance. On 120 artificial registers, a preliminary test ruled out the entire family of permitted interventions in 79 cases. Exact optimization confirmed all 79 exclusions. Among the other 41 registers, 35 admitted a feasible rule and six did not. These counts describe the test cases. They cannot estimate how often a service will benefit from intervention.

[Review protocol](https://mohitkumarrostock.github.io/CertHead/research-evaluation.html) · [Manuscript](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19.pdf) · [Interactive evidence](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-Explorer.html) · [Offline research kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) · [Source and checksums](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.19)

## What the calculation establishes

A service draws five cases independently with replacement from a finite register. A randomized instruction selects at most one position for intervention. Changing one eligibility indicator may increase the probability of each instruction by at most a factor of four in either direction.

The service must meet its capacity limits, keep error below 20% both overall and among cases without a call, and cost less than each procedure used alone. The requirements apply to every permitted change to the reference answers. A rule that passes the preliminary test still requires a full assessment.

## Illustration with language models

Two quantized FLAN-T5 models ranked three fixed responses to each of 15 artificial requests. Both models were wrong on five requests in one presentation order and four in the other. Selecting between their answers cannot remove these shared errors. Either count rules out the proposed error limit.

With the fitted predictor and rule fixed, the privacy factor of four covers five randomized messages and the instruction derived from them when one assigned bit changes. The comparison excludes prompts, returned text, model fitting and logs.

## Reproduction

The archive `CertHead-Phase-12.19-RC2.zip` includes three versioned wheels, source code, tests, the manuscript, the interactive study and the evaluation materials. The following commands use CPython 3.12 or 3.13 in the top-level directory of the extracted kit.

```sh
python -ISB check.py --quick
python -ISB run.py pipeline
python -ISB check.py
```

The commands recompute decisions from stored scores. The language-model guide describes how to run inference locally with six separately obtained files. The complete kit supports an offline installation. The standalone wheel and source archive allow inspection of the implementation.

## Evidence and limitations

The project tested two Python versions on one Linux x86-64 host, checked upgrades and restoration of the previous version, and compared complete verification receipts. An independent evaluator can register a new artificial case before execution using `evaluation/README.md`. The [source and proofs](https://github.com/MohitKumarRostock/CertHead/tree/research-12.19-rc2/research/12.19/kit) and [registration materials](https://github.com/MohitKumarRostock/CertHead/tree/research-12.19-rc2/research/12.19/evaluation) accompany the [archived study](https://mohitkumarrostock.github.io/CertHead/research/12.19/). The reported tests establish neither independent replication nor service validation. No assessment authorizes operation.

The [research software](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.19/CITATION.cff), [scientific paper](https://arxiv.org/abs/2612.36569v1) and [v2.1.0 predictor](https://doi.org/10.5281/zenodo.25585259) have separate citations. The Apache License 2.0 covers project code. CC BY 4.0 covers original documentation and teaching materials. Third-party notices apply to their respective components.

[Scientific findings](https://github.com/MohitKumarRostock/CertHead/blob/research-12.19-rc2/research/12.19/RELEASE.md) · [Checksums](https://github.com/MohitKumarRostock/CertHead/blob/research-12.19-rc2/research/12.19/SHA256SUMS) · [Citation](https://github.com/MohitKumarRostock/CertHead/blob/research-12.19-rc2/research/12.19/CITATION.cff) · [Attribution](https://github.com/MohitKumarRostock/CertHead/blob/research-12.19-rc2/research/12.19/kit/THIRD_PARTY.md)

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
