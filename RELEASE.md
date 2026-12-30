# Distribution integrity and reproducibility

A reproducible assessment identifies the software distribution, the evidence and the conditions of the decision. CertHead publishes checksums for its installation files. A matching checksum establishes file identity when the reference value comes from a trusted source. It cannot establish that an application's assumptions are valid.

## Joint privacy and risk assessment

[GitHub](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) and [PyPI](https://pypi.org/project/certhead-ai/2.2.0/#files) distribute the same two version 2.2.0 files. GitHub also generates snapshots of the entire repository. The checksums below apply to the Python distributions.

| Published file | SHA-256 |
| --- | --- |
| `certhead_ai-2.2.0-py3-none-any.whl` | `34b877b0195fbff6ab6b25bb210a21af5b30a1d0162ea59bc5a801474e7446e3` |
| `certhead_ai-2.2.0.tar.gz` | `5e5fbb65790039c8b19399f815db572dee9bd39165df0e93d17d5056ad011e81` |

The [reconstruction guide](release/2.2.0/README.md) specifies the 150 source inputs and build environment. The [public installation check](https://github.com/MohitKumarRostock/CertHead/actions/runs/52704182027) verified the downloaded files and reproduced supported, unresolved and excluded decisions. [Native software tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) covered 14 combinations of operating system, processor and Python version. The tests included restoration of the original 2.1.0 installation. These checks establish software behavior in the tested environments. Independent service evaluation remains a separate question.

The [intervention example](docs/joint.md) uses a case file, a separate agreement and a resulting record. Reproduction requires all three. A receipt can verify a record that excludes a rule. Only a verified `supported` decision establishes that the specified requirements hold uniformly under the assumptions.

## Private prediction with a fixed encoder

The [original GitHub distribution](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) and [archived manual](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead_2.1.0_Manual.pdf) describe version 2.1.0. The [PyPI distribution](https://pypi.org/project/certhead-ai/2.1.0/#files) uses the name `certhead-ai`. Its 109 installed package files match the source at [the original tag](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0). The import name is `certhead`.

| Published file on PyPI | SHA-256 |
| --- | --- |
| `certhead_ai-2.1.0-py3-none-any.whl` | `f6603785354450a4e7bf313f1a5f2f3f836e662ce86c1ccfa8549db9f7b86d90` |
| `certhead_ai-2.1.0.tar.gz` | `6f3c7fc519908d7645a5350a77d5adcec1f096da28666d4d7a16d9497ca432a3` |

## Verification of a historical decision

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

## Reproduction of research studies

The [release directory](docs/releases.md) identifies each study, the associated software and the scope of the empirical evidence. The research candidates use their own calculators. Separate environments protect the reproducibility of earlier calculations. Reinstallation cannot undo a disclosure or restore a privacy budget.

[Scientific references and licensing](docs/citation.md) · [Third-party material](THIRD_PARTY.md) · [Confidential reporting](SECURITY.md)
