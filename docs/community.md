---
title: Reproducible examples and independent evaluation
description: Three notebooks demonstrate binary classification, bounded regression and verification of recorded decisions using synthetic data or public results.
hide: [toc]
---

<a id="community-and-notebooks"></a>

# Reproducible examples and independent evaluation

The three notebooks illustrate prediction with a fixed encoder. They cover binary classification, monitoring of a regression model and verification of decisions. Each runs on a CPU and installs [CertHead v2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) in the first cell. The notebooks require no local copy of the repository.

The [evaluation kit](evaluation.md) supports reproduction of the historical decisions. The [v2.2.0 joint assessment](joint.md) provides a separate comparison of a primary procedure and an alternative under stated assumptions about dependence and disclosure.

The [prediction demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) explains the nine requirements. A [language-model illustration](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) shows how the distribution of requests affects expected demand for review. Neither demonstration authorizes predictions.

## Choose a notebook

Use a separate kernel with Python 3.10 or later. In Colab, inspect the code and select **Runtime → Run all**. In Jupyter, download the notebook from GitHub and run the cells in order. The examples require no API keys, cloud storage or data uploads. Hosted runs should use only the supplied public or synthetic data.

<div class="ch-lessons" markdown="1">
<div markdown="1">

**02 &nbsp; / &nbsp; Binary classification**

### Fit a privacy-preserving classifier

A classifier uses synthetic temperature readings to flag bearings for inspection. The notebook compares limits of 45% and 10% on the expected fraction flagged. A separate experiment reduces the screening set to 50 records and examines whether training can proceed.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb)

</div>
<div markdown="1">

**03 &nbsp; / &nbsp; Bounded regression**

### Monitor and recertify

The regression model estimates power output from synthetic measurements. The limit on the expected review fraction is 45% for the first two evaluations, 10% for the third and 45% for the fourth. After each evaluation, the notebook tests whether the previous authorization has ceased to permit decoding, even when the same model qualifies again.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb)

</div>
<div markdown="1">

**01 &nbsp; / &nbsp; Reproducibility**

<a id="audit-a-decision"></a>

### Verify model selection decisions

The verifier reconstructs five model selection decisions from a simulation with historical wind turbine measurements. In the third period the target range spans 1,600 kW. The notebook multiplies the square root of the upper bound on normalized mean squared error by 1,600 kW to obtain an upper bound on root mean squared error. A separate check changes one count in a copy of the results and tests whether the verifier detects it.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb)

</div>
</div>

For a formal evaluation, begin with [installation in a clean environment](validation.md#v1-install-from-a-clean-environment) and use the source tagged `v2.1.0`. The notebooks reside on the `main` branch. Record the [Git commit for each notebook](https://github.com/MohitKumarRostock/CertHead/commits/main/notebooks/) so that another reader can run the same code.

## Contribute an evaluation

1. Choose a claim from the [validation protocol](validation.md). Record the test method and expected outcome before running the test. For a mathematical check, complete the derivation before consulting the reference solution.
2. Save the [report template](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/validation/REPORT_TEMPLATE.md) locally. Include all attempts, unexpected results and obstacles. For example, if the test requires an expired authorization to block a prediction, the test succeeds when the service withholds it.
3. Share only a summary that the data owner has approved for disclosure. [Submit a report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or open a [public GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml). Listing the result on the [dashboard](dashboard.md) requires separate consent.

Use the [private reporting process](https://github.com/MohitKumarRostock/CertHead/security/policy) for suspected privacy leaks, incorrect certificates or unauthorized predictions. Never post raw records, identifiers, privacy databases, credentials or confidential logs.

<a id="application-gallery"></a>

## Applications of fixed encoders

An encoder maps an input to features. CertHead accepts several [encoder architectures](own-data.md#choose-an-encoder). Each prediction head uses one feature divided into two to four intervals. The encoder, preprocessing, feature and interval boundaries must be fixed independently of protected records.

| Evaluation task | Application | Available evidence |
|---|---|---|
| [Model selection and authorization](wind.md) | Wind energy | The study used historical wind speed, wind direction and power measurements. It simulated label delays and costs. |
| [Binary classification](tutorial.md) | Machinery inspection | A synthetic example using temperature rise shows how a stricter limit on expected reviews can prevent authorization. |
| [Monitoring and recertification](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) | Power estimation | The regression example uses four separate sets of synthetic measurements. |
| Defect detection | Visual inspection | A proposed V8 trial would evaluate a defect score from a fixed image classifier. |
| Document review | Text triage | A proposed V8 trial would evaluate a fixed text encoder and a public scoring rule. |

## Ask, report or contribute

| Purpose | Destination |
|---|---|
| Ask about a guarantee or integration | [GitHub Q&A](https://github.com/MohitKumarRostock/CertHead/discussions/categories/q-a) |
| Share a public example | [Show and tell](https://github.com/MohitKumarRostock/CertHead/discussions/categories/show-and-tell) |
| Report a setup or documentation problem | [Integration form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=integration.yml) |
| Suggest a feature or notebook | [Feature request](https://github.com/MohitKumarRostock/CertHead/issues/new?template=feature.yml) |
| Contribute a fix | [Contribution guide](https://github.com/MohitKumarRostock/CertHead/blob/main/CONTRIBUTING.md) |
| Cite the software and research | [Citation guide](citation.md) |

In a **shadow trial**, the existing process remains responsible for decisions. Predictions cannot influence those decisions. The [operating guide](operations.md) and [limitations](limitations.md) describe the necessary controls.
