<a id="joint-privacy-and-risk-certification-for-decision-services"></a>

<a id="can-a-second-source-help-when-evidence-is-missing"></a>

# The value of a second source when evidence is missing

**CertHead · Joint privacy and risk certification for trustworthy AI**

**Research software RC3 · `certhead-unified 0.1.0rc3`**

An AI service may require a supporting record before it can return an answer. Two sites may have access to the same model judgment but differ in the records they hold. If the first site lacks a record, consulting the second site may restore access. The consultation cannot correct an error in the shared judgment.

CertHead evaluates a fixed rule for contacting the second site. A request to the second site, termed a **call**, may reveal that the first site lacks a record. The assessment therefore considers disclosure, failure rates, capacity and cost together.

[Independent evaluation](integrated-evaluation.md) · [Technical study](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26.pdf) · [Demonstration](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-Demonstration.html) · [Review materials](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Review.zip)

<a id="scientific-findings"></a>

<a id="what-does-the-rule-have-to-achieve"></a>

## Joint requirements for the decision rule

The software evaluates five performance requirements. These concern the accuracy of predicted failure probabilities, the failure rate across all requests, the failure rate among requests without a call, the frequency of calls relative to available capacity and the expected cost relative to each site used alone.

The recipient observes randomized messages and the instruction derived from them. For one decision, changing one binary input may increase the probability of any observable event by at most a factor of four. The same bound applies in the reverse direction. The guarantee excludes prompts, answers, model training, timing, logs and repeated decisions.

<a id="what-does-an-unresolved-result-mean"></a>

## Joint feasibility under incomplete evidence

An assessment may support a rule, exclude it or leave the decision unresolved. In particular, the evidence may allow each performance requirement to hold separately, yet fail to admit a single set of conditions that satisfies all five.

The [methods archive](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Methods.zip) tests whether any single distribution of errors and missing records consistent with the evidence satisfies all five requirements. For the restricted model of the sample considered in the study, the calculation can exclude every possibility even when RC3 leaves the decision unresolved.

The project compared two programs on 95 inputs. The programs agreed on the bounds for the frequency of calls and the difference between each performance measure and its limit.

## Illustration with language models

A language model judged whether a passage supported a statement. Both sites used the same judgment. The service had to return the judgment and the supporting passage. An incorrect judgment or a missing passage counted as a failure. The study assumed that each site lacked the passage on 12% of requests, both sites lacked it on at most 2% and at most 5% of calls arrived late.

For 2,147 cases from the Stanford Natural Language Inference dataset (SNLI), the maximum expected failure rate under the assumed conditions was 17.1183% with the first site alone and 16.4097% with the rule. On a separate set of 1,000 SciTail cases, the same rule failed at least one requirement.

The [study record](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/ATTRIBUTION.txt) identifies the models and the cases used in each calculation. The [v2.2.0 illustration](language-models.md) uses the two SNLI group error counts under a different specification of what an observer sees. The privacy factors depend on that choice.

The RC3 study assumes that judgment errors are independent of the two sites’ joint availability within each group. The [2.2.0 calculation](language-models.md#relation-to-the-earlier-study) relaxes that assumption and includes additional charges. These changes explain the difference between the two savings at the same recorded error counts.

The results use assumed availability, delays and prices. Performance on one collection of requests does not establish performance on another.

<a id="when-would-the-additional-call-justify-its-cost"></a>

## Evidence for a cost comparison

A service operator needs to measure how often the second site alone has the passage, how often its response arrives in time and what each consultation costs. A late response may incur the full charge without preventing a failure. The cost comparison with each site operating alone identifies assumptions for a prospective study. It provides no estimate of financial return.

<a id="reproduction"></a>

<a id="how-can-readers-check-the-result"></a>

## Independent assessment and reproduction

The [review package](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Review.zip) contains eight synthetic cases without solutions. Independent reviewers record and submit their predicted outcomes before consulting the solutions. The [complete software kit](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-RC3.zip) supports reproduction of the published examples.

A checksum identifies the exact file used. The kit’s SHA-256 checksum is `db73bb4091f3d6dfc5dbb99ff99d3d16e906e48ee54ab6d4eca1298a595c63f6`. After the checksum matches a trusted reference, the commands below run from the main folder of the extracted kit with CPython 3.12 or 3.13.

```sh
python -ISB run.py demo access --summary
python -ISB run.py demo science --summary
python -ISB run.py demo limited --summary
python -ISB check.py --full
```

The kit includes all three Python installation files, or wheels, for use in a new environment without internet access. The option to export summary counts applies to the 15 registered service studies. The custom example already uses counts. Repeating the model predictions requires separate model and source files.

The experiment uses the [v2.1.0 predictor](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). The [RC2 study](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.19-rc2) and [joint assessment in v2.2.0](joint.md) use different definitions and assumptions. External replication and service performance require separate evidence. Verification grants no permission to operate a service.
