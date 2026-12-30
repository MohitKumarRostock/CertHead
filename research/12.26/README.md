# Joint privacy and risk certification for decision services

**Research software RC3 · `certhead-unified 0.1.0rc3`**

A service can ask a second procedure for help when the primary procedure lacks evidence. Whether this intervention helps depends on the errors shared by the procedures, the availability of evidence and the delay before help arrives. The RC3 study evaluates a fixed rule using public counts.

[Independent evaluation](https://github.com/MohitKumarRostock/CertHead/blob/main/docs/integrated-evaluation.md) · [Technical study](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26.pdf) · [Demonstration](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-Demonstration.html) · [Review materials](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/research/12.26/CertHead-Phase-12.26-Review.zip)

[Research software and supporting files](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.26) · [File checksums](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/research/12.26/SHA256SUMS.txt) · [Citation](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/CITATION.cff)

## Scientific findings

The assessment checks prediction loss, overall failure, failure among cases without a call, call capacity and cost relative to each procedure used alone. The privacy comparison covers the randomized messages and the resulting instruction for a single decision. For the specified rule, changing one input bit can increase the probability of any observable event by at most a factor of four in either direction. This statement excludes prompts, answers, model fitting, timing, logs and repeated decisions.

A second implementation reproduced the bounds on performance margins and call rates for 95 inputs. These comparisons took place within the project. In a restricted sample model, RC3 can return an unresolved finding even when no distribution consistent with the evidence satisfies all five performance requirements. The [methods archive](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Methods.zip) provides an exact test of that possibility.

## Illustration with language models

Two sites use the same language model to judge whether a passage supports a statement. An incorrect judgment or a missing supporting record counts as a failure. Each site lacks the record with probability 0.12. The probability that both lack it is at most 0.02. At most 5% of calls may be late in aggregate.

For 2,147 cases from the Stanford Natural Language Inference dataset (SNLI), the worst expected failure probability was 0.171183 for the primary procedure alone and 0.164097 with intervention. The same rule failed to meet the requirements on a separate set of 1,000 SciTail cases. Availability, delay and charges were assumptions. These results establish neither future service performance nor financial return.

## Reproduction

For a prospective evaluation, the [review package](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Review.zip) contains eight artificial cases without solutions. Evaluators deposit their predictions before opening worked results. Reproduction of the published examples uses the [complete software kit](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-RC3.zip).

The SHA-256 digest of the kit is `db73bb4091f3d6dfc5dbb99ff99d3d16e906e48ee54ab6d4eca1298a595c63f6`. The following commands assume a copy verified against a trusted reference and a working directory at the root of the extracted kit. They use CPython 3.12 or 3.13.

```sh
python -ISB run.py demo access --summary
python -ISB run.py demo science --summary
python -ISB run.py demo limited --summary
python -ISB check.py --full
```

The kit contains all three wheels for installation in a clean offline environment. The standalone wheel and source archive allow inspection of the implementation. The aggregate export option applies to the 15 registered service studies. The custom example already contains aggregate counts. Running the models again requires separate model and source files.

The study uses the [v2.1.0 predictor](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). The [RC2 study](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.19-rc2) and [joint assessment in v2.2.0](https://mohitkumarrostock.github.io/CertHead/joint.html) use separate specifications. The comparisons establish neither independent replication nor service validation. Verification of an RC3 result grants no operating permission.

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
