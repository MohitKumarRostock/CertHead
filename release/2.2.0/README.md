# CertHead 2.2.0

**CertHead · Joint privacy and risk certification for trustworthy AI**

The [CertHead framework](../../docs/foundations.md) assesses whether a single model or decision rule satisfies privacy and risk requirements together. Its mathematical foundations concern attainable prediction error, the information needed for private prediction and learning from protected records. Subsequent research addresses decisions under incomplete evidence.

Version 2.2.0 of the `certhead-ai` package implements two forms of assessment.

- **Model selection.** An existing model converts inputs into numerical features. CertHead evaluates prediction models trained on these features while the conversion remains fixed. The assessment determines which models meet the requirements for use.
- **Intervention.** A service that normally relies on one source of evidence may consult a second source. CertHead assesses the rule that determines when to do so. The rule must limit disclosure, control failures and reduce expected cost relative to each source used alone.

The [package guide](../../PACKAGE.md) describes the guarantees and illustrates the calculations. The [guide to the results](notes.md) explains when the evidence supports an intervention, excludes it or leaves the decision unresolved. The [scientific specification](../../src/certhead/joint/METHOD.md) defines how the analysis counts errors, treats delays and represents the information available to each recipient.

## Illustration with a language model

A document review service uses a language model to decide whether a passage supports a claim. A report stating that 120 of 150 participants completed a study supports the claim that more than 100 finished. It contradicts the claim that everyone finished. The service returns the original passage with its judgment so readers can check the evidence.

The model evaluates each claim once. Two sites store the same judgment. When the first site loses access to the passage, a timely copy from the second can restore a correct answer. If the judgment is wrong, both sites share the error.

Each request for a copy costs money and may reveal which passage the first site lacks. The [worked example](https://mohitkumarrostock.github.io/CertHead/language-models.html) shows how identifying the source of the answer can invalidate the privacy guarantee even when the reduction in failures justifies the cost.

<a id="reconstruction-from-source"></a>

<a id="how-to-rebuild-the-published-files"></a>

## Reproduction of the published software distributions

Reproduction starts from a clean copy of the [v2.2.0 source](https://github.com/MohitKumarRostock/CertHead/tree/v2.2.0). The reference environment used CPython 3.12.16 on Linux x86-64 with setuptools 84.2.1 and wheel 0.48.0. The output directory `approved` must be new.

~~~sh
python -IB release/2.2.0/reconstruct.py . approved
(cd approved && sha256sum -c --strict ../release/2.2.0/SHA256SUMS)
~~~

The program compares 150 input files with the [source inventory](source.json). It builds a Python installation file, called a wheel, and an archive of the source code. Both files must match the [published checksums](SHA256SUMS). The [package guide at the release tag](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/PACKAGE.md) supplies the exact software description embedded in the published distributions. The [current guide](../../PACKAGE.md) explains the same software with examples for new users. A standard build from the full repository includes additional research material and therefore produces a different archive.

The [v2.1.0 tag](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0) identifies the source and citation for CertHead 2.1.0. Separate environments prevent conflicts between distributions that share the same Python import name. Reproducing a past decision requires the corresponding environment, evidence and record of privacy expenditure. Restoring the software environment cannot reverse an earlier disclosure.

<a id="evidence-and-limitations"></a>

<a id="what-has-the-project-tested"></a>

## Scope of the software tests

The [software evaluation](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) documents tests conducted by the project team with AI assistance. In the intervention example, the protected fact is whether the primary site has the answer to one request. The guarantee covers only the observations specified for the recipient. Privacy of generated text, performance in an operating service and realized financial savings each require separate evidence.

The [attribution guide](../../THIRD_PARTY.md) identifies the sources and terms for the components included here. The language-model study uses a separate environment and separate benchmark data.
