---
title: Independent evaluation of CertHead
description: Independent studies can examine the mathematical guarantees, reproduce software decisions and assess the conditions of a proposed application.
hide: [toc]
---

<a id="which-certhead-claim-would-you-test"></a>

<a id="independent-evaluation-of-certhead"></a>

<a id="which-part-of-certhead-would-you-like-to-test"></a>

# Independent assessment of CertHead

A software test establishes whether a team can reproduce a recorded decision from the supplied evidence. A mathematical review examines whether the conclusion follows from the assumptions. A study in an operating service assesses whether those assumptions describe the intended setting. The type of evidence required therefore depends on the claim under review.

| Subject of the assessment | Evaluation |
|---|---|
| Use of a second source | The [2.2.0 intervention kit](evaluate.md) covers three synthetic decisions and four language-model cases. The [intervention register](intervention-results.md) separates the checks of those calculations from independent review and service studies. |
| Private prediction | The [v2.1.0 study](validation.md) covers software installation, model selection, mathematical guarantees, privacy and application to a proposed task. |
| Research models | The [research candidate RC3 protocol](integrated-evaluation.md) assesses a specified rule on eight artificial cases. The [RC2 protocol](research-evaluation.md) examines whether any permitted rule can satisfy the requirements when two sources make some of the same errors. |

For a proposed change in how a service retrieves evidence, the [purchasing example](application.md#illustration-of-a-purchasing-decision) and [study plan](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/field-plan.md) identify which prices, delays and paired observations could change the decision. A separate [v2.2.0 reporting form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) accepts public, nonconfidential summaries.

**Prediction study in v2.1.0** · [Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Prediction kit · 2.1.0](evaluation.md) · [Report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/)

<a id="what-can-i-test-in-the-prediction-study"></a>

<a id="software-mathematical-and-application-studies"></a>

## Independent evaluation of private prediction

The v2.1.0 protocol assigns identifiers V1 to V8 to eight experiments. A reproducible report specifies both the software version and the experiments attempted.

An independent mathematical review begins with the [V3 worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md). The reviewer records the derivation before consulting the reference results in the protocol or dashboard.

<div class="ch-lessons ch-tracks" markdown="1">
<div markdown="1">

**01 &nbsp; / &nbsp; Python users**

<a id="reproduce-a-model-decision"></a>

<a id="verify-model-selection"></a>

<a id="can-i-repeat-the-model-choices"></a>

<a id="reproducing-model-choices"></a>

### Reproducibility of model selection

The kit reconstructs five model choices from a simulation based on historical wind measurements. A separate test changes the number of reported candidate assessments from 60 to 61 in a copy of the evidence. The verifier must reject the copy specifically because of this discrepancy.

[Run the check](reproduce.md)

</div>
<div markdown="1">

**02 &nbsp; / &nbsp; Independent reviewers**

<a id="check-the-method"></a>

<a id="review-risk-and-privacy-guarantees"></a>

<a id="can-i-derive-the-result-myself"></a>

<a id="checking-the-mathematics"></a>

### Mathematical guarantees

In V3, a reviewer derives the minimum prediction error for a decision tree and compares the probabilities of observing the same message for different inputs. The reviewer records both results before consulting the solution or code. V5 examines how successive disclosures contribute to total privacy loss.

[Open the worksheet without answers](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

</div>
<div markdown="1">

**03 &nbsp; / &nbsp; Application teams**

<a id="test-a-different-encoder"></a>

<a id="can-i-use-a-different-model-to-produce-features"></a>

<a id="evaluating-a-different-source-of-features"></a>

### Assessment of a feature extractor

An **encoder** converts inputs into numerical features. The choice of encoder determines which information a prediction model can use. Before accessing protected records, the team specifies the encoder, input preparation, selected feature and interval boundaries in a dated plan.

[Plan an application](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md)

</div>
<div markdown="1">

**04 &nbsp; / &nbsp; Industrial partners**

<a id="observe-a-live-process"></a>

<a id="can-i-observe-a-working-service-safely"></a>

<a id="observing-a-service-without-changing-its-decisions"></a>

### Evaluation alongside an operating service

In a **shadow evaluation**, the model produces predictions alongside the existing process. Operators retain control. The predictions cannot influence operational decisions or equipment, and the original records remain at the site.

[Review the shadow procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/SHADOW_TRIAL.md)

</div>
</div>

<a id="define-success-before-you-start"></a>

<a id="what-should-i-record-before-testing"></a>

<a id="planning-an-evaluation-before-testing"></a>

## Study design and evidence requirements

| Evaluation | Information specified in advance |
|---|---|
| Reproduction | Software version, evidence identifier, operating system, Python version and number of planned attempts. |
| Privacy review | Unit protected by differential privacy, information released and scope for reusing a record across datasets or purposes. |
| Application at a site | Groups to assess, number of cases that staff can review in each period and operator response when the model withholds a prediction. The plan must precede access to protected records. |

The [evidence guide](evidence.md) distinguishes studies that can be reproduced with version 2.1.0 from separate prototype experiments on differences in performance between groups and the probability of exceeding review capacity.

<a id="reproduce-five-decisions"></a>

<a id="reproduce-model-selection-decisions"></a>

## Illustration with historical measurements

A [wind power simulation](wind.md) compared 12 prediction models in five evaluations. Each selected model met all nine requirements. Between two evaluations, permission to predict expired before new measurements became available. The service withheld 36 predictions during this interval. The verifier reconstructs both the model choices and the periods of authorization.

The [evaluation kit](reproduce.md) works offline with a saved installation file and records the results in a local JSON file. A separate program reconstructs the same choices from the published lower and upper bounds.

<a id="checking-the-same-decisions-from-the-command-line"></a>

### Command-line verification

The standalone script performs three of the checks in the full kit. It displays the results in the terminal so that the evaluator can record them in a single report.

1. A local copy of the [report template](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/REPORT_TEMPLATE.md) records the expected results and planned attempts for [installation (V1), decision verification (V2) and detection of altered evidence (V4)](validation.md#v1-install-from-a-clean-environment). The report also describes prior involvement and any assistance received.
2. The evaluator [inspects the standalone script](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/benchmark.py) and saves it as `benchmark.py` in an empty folder. The expected checksum for the Python installation file, called a wheel, must agree with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). The report identifies the exact source commit or the script checksum printed by the program.
3. The command below runs in that folder with Python 3.10 or later and `venv`. The script requires internet access to obtain the package from PyPI. It removes the temporary environment and sends no report.

```sh
python -I benchmark.py --reproduce
```

| Check | What to inspect |
|---|---|
| V1 · Installation | The wheel hash, dependencies and software version agree with the v2.1.0 release. |
| V2 · Model selection | The original file passes verification. The five decisions match the [recorded sequence](validation.md#model-selection-verification). Verification grants no permission to make predictions. |
| V4 · Altered evidence | Increasing the report count by one causes the verifier to report an evidence mismatch. An unrelated error leaves this test unresolved. |

If the script stops, the [manual procedure](validation.md) describes each check separately. The report records the last completed step, the obstacle and any assistance. A missing dependency can prevent a test from running. A completed test that contradicts the expected result warrants investigation. Logs and sensitive details remain private.

The [verification notebook](community.md#verify-model-selection-decisions) explains this procedure. Verification of published results consumes no additional privacy budget. The study simulated delays and costs, so it cannot establish performance at another site.

<a id="share-what-happened"></a>

<a id="report-the-evaluation-results"></a>

<a id="what-happens-to-a-report"></a>

## Reporting results and assessing independence

The evaluator retains the full report and may share a summary through one of two channels.

- The [report form without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) sends a summary to a maintainer. Publication is optional and requires separate consent.
- A [GitHub validation report](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) is appropriate only for material approved for public disclosure. **GitHub displays the issue and username immediately.**

A reproduction report identifies V2 as the primary experiment and records the outcomes of V1, V2 and V4 separately. The report describes the procedure and all observations, including failed, blocked and inconclusive attempts.

An application trial may follow the registered plan even if no model qualifies. The report distinguishes adherence to the plan from model qualification.

A public listing on the dashboard requires separate consent. For a trial of a new application (V8), an additional consent option covers disclosure of the application and encoder registration numbers and whether the study observed an industrial process.

Reports must exclude individual records, sensitive identifiers, logs, privacy ledgers and confidential designs. The [private reporting channel](https://github.com/MohitKumarRostock/CertHead/security/policy) covers suspected privacy violations, incorrect certificates and unauthorized predictions.

A second person examines whether the evidence supports the reported outcome. Verification can therefore confirm that an experiment failed. The [dashboard](dashboard.md#phase-2-progress) tracks progress toward the following participation targets.

- Five independent reproduction reports.
- Two independent reviews of the mathematics or privacy accounting.
- Two external applications using distinct fixed encoders.
- One industrial shadow evaluation alongside actual operations.

An industrial shadow evaluation can also count toward the target for external applications.

[Ask a public question](https://github.com/MohitKumarRostock/CertHead/discussions/categories/q-a) · [Get installation help](https://github.com/MohitKumarRostock/CertHead/issues/new?template=integration.yml) · [Cite the research and software](citation.md)
