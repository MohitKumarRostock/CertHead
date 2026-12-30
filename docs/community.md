---
title: Practical studies of prediction, workload and reliability
description: Three Python notebooks show how review capacity affects model selection, when permission to predict expires and how to verify a recorded decision.
hide: [toc]
---

<a id="community-and-notebooks"></a>

<a id="reproducible-examples-and-independent-evaluation"></a>

<a id="three-ways-to-test-a-prediction-service"></a>

# Prediction, review workload and reliability

Model selection depends on both predictive accuracy and the number of cases that a team can review. A model that qualifies for a trial can later lose authorization if the evidence supporting its use expires. Three notebooks use [CertHead v2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) to illustrate these conditions and show how to verify a recorded decision.

The [evaluation kit](evaluation.md) reproduces the historical model choices without a notebook. A separate [v2.2.0 study](joint.md) considers an AI service that can request a missing record from a second source. The benefit depends on how often both sources lack the same record. The privacy analysis depends on what an observer can see when the service decides whether to make a request.

Two examples run in a browser. The [prediction demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) explains the nine requirements for model selection. A [language-model illustration](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) shows how the composition of a batch of requests affects expected review workload. Neither demonstration authorizes predictions.

<a id="choose-a-notebook"></a>

<a id="which-notebook-fits-your-question"></a>

## Choosing a notebook

Each notebook runs on a CPU in a separate session with Python 3.10 or later. The first code cell installs the package. The examples require no repository copy, API keys, cloud storage or data uploads. Use only the supplied public or synthetic data in a hosted session.

Review the code before execution. In Colab, select **Runtime → Run all** to execute the cells in order. For Jupyter, download the notebook from GitHub and run its cells in the same order.

<div class="ch-lessons" markdown="1">
<div markdown="1">

**02 &nbsp; / &nbsp; Binary classification**

<a id="fit-a-privacy-preserving-classifier"></a>

<a id="how-many-inspections-are-enough"></a>

### Fault detection under a review limit

A classifier uses synthetic temperature readings to flag bearings for inspection. The notebook compares limits of 45% and 10% on the expected fraction sent for inspection. It also tests whether 50 records provide enough evidence to justify training.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb)

</div>
<div markdown="1">

**03 &nbsp; / &nbsp; Bounded regression**

<a id="monitor-and-recertify"></a>

<a id="when-can-predictions-resume"></a>

### Suspension and renewed permission

The candidate models estimate power from synthetic measurements. The models remain fixed throughout four evaluations. The review limit is 45% for the first two periods, falls to 10% for the third and returns to 45% for the fourth. The notebook checks that each decision ends the previous authorization, even when the same model qualifies again.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb)

</div>
<div markdown="1">

**01 &nbsp; / &nbsp; Reproducibility**

<a id="audit-a-decision"></a>

<a id="verify-model-selection-decisions"></a>

<a id="can-a-reviewer-reproduce-the-decisions"></a>

### Reproducing a model choice

The notebook reconstructs five model selection decisions from a simulation using historical turbine measurements. It expresses a bound on prediction error in kilowatts and tests whether changing one recorded count causes verification to fail.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb)

</div>
</div>

For a formal evaluation, follow the [installation procedure](validation.md#v1-install-from-a-clean-environment) in a clean environment with the source tagged `v2.1.0`. The notebooks on the `main` branch can change. Record the [Git commit for each notebook](https://github.com/MohitKumarRostock/CertHead/commits/main/notebooks/) so that other evaluators can identify the exact code.

**Conversion to kilowatts.** Notebook 01 compares estimated and measured power on a scale from 0 to 1. The mean squared error is the average of the squared differences. For the third period, the notebook takes the square root of the upper bound on mean squared error and multiplies it by the 1,600 kW range. The result is an upper bound on root mean squared error in kilowatts.

<a id="contribute-an-evaluation"></a>

<a id="what-makes-an-evaluation-useful-to-another-team"></a>

<a id="evidence-another-team-can-check"></a>

## Evidence for independent evaluation

1. **Assessment plan.** The [validation protocol](validation.md) identifies testable claims. Evaluators record the method and expected result before testing. For an independent mathematical assessment, reviewers derive their results before consulting the reference solution.
2. **Complete record of attempts.** The [local report template](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/validation/REPORT_TEMPLATE.md) covers obstacles and unexpected results. A successful test may require the service to withhold a prediction, for example after authorization expires.
3. **Permission to share results.** The data owner must approve the summary before disclosure. Evaluators can [submit a report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or open a [public GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml). Listing the result on the [dashboard](dashboard.md) requires separate consent.

Suspected privacy leaks, incorrect certificates and unauthorized predictions require the [private reporting process](https://github.com/MohitKumarRostock/CertHead/security/policy). Raw records, identifiers, privacy databases, credentials and confidential logs must remain private.

<a id="application-gallery"></a>

<a id="applications-of-fixed-encoders"></a>

<a id="which-applications-have-been-studied"></a>

## Completed examples and proposed applications

Each example begins with an **encoder**, a function that converts an input into numerical features. A candidate model uses one feature divided into two to four intervals. The study design must specify the encoder, input preparation, feature and interval boundaries independently of protected records. CertHead supports several [types of encoder](own-data.md#choose-an-encoder).

The table distinguishes completed examples from proposed studies of new applications. The evaluation protocol designates a study of a new application as V8.

| Evaluation task | Application | Available evidence |
|---|---|---|
| [Model selection and permission to predict](wind.md) | Wind energy | The study used historical wind speed, direction and power measurements. Delays and costs were simulated. |
| [Binary classification](tutorial.md) | Machinery inspection | Synthetic temperature readings illustrate why a stricter review limit can prevent a model from qualifying. |
| [Repeated evaluation](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) | Power estimation | A regression model was tested on four separate sets of synthetic measurements. |
| Defect detection | Visual inspection | A proposed V8 trial would test a defect score from a fixed image classifier. |
| Document review | Prioritizing texts | A proposed V8 trial would test a fixed text encoder and public scoring rule. |

<a id="ask-report-or-contribute"></a>

<a id="where-to-ask-questions-and-share-work"></a>

## Questions, contributions and reporting

| Purpose | Destination |
|---|---|
| Ask about a guarantee or integration | [GitHub Q&A](https://github.com/MohitKumarRostock/CertHead/discussions/categories/q-a) |
| Share a public example | [Show and tell](https://github.com/MohitKumarRostock/CertHead/discussions/categories/show-and-tell) |
| Report a setup or documentation problem | [Integration form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=integration.yml) |
| Suggest a feature or notebook | [Feature request](https://github.com/MohitKumarRostock/CertHead/issues/new?template=feature.yml) |
| Contribute a fix | [Contribution guide](https://github.com/MohitKumarRostock/CertHead/blob/main/CONTRIBUTING.md) |
| Cite the software and research | [Citation guide](citation.md) |

In a **shadow trial**, the model runs alongside the existing process. Its predictions cannot influence actual decisions. The [operating guide](operations.md) and [limitations](limitations.md) describe the controls this requires.
