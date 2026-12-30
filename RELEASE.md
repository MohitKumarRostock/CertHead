<a id="distribution-integrity-and-reproducibility"></a>

<a id="how-to-verify-a-download-and-repeat-a-study"></a>

# Software integrity and reproducible assessment

A reproducible assessment needs the same software, evidence and requirements. A checksum is an identifier calculated from a file. A match with an independently trusted value helps confirm that the intended file arrived intact. Whether the assumptions fit a proposed application requires a separate assessment.

<a id="joint-privacy-and-risk-assessment"></a>

<a id="which-files-do-i-need-for-version-220"></a>

## Software distributions for version 2.2.0

[GitHub](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) and [PyPI](https://pypi.org/project/certhead-ai/2.2.0/#files) provide the same two Python distributions for version 2.2.0. The wheel (`.whl`) is ready to install. The source archive (`.tar.gz`) contains the files used to build the package. The checksums below apply to those distributions. GitHub’s automatic snapshots of the repository have separate contents.

| Published file | SHA-256 |
| --- | --- |
| `certhead_ai-2.2.0-py3-none-any.whl` | `34b877b0195fbff6ab6b25bb210a21af5b30a1d0162ea59bc5a801474e7446e3` |
| `certhead_ai-2.2.0.tar.gz` | `5e5fbb65790039c8b19399f815db572dee9bd39165df0e93d17d5056ad011e81` |

The [reconstruction guide](release/2.2.0/README.md) identifies the 150 source inputs and the build environment. A [public installation test](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) checked the downloads and reproduced examples of supported, unresolved and excluded decisions.

[Native software tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) covered 14 combinations of operating system, processor and Python version, including tests of restoring version 2.1.0. The results describe software behavior on the tested systems. Assessing a service requires evidence from its operating environment.

The [example of a service asking for help](docs/joint.md) needs three files. The **case** describes the evidence. The **agreement** specifies what the observer can see and which requirements apply. The **record** contains the result. All three are needed for verification. A reviewer can verify a negative finding. Only a verified `supported` decision establishes that the rule qualifies for every distribution allowed by the case, under the stated agreement.

<a id="private-prediction-with-a-fixed-encoder"></a>

<a id="which-files-reproduce-the-original-prediction-study"></a>

## Software for the original prediction study

The [original GitHub distribution](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) and [archived manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) describe version 2.1.0. The [PyPI distribution](https://pypi.org/project/certhead-ai/2.1.0/#files) uses the name `certhead-ai`. Its 109 installed package files match the source at [the original tag](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0). The import name is `certhead`.

| Published file on PyPI | SHA-256 |
| --- | --- |
| `certhead_ai-2.1.0-py3-none-any.whl` | `f6603785354450a4e7bf313f1a5f2f3f836e662ce86c1ccfa8549db9f7b86d90` |
| `certhead_ai-2.1.0.tar.gz` | `6f3c7fc519908d7645a5350a77d5adcec1f096da28666d4d7a16d9497ca432a3` |

<a id="verification-of-a-historical-decision"></a>

<a id="how-can-i-check-the-five-recorded-decisions"></a>

## Verification of the five model choices

The [historical simulation](docs/verification.md) recorded which model qualified and when it had permission to predict. These commands require an installed distribution and unused output paths. The evidence identifier applies only to that simulation.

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

<a id="can-i-use-the-same-software-for-the-earlier-studies"></a>

## Reproducing the research studies

The [release directory](docs/releases.md) identifies each study, the associated software and the scope of the empirical evidence. The research candidates use their own calculators. Separate environments protect the reproducibility of earlier calculations. Reinstallation cannot undo a disclosure or restore a privacy budget.

[Scientific references and licensing](docs/citation.md) · [Third-party material](THIRD_PARTY.md) · [Confidential reporting](SECURITY.md)
