---
title: Independent evaluation of CertHead
description: Independent evaluations can test privacy claims, verify model decisions or study how a proposed application behaves under actual operating conditions.
hide: [toc]
---

<a id="which-certhead-claim-would-you-test"></a>

<a id="independent-evaluation-of-certhead"></a>

# Which part of CertHead would you like to test?

You can repeat a software calculation, check a mathematical claim or see whether a method would fit a service. These activities answer different questions. A calculation can be correct even when a proposed use would fail.

| Question | Evaluation |
|---|---|
| Should a service ask a second source for help? | The [v2.2.0 kit](evaluate.md) tests how calling for help affects errors, costs and the information disclosed to an observer. |
| Can a model make reliable predictions while limiting disclosure? | The [v2.1.0 study](validation.md) covers installation, model selection, mathematical checks, privacy and use in a proposed setting. |
| How do earlier research models compare? | The [research candidate RC3 protocol](integrated-evaluation.md) covers eight artificial cases. The [RC2 protocol](research-evaluation.md) specifies its own evidence and test conditions. |

**Fixed-encoder evaluation in v2.1.0** · [Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Evaluation kit](evaluation.md) · [Report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/)

## What can I test in the prediction study?

The numbers V1 to V8 below identify the eight checks for version 2.1.0. An evaluation report needs the exact version tested.

For an independent mathematical review, use the [V3 worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) before consulting the reference results in the protocol or dashboard.

<div class="ch-lessons ch-tracks" markdown="1">
<div markdown="1">

**01 &nbsp; / &nbsp; Python users**

<a id="reproduce-a-model-decision"></a>

<a id="verify-model-selection"></a>

### Can I repeat the model choices?

The kit repeats five decisions from a simulation using historical wind measurements. It changes a copy of the record to say there were 61 assessments instead of 60. The test checks whether the verifier notices the change.

[Run the check](reproduce.md)

</div>
<div markdown="1">

**02 &nbsp; / &nbsp; Independent reviewers**

<a id="check-the-method"></a>

<a id="review-risk-and-privacy-guarantees"></a>

### Can I derive the result myself?

In V3, a reviewer finds the smallest prediction error for a decision tree and compares how likely the same message is for different inputs. The reviewer records both results before reading the solution or code. V5 checks how privacy loss adds up.

[Open the worksheet without answers](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md)

</div>
<div markdown="1">

**03 &nbsp; / &nbsp; Application teams**

<a id="test-a-different-encoder"></a>

### Can I use a different model to produce features?

An encoder converts inputs into numbers called features. A study team records its choice of encoder, data preparation, feature and interval boundaries in a dated plan before accessing protected records.

[Plan an application](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/APPLICATION_PLAN.md)

</div>
<div markdown="1">

**04 &nbsp; / &nbsp; Industrial partners**

<a id="observe-a-live-process"></a>

### Can I observe a working service safely?

In a shadow evaluation the model runs alongside the regular process. Its predictions cannot affect decisions or equipment. Operators retain control and the original records stay at the site.

[Review the shadow procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/SHADOW_TRIAL.md)

</div>
</div>

<a id="define-success-before-you-start"></a>

## What should I record before testing?

| Evaluation | What to specify in advance |
|---|---|
| Reproduction | Identify the software version, evidence identifier, operating system, Python version and number of planned attempts. |
| Privacy review | Define the unit protected by differential privacy and the information released. State whether the same record can appear in more than one dataset or serve more than one purpose. |
| Application at a site | Identify the groups to evaluate. Specify how many cases the team can review in a given period and what operators will do when the model withholds a prediction. Complete the plan before accessing protected records. |

The [evidence guide](evidence.md) separates results you can reproduce with version 2.1.0 from experiments using a research prototype. Those experiments examined differences between groups and whether a review team had enough places for all requests.

<a id="reproduce-five-decisions"></a>

<a id="reproduce-model-selection-decisions"></a>

## Illustration with historical measurements

A [wind power simulation](wind.md) evaluated 12 models on five occasions. The selected model passed all nine checks each time. On one occasion permission expired before new measurements arrived. The service withheld 36 predictions while it waited. The verifier checks which model the service chose and when it could make predictions.

The [evaluation kit](reproduce.md) works offline with a saved package. It records results in a local JSON file. A second program repeats the model choices from the published lower and upper bounds.

The standalone script prints the results directly to the console.

1. In a local copy of the [report template](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/REPORT_TEMPLATE.md), specify the expected results and number of attempts for [installation (V1), decision verification (V2) and detection of altered evidence (V4)](validation.md#v1-install-from-a-clean-environment). Disclose prior involvement and any assistance received.
2. [Inspect the standalone script](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/benchmark.py) and save it as `benchmark.py` in an empty folder. Compare the hash it specifies for the Python package file (the wheel) with the [release record](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md). Record the exact source commit or the script hash printed by the program.
3. Run the following command from that folder with Python 3.10 or later and `venv`. The script needs internet access to install the package from PyPI. It removes the temporary environment and sends no report.

```sh
python -I benchmark.py --reproduce
```

| Check | What to inspect |
|---|---|
| V1 · Installation | The wheel hash, dependencies and software version agree with the v2.1.0 release. |
| V2 · Model selection | The original file passes verification. The five decisions match the [recorded sequence](validation.md#model-selection-verification). Verification grants no permission to make predictions. |
| V4 · Altered evidence | Increasing the report count by one causes the verifier to report an evidence mismatch. An unrelated error leaves this test unresolved. |

If the command stops, consult the [manual procedure](validation.md). Record the last completed step, the obstacle and any assistance. A missing dependency can block an experiment. A result that contradicts the expected outcome requires investigation. Logs and sensitive details must remain private.

The [verification notebook](community.md#verify-model-selection-decisions) explains the procedure. The study simulated delays and costs. Verifying the published results uses no additional privacy budget. Performance at another site remains unknown.

<a id="share-what-happened"></a>

<a id="report-the-evaluation-results"></a>

## What happens to a report?

The full report stays with the evaluator. There are two ways to share a summary.

- [Send a summary without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/). A maintainer receives the submission. Publication of a summary is optional and requires separate consent.
- [Open a validation report](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) if the summary is approved for sharing. **The issue and your GitHub username become public immediately.**

For a reproduction, select V2 as the primary experiment. Report the outcomes for V1, V2 and V4 separately in the same submission. Describe the procedure and observations, including failed, blocked and inconclusive attempts.

An application trial can follow the registered plan even if no model qualifies. The report records these two findings separately.

A dashboard listing requires separate consent. For an application trial (V8), an additional choice covers publication of the application and encoder registration numbers and whether the trial observed a real industrial process.

Reports must exclude individual records, sensitive identifiers, logs, privacy ledgers and confidential designs. The [private reporting channel](https://github.com/MohitKumarRostock/CertHead/security/policy) covers suspected privacy violations, incorrect certificates and unauthorized predictions.

A second person checks the evidence. That review can confirm that an experiment failed. The [dashboard](dashboard.md#phase-2-progress) tracks progress towards the following goals.

- Five independent reproduction reports.
- Two independent reviews of the mathematics or privacy accounting.
- Two external applications using distinct fixed encoders.
- One industrial shadow evaluation alongside actual operations.

An industrial shadow evaluation can also count toward the target for external applications.

[Ask a public question](https://github.com/MohitKumarRostock/CertHead/discussions/categories/q-a) · [Get installation help](https://github.com/MohitKumarRostock/CertHead/issues/new?template=integration.yml) · [Cite the research and software](citation.md)
