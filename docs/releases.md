<a id="software-and-research-releases"></a>

# Which CertHead release answers your question?

For a new software assessment, the current stable release is **v2.2.0**. It can test a prediction model and assess a rule for requesting help. For a published result, the matching software and study design matter. An earlier study may use different limits or allow the recipient to see different information.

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

A [study of missing evidence](research-integrated.md) asks whether a particular rule for seeking help works when either source may lack a record. It examines errors, privacy, the number of calls and their cost. The [RC3 software and materials](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.25-rc3) use version 0.1.0rc3. The [independent evaluation protocol](integrated-evaluation.md) explains how reviewers can record their conclusions before seeing worked examples.

An [earlier study](research-candidate.md) asks a different question. If both sources often make the same mistake, could **any** permitted rule meet the requirements? The [RC2 software](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.19-rc2) uses version 0.1.0rc2 and has its own [evaluation protocol](research-evaluation.md).

To compare results, the studies must use the same population, visible information, measure of error and costs. They must also agree on when the rule is chosen. A rule chosen after learning which conditions apply can perform better than a single rule that must work in every allowed situation.

<a id="decisions-with-imperfect-reference-judgments"></a>

## What if some reference answers are wrong?

The [study of uncertain reference judgments](research-12.5.md) asks how errors in the answers used for comparison affect the decision to automate a task. A rule may work under one possible correction and fail under another. The report also describes a separate test of how a fixed service may perform on future requests.

[Research Release 12.5](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5-r1) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/research/12.5/) · [First edition](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5)

<a id="illustration-with-language-model-services"></a>

## Illustration with language models

The [language-service study](https://mohitkumarrostock.github.io/CertHead/language-services/) asks what a request for human review reveals. It also counts failures among cases that receive no review. A privacy guarantee for the review instruction does not cover the words in an answer.

[Research Release 12.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.0) · [Report](https://mohitkumarrostock.github.io/CertHead/language-services/CertHead-Phase-12.0.pdf) · [Demonstration](https://mohitkumarrostock.github.io/CertHead/language-services/demo/)

<a id="selection-of-a-reference"></a>

## Which source should I cite?

The [citation guide](citation.md) lists the original paper, software and research reports. An experimental finding belongs with the study that describes its data and design. To reproduce a software decision, another team needs the version, the inputs, a description of what the recipient can see and the verified record.
