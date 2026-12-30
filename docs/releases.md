# Software and research releases

The stable software supports reproducible assessments. The research releases examine additional questions under their own assumptions. Each study below links to the version that produced its results.

## Stable software

| Version | Purpose | Distribution and evidence |
| --- | --- | --- |
| [2.2.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) · 30 December 2026 | Private prediction with a fixed encoder and [joint assessment of a fixed intervention](joint.md) | [PyPI](https://pypi.org/project/certhead-ai/2.2.0/) · [Checksums](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/release/2.2.0/SHA256SUMS) · [Installation check](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) |
| [2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · 23 December 2026 | [Nine prediction requirements](certificates.md), monitoring and reconstruction of selection decisions | [PyPI](https://pypi.org/project/certhead-ai/2.1.0/) · [Zenodo](https://doi.org/10.5281/zenodo.25585259) · [PDF manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) · [HTML manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.html) |

The package name on PyPI is `certhead-ai`. Both versions use `import certhead`. Separate environments preserve the software used for each comparison. Reinstalling a package cannot restore a privacy allowance that an earlier disclosure consumed.

The [evaluation kit for v2.2.0](evaluate.md) covers joint assessment. The [prediction kit for v2.1.0](evaluation.md) covers the historical model selection protocol. Each uses its own inputs and reporting criteria.

## Joint assessment of prediction and intervention

**Incomplete evidence.** The [integrated research study](research-integrated.md) examines failure, disclosure, call capacity and cost when the evidence is incomplete. Its [software and review materials](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.25-rc3) identify research version 0.1.0rc3. The [independent evaluation protocol](integrated-evaluation.md) separates prospective judgments from worked examples.

**Feasibility of private intervention.** The [study of necessary conditions](research-candidate.md) asks when an entire family of assistance rules can be ruled out. The [research distribution](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.19-rc2) identifies version 0.1.0rc2. The [evaluation protocol](research-evaluation.md) applies to that version.

A research candidate and the stable distribution can use different definitions of the allowed operating conditions. Comparisons require the same population, observable information, loss, cost and order of quantification over uncertain quantities.

## Decisions with imperfect reference judgments

The [study of imperfect reference information](research-12.5.md) asks whether any rule can qualify for a favorable assignment of true labels and whether one rule qualifies for every compatible assignment. It also studies a separate statistical assessment of a fixed service.

[Research Release 12.5](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5-r1) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [First edition](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5)

## Illustration with language-model services

The [language-service study](https://mohitkumarrostock.github.io/CertHead/language-services/) examines what a randomized review instruction reveals and how often unreviewed requests fail. It distinguishes the information in a review instruction from the content of an answer.

[Research Release 12.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.0) · [Report](https://mohitkumarrostock.github.io/CertHead/language-services/CertHead-Phase-12.0.pdf) · [Demonstration](https://mohitkumarrostock.github.io/CertHead/language-services/demo/)

## Selection of a reference

The [citation guide](citation.md) distinguishes the scientific paper, software versions and research reports. For an empirical result, the relevant reference is the study that specifies the protocol and data. For a software calculation, the version, input files, agreement and verified record identify what another team can reproduce.
