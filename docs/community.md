---
title: Community and notebooks
description: Run CertHead with public and synthetic data. Choose a notebook, check the published claims or contribute a new application.
hide: [toc]
---

# Community and notebooks

**Which evidence would you like to inspect?** Fit a binary head, monitor bounded regression or verify historical evidence. Start with one notebook. Each runs on a CPU without a repository checkout. The first cell installs [certhead-ai 2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) in the current Python environment.

[Try the demo or get the evaluation kit](evaluation.md) to reproduce the release, review the mathematics or test an application.

## Choose a notebook

Use a fresh Python 3.10+ kernel. In Colab, read the code and select **Runtime → Run all**. For local Jupyter, download the notebook from GitHub and run the cells in order. The examples need no API keys, access to cloud drives or uploaded data. Use only the supplied public or synthetic inputs on hosted services.

<div class="ch-lessons" markdown="1">
<div markdown="1">

**02 &nbsp; / &nbsp; Binary classification**

### Fit a privacy-preserving classifier

Use synthetic bearing temperatures. Compare a 45% review limit with a 10% limit and see what happens when a screen has only 50 records.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/02-private-head.ipynb)

</div>
<div markdown="1">

**03 &nbsp; / &nbsp; Bounded regression**

### Monitor and recertify

Follow a synthetic power estimator through four assessment periods. Inspect a change in staffing capacity and test whether an old client can still send a message.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb)

</div>
<div markdown="1">

**01 &nbsp; / &nbsp; Historical verification**

### Audit a decision

Replay the historical wind study, inspect a risk bound in kW and check whether changing one reported count invalidates a copy of the evidence.

[Open in Colab](https://colab.research.google.com/github/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb) · [View on GitHub](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/01-verify-wind.ipynb)

</div>
</div>

For a formal evaluation, start with [V1 in the validation protocol](validation.md#v1-install-from-a-clean-environment) and record the exact [notebook revision](https://github.com/MohitKumarRostock/CertHead/commits/main/notebooks/). The notebooks were added after the release. Use the tagged source for release tests and the notebook revision for teaching examples.

## Contribute an evaluation

1. Choose a claim in the [eight-check protocol](validation.md). Record the expected result and method before running it. For an independent calculation, work from the problem statement before opening the reference solution.
2. Save the [report template](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/validation/REPORT_TEMPLATE.md) locally. Record unexpected outcomes and blockers. A correct refusal is a valid test result.
3. [Send a report without GitHub](https://certhead-evaluation.coyswordfish5.chatgpt.site/) or submit an [approved public summary](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) if it is safe to share. The issue is public. Opting in to the [dashboard](dashboard.md) is a separate choice.

**Suspected privacy leaks, faulty certificates or unauthorized predictions** belong in the [private reporting process](https://github.com/MohitKumarRostock/CertHead/security/policy). Never post raw records, identifiers, ledgers, credentials or private logs.

## Application gallery

The model architecture can vary. For every study, fix the encoder, its preprocessing and the score definition independently of protected records. The industrial workflow uses one selected score split into two to four intervals. [Compare adapter options](own-data.md#choose-an-encoder).

| Application | Starting point | Evidence available |
|---|---|---|
| Wind energy | [Wind speed and direction](wind.md) | Historical replay with simulated label delays and costs |
| Machinery inspection | [Temperature rise](tutorial.md) | Synthetic binary task and capacity refusal |
| Power estimation | [Four review periods](https://github.com/MohitKumarRostock/CertHead/blob/main/notebooks/03-monitor-renew.ipynb) | Synthetic bounded regression |
| Visual inspection | A fixed local image model with a predeclared defect score | Open V8 contribution |
| Text triage | A frozen text encoder with a public scoring rule | Open V8 contribution |

## Ask, report or contribute

| Purpose | Destination |
|---|---|
| Ask about a guarantee or integration | [GitHub Q&A](https://github.com/MohitKumarRostock/CertHead/discussions/categories/q-a) |
| Share a public example | [Show and tell](https://github.com/MohitKumarRostock/CertHead/discussions/categories/show-and-tell) |
| Report a setup or documentation obstacle | [Integration form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=integration.yml) |
| Suggest a feature or notebook | [Feature request](https://github.com/MohitKumarRostock/CertHead/issues/new?template=feature.yml) |
| Contribute a fix | [Contribution guide](https://github.com/MohitKumarRostock/CertHead/blob/main/CONTRIBUTING.md) |
| Reference the work in a study | [Software and research citations](citation.md) |

CertHead supports human-supervised shadow trials. Consult the [operating guide](operations.md) and [limitations](limitations.md) before evaluating any site data.
