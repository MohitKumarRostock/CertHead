# Evaluating joint privacy and risk certification

**Review protocol for research software `certhead-unified 0.1.0rc3`**

Researchers and practitioners can evaluate the numerical decision and its privacy interpretation without access to a live service. The protocol compares an evaluator’s predictions with the software output and a separate calculation. It applies to the [RC3 study](research-integrated.md). The [v2.2.0 assessment](joint.md) has its own specification.

## Participation

Volunteers can express interest in the RC3 evaluation through [GitHub Discussions](https://github.com/MohitKumarRostock/CertHead/discussions/categories/q-a). A public message need only identify the study. The coordinator and evaluator agree on a private return channel before the assessment. Predictions, receipts, results, contact details and service data must remain outside public discussions.

## Before inspecting the answers

The [review package](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Review.zip) contains eight artificial cases, a mathematical specification, a prediction form and instructions for preparing a return locally. The evaluator records any prior exposure to the answers, describes the calculation and predicts a decision for each case.

A custodian receives these predictions before the evaluator opens the software or worked examples. The submission excludes personal and operational information. A file digest helps detect changes. It cannot establish when a prediction was made.

## Technical assessment

The [software kit](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-RC3.zip) runs offline with Python 3.12 or 3.13. The evaluator compares each prediction with the decision recorded by the software. Verification can reproduce support for a rule, a violation or an unresolved finding. Any discrepancy remains in the assessment record.

## Independent calculation

A separate calculation covers at least one case in each of the three categories. The evaluator checks a privacy ratio and a cost inequality directly. The [methods archive](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Methods.zip) includes a second implementation. It also provides an exact test of whether a single distribution consistent with the evidence can satisfy all five performance requirements in a restricted sample model.

## Evidence for subsequent claims

The scientific statement describes the comparisons, discrepancies and conflicts of interest separately from the command output. The [qualification study](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26.pdf) documents the project’s own checks. Independent replication requires a separately documented external assessment. A claim about service performance requires evidence from the intended setting. No software result authorizes deployment.
