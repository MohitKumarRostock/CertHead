---
title: Community and notebooks
description: Three notebooks demonstrate binary classification, bounded regression and verification of recorded decisions using synthetic data or public results.
hide: [toc]
---

# Community and notebooks

The three notebooks demonstrate how to train a binary classifier, evaluate a regression model over four periods and verify recorded decisions. Each notebook runs on a CPU and installs [certhead-ai 2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) in its first cell. You can run any notebook without downloading the repository.

The [demo and evaluation kit](evaluation.md) provide instructions for reproducing published results, checking the mathematical calculations and evaluating CertHead on other tasks.

The [interactive demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) explains the nine requirements before illustrating their use. A separate [language-service experiment](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) illustrates the effect of the request distribution on expected review workload. Neither demonstration authorizes predictions.

## Choose a notebook

Start a separate kernel with Python 3.10 or later. In Colab, inspect the code and select **Runtime → Run all**. In local Jupyter, download the notebook from GitHub and run the cells in order. The examples require no API keys, cloud drives or data uploads. On hosted services, use only the public or synthetic data supplied in the notebook.

<div class="ch-lessons" markdown="1">
<div markdown="1">

**02 &nbsp; / &nbsp; Binary classification**

### Fit a privacy-preserving classifier

A limit on expected review workload can affect whether a classifier qualifies for use. In this example, a classifier uses synthetic temperature readings to flag bearings for inspection. The notebook compares two limits on the expected fraction of bearings flagged for inspection, 45% and 10%. A separate experiment shows what happens when the screening set contains only 50 records.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb)

</div>
<div markdown="1">

**03 &nbsp; / &nbsp; Bounded regression**

### Monitor and recertify

The regression model estimates power output from synthetic data. The limit on the expected fraction of cases flagged for review is 45% in the first two evaluations, 10% in the third and 45% in the fourth. After each evaluation, the notebook checks that the software can no longer use the previous authorization to decode predictions. This restriction applies even if the same model qualifies again.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb)

</div>
<div markdown="1">

**01 &nbsp; / &nbsp; Reproducibility**

<a id="audit-a-decision"></a>

### Verify model selection decisions

The verifier reconstructs five model selection decisions from a simulation with historical wind turbine measurements. For the model selected in the third evaluation, the notebook converts the upper bound on normalized mean squared error to an upper bound on root mean squared error in kilowatts. It takes the square root of the bound and multiplies the result by 1,600 kW, the width of the target range. The notebook also tests whether the verifier detects a change to one count in a copy of the results.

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

An encoder maps an input to features. CertHead accepts several [encoder architectures](own-data.md#choose-an-encoder). The encoder, preprocessing, choice of feature and interval boundaries must be fixed independently of the protected records. During scheduled evaluations, each task-specific model uses one feature divided into two to four intervals.

| Evaluation task | Application | Available evidence |
|---|---|---|
| [Model selection and authorization](wind.md) | Wind energy | The study used historical wind speed, wind direction and power measurements. It simulated label delays and costs. |
| [Binary classification](tutorial.md) | Machinery inspection | A synthetic example using temperature rise shows how a stricter limit on expected reviews can prevent authorization. |
| [Monitoring and recertification](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) | Power estimation | The regression example uses four separate sets of synthetic measurements. |
| Visual inspection | An image classifier assigns a defect score to each image. | The V8 protocol describes how to evaluate this proposed application. |
| Text triage | A fixed text encoder and a public scoring rule assign a score to each document. | The V8 protocol describes how to evaluate this proposed application. |

## Ask, report or contribute

| Purpose | Destination |
|---|---|
| Ask about a guarantee or integration | [GitHub Q&A](https://github.com/MohitKumarRostock/CertHead/discussions/categories/q-a) |
| Share a public example | [Show and tell](https://github.com/MohitKumarRostock/CertHead/discussions/categories/show-and-tell) |
| Report a setup or documentation problem | [Integration form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=integration.yml) |
| Suggest a feature or notebook | [Feature request](https://github.com/MohitKumarRostock/CertHead/issues/new?template=feature.yml) |
| Contribute a fix | [Contribution guide](https://github.com/MohitKumarRostock/CertHead/blob/main/CONTRIBUTING.md) |
| Cite the software and research | [Citation guide](citation.md) |

In a **shadow trial**, operators inspect the predictions while the existing process continues to make decisions. Read the [operating guide](operations.md) and [limitations](limitations.md) before evaluating site data.
