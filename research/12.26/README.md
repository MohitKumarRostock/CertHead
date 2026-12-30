<a id="joint-privacy-and-risk-certification-for-decision-services"></a>

# Can a second source help when evidence is missing?

**Research software RC3 · `certhead-unified 0.1.0rc3`**

Two sites may have access to the same answer but different supporting records. If one site lacks a record, the other might supply it. If both lack it, or help arrives too late, the call may add cost without preventing a failure. The RC3 study examines one rule for deciding when to call.

[Independent evaluation](https://github.com/MohitKumarRostock/CertHead/blob/main/docs/integrated-evaluation.md) · [Technical study](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26.pdf) · [Demonstration](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-Demonstration.html) · [Review materials](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/research/12.26/CertHead-Phase-12.26-Review.zip)

[Research software and supporting files](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.26) · [File checksums](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/research/12.26/SHA256SUMS.txt) · [Citation](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/CITATION.cff)

<a id="scientific-findings"></a>

## What does the rule have to achieve?

The software checks how accurately the service predicts failure, how often it fails overall and how often it fails without a call. It also checks whether the service can handle the calls and whether the rule costs less than using either site alone.

The recipient sees messages that include random variation and the instruction they produce. For one decision, changing a single binary input can make any event visible to that recipient at most four times as likely. The same limit applies in reverse. The guarantee excludes prompts, answers, model training, timing, logs and repeated decisions.

## What does an unresolved result mean?

The evidence can support the rule, show that it fails or leave the question open. A separate check in the [methods archive](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Methods.zip) shows why the distinction matters. In a restricted model of the sample, RC3 can leave the question open even when no single pattern of errors and missing records consistent with the evidence meets all five requirements. The separate check can settle this question exactly within that model.

The project also used a second program to check 95 inputs. The programs agreed on the bounds for the frequency of calls and how far each performance measure lay from its limit.

## Illustration with language models

Both sites use the same language model to judge whether a passage supports a statement. Either a wrong judgment or a missing record counts as a failure. The study assumes a 12% chance that each site lacks the record, with at most a 2% chance that both lack it. Across all calls, at most 5% may arrive late.

For 2,147 cases from the Stanford Natural Language Inference dataset (SNLI), the highest expected failure rate under the allowed conditions was 17.1183% with the first site alone and 16.4097% with the rule. On a separate set of 1,000 SciTail cases, the same rule failed at least one requirement.

The study assumed how often records would be missing, how late help might arrive and what calls would cost. The results cannot establish future performance or financial return.

<a id="reproduction"></a>

## How can readers check the result?

The [review package](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Review.zip) supplies eight artificial cases without answers. For an independent test, reviewers record and submit their predictions before looking at the solutions. To reproduce the published examples, readers can use the [complete software kit](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-RC3.zip).

A checksum identifies the exact file used. The kit’s SHA-256 checksum is `db73bb4091f3d6dfc5dbb99ff99d3d16e906e48ee54ab6d4eca1298a595c63f6`. After the checksum matches a trusted reference, the commands below run from the main folder of the extracted kit with CPython 3.12 or 3.13.

```sh
python -ISB run.py demo access --summary
python -ISB run.py demo science --summary
python -ISB run.py demo limited --summary
python -ISB check.py --full
```

The kit includes all three Python installation files, or wheels, for use in a new environment without internet access. The standalone wheel and source archive allow inspection of the implementation. The option to export summary counts applies to the 15 registered service studies. The custom example already uses counts. Repeating the model predictions requires separate model and source files.

The experiment uses the [v2.1.0 predictor](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). The [RC2 study](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.19-rc2) and [joint assessment in v2.2.0](https://mohitkumarrostock.github.io/CertHead/joint.html) use different definitions and assumptions. External replication and service performance require separate evidence. A verified result gives no permission to run a service.

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
