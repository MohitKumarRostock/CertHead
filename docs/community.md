---
title: Practical studies of prediction, workload and reliability
description: Three Python notebooks show how review capacity affects model selection, when permission to predict expires and how to verify a recorded decision.
hide: [toc]
---

<a id="community-and-notebooks"></a>

<a id="reproducible-examples-and-independent-evaluation"></a>

<a id="three-ways-to-test-a-prediction-service"></a>

# Prediction, review workload and reliability

A service can meet an accuracy target and still require more reviews than a team can provide. It can also lose permission to predict while waiting for new evidence. Three notebooks use [CertHead v2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) to explore these limits and show how another team can check the results.

For a check without a notebook, the [evaluation kit](evaluation.md) reproduces the historical model choices. A separate [v2.2.0 study](joint.md) asks when a service should seek assistance. Its results depend on how often both sources lack an answer and what a recipient can see.

Two examples run in a browser. The [prediction demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) explains each of the nine requirements. A [language-model illustration](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) shows how the mix of requests affects expected demand for review. Neither demonstration authorizes predictions.

<a id="choose-a-notebook"></a>

<a id="which-notebook-fits-your-question"></a>

## Choosing a notebook

Each notebook runs on a CPU in a separate Python 3.10 or later session. Its first code cell installs the package. The examples need no repository copy, API keys, cloud storage or data uploads. A hosted session should use only the public or synthetic data provided.

In Colab, **Runtime → Run all** executes the cells in order after you review the code. In Jupyter, the same sequence works with the notebook downloaded from GitHub.

<div class="ch-lessons" markdown="1">
<div markdown="1">

**02 &nbsp; / &nbsp; Binary classification**

<a id="fit-a-privacy-preserving-classifier"></a>

<a id="how-many-inspections-are-enough"></a>

### Fault detection under a review limit

A classifier uses synthetic temperatures to flag bearings for inspection. The notebook compares two limits on the fraction flagged on average, 45% and 10%. It then asks whether 50 records provide enough evidence to justify training.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb)

</div>
<div markdown="1">

**03 &nbsp; / &nbsp; Bounded regression**

<a id="monitor-and-recertify"></a>

<a id="when-can-predictions-resume"></a>

### Suspension and renewed permission

The candidate models estimate power from synthetic measurements. Their parameters stay fixed during the four evaluations. The review limit starts at 45% for two periods, falls to 10% and returns to 45%. The notebook checks that each new decision ends the previous permission, even when the same model qualifies again.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb)

</div>
<div markdown="1">

**01 &nbsp; / &nbsp; Reproducibility**

<a id="audit-a-decision"></a>

<a id="verify-model-selection-decisions"></a>

<a id="can-a-reviewer-reproduce-the-decisions"></a>

### Reproducing a model choice

A simulation uses historical turbine measurements. The notebook reconstructs five decisions, converts a bound on prediction error into kilowatts and tests whether changing one count in the record causes verification to fail.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb)

</div>
</div>

For a formal evaluation, the [installation procedure](validation.md#v1-install-from-a-clean-environment) uses a clean environment and the source tagged `v2.1.0`. The notebooks are on the `main` branch and can change. Recording the [Git commit for each notebook](https://github.com/MohitKumarRostock/CertHead/commits/main/notebooks/) lets someone else run the same code.

**How the notebook converts the error bound.** Notebook 01 compares power estimates with measurements on a scale from 0 to 1. Squaring the errors and averaging them gives the mean squared error. In the third period, taking the square root of its upper bound and multiplying by the 1,600 kW range gives an upper bound on root mean squared error in kilowatts.

<a id="contribute-an-evaluation"></a>

<a id="what-makes-an-evaluation-useful-to-another-team"></a>

## Evidence another team can check

1. **A question chosen in advance.** The [validation protocol](validation.md) identifies testable claims. An evaluator records the method and expected outcome before testing. An independent mathematical review requires a derivation before the reviewer sees the reference solution.
2. **A record of every attempt.** The [local report template](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/validation/REPORT_TEMPLATE.md) covers obstacles and unexpected results. A test can succeed when the service withholds a prediction. For example, that is the required outcome after authorization expires.
3. **Permission to share results.** The data owner must approve the summary before disclosure. Evaluators can [submit a report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or open a [public GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml). Listing the result on the [dashboard](dashboard.md) requires separate consent.

Suspected privacy leaks, incorrect certificates and unauthorized predictions require the [private reporting process](https://github.com/MohitKumarRostock/CertHead/security/policy). Raw records, identifiers, privacy databases, credentials and confidential logs must remain private.

<a id="application-gallery"></a>

<a id="applications-of-fixed-encoders"></a>

<a id="which-applications-have-been-studied"></a>

## Completed examples and proposed applications

Each example starts with an **encoder**, a function that turns an input into numerical features. A candidate model uses one feature divided into two to four intervals. The encoder, input preparation, feature and interval boundaries must all be chosen independently of protected records. CertHead supports several [types of encoder](own-data.md#choose-an-encoder).

The table separates completed examples from proposals for a new application study, called V8 in the evaluation protocol.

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
