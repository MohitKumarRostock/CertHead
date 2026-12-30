<a id="software-and-research-releases"></a>

# Which CertHead release answers your question?

**CertHead · Joint privacy and risk certification for trustworthy AI**

CertHead evaluates whether a specified AI decision meets privacy and risk requirements together. The stable software also checks the cost of seeking assistance. Its findings depend on what a recipient can see, which events count as failures and which operating conditions the evidence allows.

The [language-model illustration](language-models.md) demonstrates how privacy, risk and cost interact in a single assessment.

For a new assessment, the current stable package is **v2.2.0**. To reproduce a published finding, the relevant version is the one used in that study.

<a id="stable-software"></a>

## Which software should I install?

| Version | What can I check? | Downloads and supporting evidence |
| --- | --- | --- |
| [2.2.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) · 30 December 2026 | Does a model meet the prediction and privacy requirements? [When is it worth asking for help?](joint.md) | [PyPI](https://pypi.org/project/certhead-ai/2.2.0/) · [Checksums](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/release/2.2.0/SHA256SUMS) · [Installation check](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) |
| [2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · 23 December 2026 | Did a prediction model meet [all nine requirements](certificates.md)? Why did the service select it, and when must it stop using it? | [PyPI](https://pypi.org/project/certhead-ai/2.1.0/) · [Zenodo](https://doi.org/10.5281/zenodo.25585259) · [PDF manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) · [HTML manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.html) |

Both versions use the package name `certhead-ai` on PyPI and the Python command `import certhead`. Separate environments keep the two installations apart. Reinstalling the software cannot undo a disclosure or restore the privacy allowance it used.

The [v2.2.0 evaluation kit](evaluate.md) tests how a request for help affects privacy, errors and cost. The [v2.1.0 prediction kit](evaluation.md) reconstructs earlier decisions about which model to use. Each kit specifies its own inputs and how to report the results.

<a id="joint-assessment-of-prediction-and-intervention"></a>

## When can a second source improve an answer?

The [study of missing evidence](research-integrated.md) asks whether a particular rule for seeking help can keep failures and cost low enough when either source may lack a record. It examines errors, privacy, the number of calls and their cost. The [RC3 software and materials](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.25-rc3) use version 0.1.0rc3. The [independent evaluation protocol](integrated-evaluation.md) explains how reviewers can record their conclusions before seeing worked examples.

The [study of shared errors](research-candidate.md) asks a different question. If both sources often make the same mistake, could **any** permitted rule meet the requirements? The [RC2 software](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.19-rc2) uses version 0.1.0rc2 and has its own [evaluation protocol](research-evaluation.md).

The distinction matters when an operator compares suppliers. Poor access at one site may justify a second source. Frequent mistakes shared by both sites can rule out that choice. A fair comparison uses the same cases, visible information, error measure and costs. It also specifies whether a single rule must work under every permitted condition or whether the service may choose a different rule once it knows the conditions.

<a id="decisions-with-imperfect-reference-judgments"></a>

## What if some reference answers are wrong?

The [study of uncertain reference judgments](research-12.5.md) asks how errors in the answers used for comparison affect the decision to automate a task. A rule may work under one possible correction and fail under another. The report also describes a separate test of how a fixed service may perform on future requests.

[Research Release 12.5](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5-r1) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [First edition](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5)

<a id="illustration-with-language-model-services"></a>

## Illustration with language models

The [language-service study](https://mohitkumarrostock.github.io/CertHead/language-services/) asks what a request for human review reveals. It also counts failures among cases that receive no review. A privacy guarantee for the review instruction does not cover the words in an answer.

In a laboratory illustration, MiniLM ranked sections of maintenance manuals. The expected share of requests requiring review rose from 18.58% to 20.29% when the mix of requests changed. The same language model then exceeded a 20% workload limit. A service team assessing its review capacity would need evidence about its own mix of requests.

A [separate cost illustration](intervention/cost.html) uses 2,147 recorded language-model judgments. Under the specified service assumptions, a small additional charge per call removes the minimum saving. Both illustrations show which assumptions matter when planning a study. Neither measures industrial performance or financial return.

[Research Release 12.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.0) · [Report](https://mohitkumarrostock.github.io/CertHead/language-services/CertHead-Phase-12.0.pdf) · [Demonstration](https://mohitkumarrostock.github.io/CertHead/language-services/demo/)

<a id="selection-of-a-reference"></a>

## Which source should I cite?

The [citation guide](citation.md) lists the original paper, software and research reports. An experimental finding belongs with the study that describes its data and design. To reproduce a software decision, another team needs the version, the inputs, a description of what the recipient can see and the verified record.
