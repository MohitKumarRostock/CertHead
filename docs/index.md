# CertHead

**Private prediction and verifiable risk certificates for fixed encoders**

You have an encoder, a labeled sample and a proposed change to a prediction task. Should you use more protected records to fit a model? If you fit one, does it meet your requirements? Can someone else check the decision without the original records?

CertHead helps answer those questions. It leaves the encoder fixed and trains a small prediction rule called a *head*. A local device sends one randomized symbol for an authorized input. The receiver converts that symbol into a score and a review decision. A separate assessment determines which claims the evidence supports.

[Source code](https://github.com/MohitKumarRostock/CertHead) · [Interactive wind study](https://mohitkumarrostock.github.io/CertHead/explorer.html) · [Download v2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) · [Software DOI](https://doi.org/10.5281/zenodo.25585259) · [Citation and reuse](citation.md)

## Install and verify

Use Python 3.10 or newer in a fresh virtual environment. The [PyPI distribution](https://pypi.org/project/certhead-ai/2.1.0/) is `certhead-ai`. The Python import is `certhead`. The PyPI project named `certhead` is unrelated.

```sh
python -m pip install certhead-ai==2.1.0
python -m certhead verify
```

The verifier replays the included wind study without downloading any measurements. A successful replay reports `verified: true` and `deployable: false`. The evidence covers historical cohorts and grants no authority to operate equipment.

## Start in one of three places

| Your goal | First step | Result |
|---|---|---|
| Check a real study without private data | [Verify the wind pilot](verification.md) | Reconstruct 60 candidate reports, five decisions and the request history |
| Build a first model | [Run the quickstart](quickstart.md) | Fit synthetic regression and binary tasks, inspect the nine checks and export evidence |
| Understand the mathematics | [Trace the research](foundations.md) | Distinguish independent population assessment from fixed-cohort selection |

## A first decision

In the [wind simulation](wind.md), the current head passed its assessment. The next labels arrived late. Its authorization expired, and the service withheld 36 requests over nine days. When evidence became available, a different head qualified after two consecutive cost comparisons.

That sequence illustrates the central distinction in CertHead. **A certificate describes evidence for a defined set of observations. Authorization controls what the system may do now.**

## What this guide covers

The supported industrial workflow uses up to five disjoint labeled cohorts. Its privacy units, statistical confidence, costs and intervals are defined in [the nine certificates](certificates.md). The [architecture](architecture.md) identifies the trusted components. The [operating guide](operations.md) explains what to do when something changes.

[CertHead 2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) supports research and human-supervised shadow evaluation. The examples run locally. The software grants no authority over industrial equipment.
