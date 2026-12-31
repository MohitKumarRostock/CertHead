<a id="software-and-research-releases"></a>

<a id="which-certhead-release-answers-your-question"></a>

# Software distributions and scientific studies

**CertHead · Joint privacy and risk certification for trustworthy AI**

Three research papers provide the [mathematical foundations of CertHead](foundations.md). The first bounds the lowest prediction risk attainable within a family of models. The second characterizes when a summary of the input preserves the lowest risk attainable under a privacy constraint. The third studies how to train a predictor on protected records and bound the improvement still possible within a specified family.

The software implements procedures for assessing prediction models against privacy and performance requirements. Subsequent research extends the framework to decisions about obtaining additional evidence. An intervention assessment tests whether the same rule limits disclosure, controls failures and reduces expected cost across the specified operating conditions.

The current stable package is **v2.2.0**. The [installation guide](quickstart.md#install-certhead) covers both prediction and intervention. Reproduction of a published result requires the software version and inputs used in the corresponding study.

<a id="stable-software"></a>

<a id="which-software-should-i-install"></a>

## Stable software and reproducibility

The [interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead) presents stored intervention results from 2.2.0 and examples from the 2.1.0 prediction study.

| Version | Scope of assessment | Downloads and supporting evidence |
| --- | --- | --- |
| [2.2.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) · 30 December 2026 | Privacy and performance of a prediction model. [Privacy, risk and cost of contacting a second source.](joint.md) | [PyPI](https://pypi.org/project/certhead-ai/2.2.0/) · [Checksums](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/release/2.2.0/SHA256SUMS) · [Installation check](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) |
| [2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · 23 December 2026 | Model selection under [all nine requirements](certificates.md) and the conditions for withholding predictions | [PyPI](https://pypi.org/project/certhead-ai/2.1.0/) · [Zenodo](https://doi.org/10.5281/zenodo.25585259) · [PDF manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) · [HTML manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.html) |

Both distributions use the package name `certhead-ai` on PyPI and the statement `import certhead` in Python. Separate environments avoid conflicts. Reinstalling the software cannot reverse disclosure or restore a privacy allowance already used.

The [2.2.0 intervention kit](evaluate.md) reproduces decisions about access to a second source. The [intervention register](intervention-results.md) identifies the software, mathematical and service evidence separately. The [2.1.0 prediction kit](evaluation.md) and [prediction register](dashboard.md) retain their original scope. The [archived browser demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) concerns prediction.

<a id="joint-assessment-of-prediction-and-intervention"></a>

<a id="when-can-a-second-source-improve-an-answer"></a>

## The effect of missing evidence and shared errors

The [study of missing evidence](research-integrated.md) assesses a fixed rule for contacting a second source when either source may lack a supporting record. The assessment covers errors, disclosure, the frequency of consultations and their cost. The [RC3 software and materials](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.25-rc3) use version 0.1.0rc3. The [independent evaluation protocol](integrated-evaluation.md) explains how reviewers can record their conclusions before consulting the worked examples.

The [study of shared errors](research-candidate.md) establishes conditions under which **no** rule for choosing between two sources can meet the requirements. The [RC2 software](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.19-rc2) uses version 0.1.0rc2 and has a separate [evaluation protocol](research-evaluation.md).

A second source can improve access to a missing record, but it cannot correct an error that both sources share. Comparing the two approaches requires the same cases, observable information, error measure and costs. A valid comparison also specifies whether the service must choose a rule in advance or may select one after learning which operating conditions apply.

<a id="decisions-with-imperfect-reference-judgments"></a>

<a id="what-if-some-reference-answers-are-wrong"></a>

## Uncertainty in the reference answers

The [study of uncertain reference judgments](research-12.5.md) examines the risk of processing cases automatically when the reference answers may contain errors. A decision rule can meet the risk limit under one correction and violate it under another. The report also gives a statistical test for future requests to a fixed service.

[Research Release 12.5](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5-r1) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [First edition](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5)

<a id="illustration-with-language-model-services"></a>

## Illustration with language models

The [language-service study](https://mohitkumarrostock.github.io/CertHead/language-services/) assesses what a referral for human review reveals to a coordinator. It also evaluates the probability of failure among cases that receive no review. The privacy guarantee concerns the referral instruction and excludes the answer text.

In a laboratory illustration, MiniLM ranked sections of maintenance manuals. The expected share of requests requiring review rose from 18.58% to 20.29% when the mix of requests changed. The same referral rule then exceeded a 20% workload limit. A service team assessing its review capacity would need evidence about its own mix of requests.

In the [retrieval example](language-models.md), a service returns a judgment together with the passage a reader needs to verify it. A second site may supply a missing passage. Both sites hold the same judgment, so a classification error persists. Version 2.2.0 assesses the retrieval rule under stated assumptions about the two sites.

The [cost illustration](intervention/cost.html) uses 2,147 recorded language-model judgments. Under the assumed conditions, an increase in the fee for contacting a second source can eliminate the minimum expected saving. Both the referral and retrieval studies identify assumptions that a service team would need to test. Neither establishes industrial performance or financial return.

[Research Release 12.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.0) · [Report](https://mohitkumarrostock.github.io/CertHead/language-services/CertHead-Phase-12.0.pdf) · [Demonstration](https://mohitkumarrostock.github.io/CertHead/language-services/demo/)

<a id="selection-of-a-reference"></a>

<a id="which-source-should-i-cite"></a>

## Selection of scientific and software references

The [citation guide](citation.md) identifies the research papers, software and reports. A citation for an experimental finding should identify the study that describes its data and design. Reproduction requires the software version, inputs, a description of the information visible to the recipient and the verified record.
