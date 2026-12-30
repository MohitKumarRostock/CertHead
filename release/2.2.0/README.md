# CertHead 2.2.0

**CertHead · Joint privacy and risk certification for trustworthy AI**

CertHead evaluates a prediction model and a rule for seeking assistance. The `certhead-ai` package supports both assessments. The prediction tools use a fixed feature extractor. The joint assessment asks whether one specified rule limits disclosure, controls failures and costs less than relying on either source alone.

The [package guide](../../PACKAGE.md) gives a first example. The [guide to the results](notes.md) explains why the evidence can support the rule, exclude it or leave the decision open. The [scientific specification](../../src/certhead/joint/METHOD.md) defines how the study counts errors, treats delays and determines what each recipient can see.

## Illustration with a language model

A service may need to supply both an answer and the passage that supports it. Two sites can use the same recorded judgment but have different access to the passage. A second site can recover missing evidence when it has the passage and replies in time. Paying for the call helps only if the expected benefit covers that cost. The [worked example](https://mohitkumarrostock.github.io/CertHead/joint.html) shows how the conclusion changes when the recipient can identify which site supplied the answer.

<a id="reconstruction-from-source"></a>

## How to rebuild the published files

The example starts in a clean copy of the [v2.2.0 source](https://github.com/MohitKumarRostock/CertHead/tree/v2.2.0). The original build used CPython 3.12.16 on Linux x86-64 with setuptools 84.2.1 and wheel 0.48.0 installed. The output folder `approved` must be new.

~~~sh
python -IB release/2.2.0/reconstruct.py . approved
(cd approved && sha256sum -c --strict ../release/2.2.0/SHA256SUMS)
~~~

The program compares 150 input files with the [source inventory](source.json). It builds a Python installation file called a wheel and a small archive of the source code. Both files must match the [published checksums](SHA256SUMS). The Python package uses the package guide as its description. A standard build from the full repository produces a different archive because that repository also contains research material.

A separate environment keeps this installation apart from an earlier GitHub package with the same Python import name. The original environment, supporting evidence and record of privacy expenditure remain important. Returning to an earlier version cannot undo a disclosure. The [v2.1.0 tag](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0) identifies that version and its citation.

<a id="evidence-and-limitations"></a>

## What has the project tested?

The [software evaluation](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) records the project’s tests, conducted with AI assistance. In the example, the protected change concerns whether one answer is available. The result applies only to what the specified recipient sees. Generated text, service performance in the field and actual savings require separate evidence.

The [attribution guide](../../THIRD_PARTY.md) identifies the sources and terms for the components included here. The language-model study uses a separate environment and separate benchmark data.
