# Software versions and compatibility

The relevant software version depends on the decision under study. The [release directory](docs/releases.md) identifies stable distributions and research studies. The [verification guide for downloads](RELEASE.md) lists the checksums for each published Python distribution.

## 2.2.0 · 30 December 2026

[CertHead 2.2.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) evaluates a rule for asking a second source for help. When both sources lack evidence on the same requests, a call may reveal that evidence is missing without improving the answer. The assessment checks what an observer can learn and whether the rule meets risk and cost limits across the allowed patterns of missing evidence.

The `certhead.joint` module and `certhead joint` command perform this calculation and verify the recorded decision. The [joint assessment guide](docs/joint.md) explains the assumptions and three possible results. This version also supports the prediction interfaces and the historical verifier. Language-model studies use separate data.

## 2.1.0 · 23 December 2026

[CertHead 2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) assesses models that predict one of two classes or a number within a specified range. An existing model supplies the numerical features. A simulation with historical turbine measurements shows which model the service chose and when it could issue predictions.

The [verification guide](docs/verification.md) identifies the evidence. The command `certhead report` produces an offline report. The `certhead-monitor` command requires a local service configured to check current permission to predict. Experiments using external datasets or models have separate [compatibility requirements](LEGACY.md).

## 2.0.0

The monitoring software can provide local predictions and evaluate the model on a schedule, even when the true outcomes arrive later. The [model selection study](docs/wind.md) compared twelve models on five evaluation sets. No record appeared in more than one set.

## 1.9.1

A restart preserves the expiry time and any record of the system clock moving backwards. Missing clock history requires a new evaluation on fresh records before predictions can resume. Migration requires stopping older processes that serve predictions. Opening a new database to record privacy use cannot restore expired permission.
