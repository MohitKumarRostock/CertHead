# Software versions and compatibility

CertHead supports two kinds of assessment. One concerns predictions from a model. The other concerns a service that can obtain evidence from a second source. The [release directory](docs/releases.md) identifies the software and research studies for each assessment. The [verification guide for downloads](RELEASE.md) lists the checksums for each published Python distribution.

## 2.2.0 · 30 December 2026

[CertHead 2.2.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) assesses when an AI service should request a supporting record from a second source. If both sources lack the same records, contacting the second source may disclose that evidence is missing without improving the answer. The assessment limits what a specified observer can infer from the decision to make contact. It also checks risk and cost across all patterns of record availability consistent with the evidence.

The `certhead.joint` module and `certhead joint` command calculate and verify the decision. The [joint assessment guide](docs/joint.md) explains the assumptions and three possible results. This version also supports the prediction interfaces and verification of the historical simulation. The language-model studies use separate data.

## 2.1.0 · 23 December 2026

[CertHead 2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) assesses models that use numerical features from an existing model to distinguish two classes or to estimate a value within a specified range. A simulation using historical turbine measurements illustrates model selection and the conditions under which a service may issue predictions.

The [verification guide](docs/verification.md) describes how to check the evidence. The command `certhead report` produces an offline report. The `certhead-monitor` command requires a local service that checks whether authorization to predict is current. Experiments using external datasets or models have separate [compatibility requirements](LEGACY.md).

## 2.0.0

The monitoring software supports local prediction and scheduled evaluations, including cases where the true outcomes become available after prediction. The [model selection study](docs/wind.md) compared twelve models on five evaluation sets. No record appeared in more than one set.

## 1.9.1

The service retains the authorization expiry time and any evidence that the system clock moved backwards across restarts. If the clock history is missing, predictions can resume only after an evaluation on fresh records. Migration requires operators to stop older processes that serve predictions. Creating a new database to track privacy use cannot restore expired authorization.
