<a id="joint-privacy-and-risk-certification-for-decision-services"></a>

# Can a second source help when evidence is missing?

**CertHead · Joint privacy and risk certification for trustworthy AI**

**Research software RC3 · `certhead-unified 0.1.0rc3`**

Two sites can use the same model but have different access to supporting records. A call can recover missing evidence if the second site has the record and replies in time. The sites can also share a model error that a call cannot correct. CertHead examines whether one rule for making calls meets limits on disclosure, failures, capacity and cost together.

[Independent evaluation](https://github.com/MohitKumarRostock/CertHead/blob/main/docs/integrated-evaluation.md) · [Technical study](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26.pdf) · [Demonstration](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-Demonstration.html) · [Review materials](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/research/12.26/CertHead-Phase-12.26-Review.zip)

[Research software and supporting files](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.26) · [File checksums](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/research/12.26/SHA256SUMS.txt) · [Citation](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/CITATION.cff)

<a id="scientific-findings"></a>

## What does the rule have to achieve?

The software checks how accurately the service predicts failure, how often it fails overall and how often it fails without a call. It also checks whether the service can handle the calls and whether the rule costs less than using either site alone.

The recipient sees messages that include random variation and the instruction they produce. For one decision, changing a single binary input can make any event visible to that recipient at most four times as likely. The same limit applies in reverse. The guarantee excludes prompts, answers, model training, timing, logs and repeated decisions.

## What does an unresolved result mean?

The evidence may support the rule, show that a requirement fails or leave the question open. Some tests check each requirement separately. The conditions that satisfy one requirement may be incompatible with the conditions that satisfy another.

The [methods archive](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Methods.zip) tests whether any single distribution of errors and missing records can satisfy all five performance requirements at once. For the restricted model of the sample studied here, this calculation can rule out every possibility even when RC3 leaves the decision open.

The project also used a second program to check 95 inputs. The programs agreed on the bounds for the frequency of calls and how far each performance measure lay from its limit.

## Illustration with language models

Both sites use the same language model to decide whether a passage supports a statement. The service must supply the judgment and the passage. A wrong judgment or a missing passage counts as a failure. The study assumes that each site lacks the passage on 12% of requests, that both lack it on at most 2% and that at most 5% of calls arrive late.

For 2,147 cases from the Stanford Natural Language Inference dataset (SNLI), the highest expected failure rate under the allowed conditions was 17.1183% with the first site alone and 16.4097% with the rule. On a separate set of 1,000 SciTail cases, the same rule failed at least one requirement.

The study assumed availability, delay and prices. The results on one collection do not establish performance on another.

## When would the additional call justify its cost?

The operator needs to know how often only the second site has the passage, how often help arrives in time and what each call costs. A late call can incur the full charge without preventing a failure. Comparing those costs against both sites operating separately can show which assumptions a prospective study needs to test. The calculation does not measure financial return.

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
