<a id="distribution-integrity-and-reproducibility"></a>

# How to verify a download and repeat a study

To repeat an assessment, you need the same software, the same evidence and the same requirements. A checksum is a short identifier calculated from a file. Comparing it with a trusted value lets you check that the downloaded file is the intended one. It tells you nothing about whether an assumption suits your application.

<a id="joint-privacy-and-risk-assessment"></a>

## Which files do I need for version 2.2.0?

[GitHub](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) and [PyPI](https://pypi.org/project/certhead-ai/2.2.0/#files) distribute the same two version 2.2.0 files. GitHub also generates snapshots of the entire repository. The checksums below apply to the Python distributions.

| Published file | SHA-256 |
| --- | --- |
| `certhead_ai-2.2.0-py3-none-any.whl` | `34b877b0195fbff6ab6b25bb210a21af5b30a1d0162ea59bc5a801474e7446e3` |
| `certhead_ai-2.2.0.tar.gz` | `5e5fbb65790039c8b19399f815db572dee9bd39165df0e93d17d5056ad011e81` |

The [reconstruction guide](release/2.2.0/README.md) specifies the 150 source inputs and build environment. The [public installation check](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) verified the downloaded files and reproduced supported, unresolved and excluded decisions. [Native software tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) covered 14 combinations of operating system, processor and Python version. The tests included restoration of the original 2.1.0 installation. These checks establish software behavior in the tested environments. Independent service evaluation remains a separate question.

To reproduce the [example of a service asking for help](docs/joint.md), keep three files together. The case describes the evidence. The agreement says what the observer sees and what the rule must achieve. The record contains the result. A verified record can explain why a rule fails. Only a verified `supported` result establishes that the rule passes in every case covered by the evidence.

<a id="private-prediction-with-a-fixed-encoder"></a>

## Which files reproduce the original prediction study?

The [original GitHub distribution](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) and [archived manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) describe version 2.1.0. The [PyPI distribution](https://pypi.org/project/certhead-ai/2.1.0/#files) uses the name `certhead-ai`. Its 109 installed package files match the source at [the original tag](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0). The import name is `certhead`.

| Published file on PyPI | SHA-256 |
| --- | --- |
| `certhead_ai-2.1.0-py3-none-any.whl` | `f6603785354450a4e7bf313f1a5f2f3f836e662ce86c1ccfa8549db9f7b86d90` |
| `certhead_ai-2.1.0.tar.gz` | `6f3c7fc519908d7645a5350a77d5adcec1f096da28666d4d7a16d9497ca432a3` |

<a id="verification-of-a-historical-decision"></a>

## How can I check the five recorded decisions?

The following example uses an installed distribution and new output paths. The identifier applies only to the [historical simulation](docs/verification.md).

~~~sh
python -m pip check
python -m certhead --version
python -m certhead verify
python -m certhead export --out evidence.json
python -m certhead verify --file evidence.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
python -m certhead report --out wind.html
~~~

The verifier reconstructs five decisions from 60 candidate reports and 3,461 event log entries. The selected model met all nine requirements in each period. Verification uses the published statistics without spending an additional privacy budget. A result of `deployable=false` means that the record confers no permission to issue predictions.

<a id="reproduction-of-research-studies"></a>

## Can I use the same software for the earlier studies?

The [release directory](docs/releases.md) identifies each study, the associated software and the scope of the empirical evidence. The research candidates use their own calculators. Separate environments protect the reproducibility of earlier calculations. Reinstallation cannot undo a disclosure or restore a privacy budget.

[Scientific references and licensing](docs/citation.md) · [Third-party material](THIRD_PARTY.md) · [Confidential reporting](SECURITY.md)
