# Software versions and compatibility

The [release directory](docs/releases.md) identifies the stable distributions and the separate research studies. [Checksums and verification procedures](RELEASE.md) identify the files for each published Python version.

## 2.2.0 · 30 December 2026

[CertHead 2.2.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) asks whether a service should call a second source when an answer may be missing. Two sources can fail on the same requests. CertHead assesses how often those gaps may overlap and what an observer can learn from the call. A reviewer can check the decision against the original evidence and requirements.

The `certhead.joint` module and `certhead joint` command support this assessment. The prediction interfaces and historical verifier remain available. The [joint assessment guide](docs/joint.md) explains the input assumptions and the three possible decisions. The research studies use separate language-model data.

## 2.1.0 · 23 December 2026

[CertHead 2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) assesses models that predict one of two classes or a number within a specified range. An existing model supplies the numerical features. A simulation with historical turbine measurements shows which model the service chose and when it could issue predictions.

The [verification guide](docs/verification.md) identifies the evidence. The command `certhead report` produces an offline report. The `certhead-monitor` command requires a separately configured local authority. Historical experiments that depend on external datasets or models have their own [compatibility requirements](LEGACY.md).

## 2.0.0

The monitoring software can deliver predictions locally and check a model on a schedule, even if the correct answers arrive later. The [model selection study](docs/wind.md) used twelve models and five sets of records with no records in common.

## 1.9.1

After a restart, the service remembers when permission expires and whether it detected the clock moving backwards. If the clock history is missing, a fresh set of records must establish that the model qualifies. Older processes that serve predictions must stop before migration. Starting a new record of privacy spending cannot restore expired permission.
