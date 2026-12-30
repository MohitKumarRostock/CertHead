# Citation and reuse

The software citation identifies the implementation used to obtain a result. The research citation credits the mathematical framework. Studies that rely on both the software and the theory should cite both sources.

<a id="credit-the-software"></a>

## Software versions

**Mohit Kumar (2026).** *CertHead: Joint privacy and risk certification for trustworthy AI systems* (Version 2.2.0) [Computer software]. [Software distribution](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) · [Python package](https://pypi.org/project/certhead-ai/2.2.0/).

A [joint assessment](joint.md) should identify the version, the distribution file used, the case, the observation agreement, the resulting record and the verification outcome. The v2.1.0 DOI applies only to the earlier version.

**Mohit Kumar (2026).** *CertHead: Private prediction and risk certificates for fixed encoders* (Version 2.1.0) [Computer software]. Zenodo. [https://doi.org/10.5281/zenodo.25585259](https://doi.org/10.5281/zenodo.25585259).

The digital object identifier (DOI) above identifies [CertHead 2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). Cite this DOI for results obtained with version 2.1.0. The [Zenodo archive](https://zenodo.org/records/25585259) preserves the code and the evidence released on 23 December 2026.

The [all-versions DOI](https://doi.org/10.5281/zenodo.25585258) points to the latest archived version. It is suitable for citing the project as a whole.

The repository provides [machine-readable citation metadata](https://github.com/MohitKumarRostock/CertHead/blob/main/CITATION.cff) and [BibTeX entries for the software and paper](https://github.com/MohitKumarRostock/CertHead/blob/main/CITATION.bib).

<a id="credit-the-scientific-work"></a>

## Scientific foundations

**Mohit Kumar and Somayeh Kargaran (2026).** [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). arXiv:2612.36569v1. [Preprint DOI](https://doi.org/10.48550/arXiv.2612.36569).

The [research repository](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc) records the experiments reported in the paper. The [scientific foundations](foundations.md) explain the assumptions behind the risk bounds in the paper and the guarantees that CertHead computes for fixed evaluation sets.

## Joint privacy and risk certification

**CertHead project (2026).** [*Qualification of joint privacy and risk assessments under incomplete evidence*](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26.pdf). Phase 12.26. [Joint certification for decision services](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25.pdf) · [Research software 0.1.0rc3](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.26) · [Citation metadata](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/CITATION.cff)

**CertHead project (2026).** [*Joint privacy and risk certification for trustworthy AI. Necessary conditions for private intervention and verification of a consolidated research implementation*](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19.pdf). Research software 0.1.0rc2. [Research software 0.1.0rc2](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.19) · [Citation metadata](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.19/CITATION.cff)

The two research studies use different software and evaluation protocols. The [release guide](releases.md) identifies the inputs and calculators for each study.

**CertHead project (2026).** [*Joint Privacy and Risk Certification for Trustworthy AI*](https://mohitkumarrostock.github.io/CertHead/research/12.5/). [Research Release 12.5, 29 December 2026](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5-r1). [Research kit](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.5) · [BibTeX](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.5/CITATION.bib) · [Original 12.5 release](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5)

The report derives exact risk bounds under imperfect reference information and gives conditions for a separate statistical assessment of a fixed service.

## Research on language-model services

**CertHead (2026).** [*Joint Privacy and Risk Certificates for Trustworthy Language-Model Services*](https://mohitkumarrostock.github.io/CertHead/language-services/). CertHead research series, Phase 12.0. [Project report](https://mohitkumarrostock.github.io/CertHead/language-services/CertHead-Phase-12.0.pdf) · [Research record](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.0) · [BibTeX](https://github.com/MohitKumarRostock/CertHead/blob/main/research/language-services/CITATION.bib)

This report concerns the information revealed by a request for human review and a separate decision on service performance. A result from this study should identify the service, the distribution of requests, the required evidence and the assessment decision. The study does not extend the privacy guarantee for an instruction to the text of an answer.

<a id="describe-a-result-precisely"></a>

## Evidence needed to reproduce a result

A reader should be able to identify the evaluated model, the data covered by the result and the sources of uncertainty.

- Describe the prediction task, fixed encoder, target range, decision rule and reference model. Identify the software version.
- For each privacy guarantee, specify what can change in the input, what information the software releases and the privacy budget.
- Give the planned and observed size of each evaluation set. State which records the bounds cover, which source of randomness determines their coverage probability and which conditions were simulated.
- Include the evidence identifier and cite the dataset provider, software and research.

The following example describes the included wind study.

> We used CertHead 2.1.0 to verify five model selection decisions from the v2.0 wind study. The study used ENGIE turbine measurements distributed by OpenOA and simulated delays in the availability of measured power values. In each period, the selected model met all nine requirements. For the fixed evaluation sets, the seven performance bounds hold simultaneously with probability at least 96% over the noise added for differential privacy.

## Licensing

The [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) covers the original code. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) covers the original documentation. When reusing the documentation, credit Mohit Kumar, identify the version and indicate any changes. The distributed license texts, `NOTICE` and `THIRD_PARTY.md` specify the sources and exclusions.

The simulation uses [ENGIE La Haute Borne records archived by OpenOA](https://github.com/NatLabRockies/OpenOA/blob/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip). The [attribution record](https://github.com/MohitKumarRostock/CertHead/blob/main/THIRD_PARTY.md) documents the transformations and the [published attribution to the Etalab Open Licence 2.0](https://file.techscience.com/files/onlinefirst/2026/12.9/TSP_CMES_94789/TSP_CMES_94789.pdf#page=32). The archive contains no licence file. The project could not verify the original ENGIE grant directly.

The distribution excludes raw wind measurements, third-party encoder weights and image benchmark packages from other experiments. The paper has its own authorship and publication terms.
