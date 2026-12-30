<a id="certhead-risk-and-privacy-certificates-for-trustworthy-ai"></a>

<a id="what-can-you-learn-from-the-certhead-examples"></a>

# CertHead demonstrations of privacy and risk certification

**CertHead · Joint privacy and risk certification for trustworthy AI**

CertHead evaluates whether a model or decision rule meets requirements for privacy, risk and cost. The demonstrations explain how the information disclosed by a decision and the resources required to implement it affect the assessment. The [introductory guide](../docs/guide.md) explains how to read a certificate.

The [browser demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) illustrates the prediction assessment in v2.1.0. A fixed part of a model, the encoder, converts inputs to numbers called features. A smaller model, the prediction head, then chooses one of two categories or estimates a number within a specified range. The [language-model illustration](../docs/language-models.md) uses CertHead 2.2.0 to assess [when a service can obtain missing evidence from a second source](../docs/joint.md) and how much the service could afford to pay.

<a id="what-does-certhead-certify"></a>

<a id="which-decisions-can-i-explore"></a>

## Prediction and intervention

In the [language-model study](../docs/language-models.md), a classifier judged whether a passage supported a claim. A reader needs the passage to check the judgment. Two sites store the same judgment and may retain different copies of the evidence. Retrieving a missing passage can restore access to evidence. A mistaken judgment persists at both sites. The [purchasing calculation](../docs/application.md#illustration-of-a-purchasing-decision) shows how a supplier’s fee or a fixed integration cost can affect the decision even when the error rates stay the same.

In the scheduled prediction study, one model must pass nine checks in the same evaluation. Seven measure performance on a fixed set of records with known answers. Two limit how much the probability of a message or a released statistic can change when one protected input changes. These are differential privacy guarantees. A failed or inconclusive result prevents qualification. The service checks authorization separately before issuing each prediction.

Both the [GitHub Pages demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) and the [Hugging Face Space](https://huggingface.co/spaces/MohitKumarRostock/CertHead) include a **Nine certificates** view. The Space opens on **Joint assessment**, which compares three verified intervention decisions. The **Assumptions and limits** view explains the conditions for each guarantee. The **Privacy and risk** view illustrates how one randomized message determines both a prediction score and a review decision.

<a id="under-what-assumptions-do-the-guarantees-hold"></a>

<a id="when-do-the-results-apply"></a>

## Scope of the prediction guarantees

For the prediction assessment, the study team fixes the encoder, preprocessing, features and evaluation plan independently of the protected records. Screening, training and each scheduled evaluation use disjoint sets of records. Central differential privacy covers replacement of one record at a fixed position. Local differential privacy covers one authorized message under a fixed model. The input and its features remain on the trusted device.

For fixed screening and evaluation records, the seven performance bounds hold simultaneously with probability at least 96% over the noise added to the statistics. This guarantee covers the candidates fixed before evaluation and up to five scheduled evaluations. It gives no estimate of accuracy on future inputs.

<a id="three-interactive-experiments"></a>

<a id="which-decisions-do-the-experiments-illustrate"></a>

## Experiments on error, workload and delays

The **Experiments** view illustrates three consequences of using a randomized prediction model under operational constraints.

1. **Prediction error.** In the first check, each error is squared before averaging. This gives larger errors more weight. A randomized message determines the prediction score. For one input with a known label, the experiment compares the expected squared error with the squared error of the mean score.
2. **Human review capacity.** Certificate 9 bounds the expected fraction flagged for review. A separate calculation addresses staffing. A team reviews cases from a batch of 100 inputs. The experiment calculates how many review slots the team needs to keep the probability of excess demand at or below 5%.
3. **Delayed labels.** If authorization expires before the next decision, the service withholds predictions. A simulation with historical wind turbine measurements illustrates how the delay affects the number withheld.

The first two experiments use synthetic data. The wind study simulated a 14-day delay in receiving labels for the third evaluation. The measured power value for each issued prediction arrived after a separate simulated delay of 48 hours. Other delay settings are hypothetical. All calculations run in the browser. The demonstration accepts no uploads, sends no answers to a server and cannot authorize predictions.

<a id="how-does-the-composition-of-a-batch-affect-review-demand"></a>

<a id="why-does-the-number-of-cases-sent-to-review-vary"></a>

## Review demand and batch composition

The **Workload limit** view compares a confidence bound with the limit specified in the evaluation plan. The **Review demand** view calculates how often demand exceeds the number of available slots in a fixed batch.

In this synthetic illustration, the model divides the range of one feature into two intervals. The probability of review is 369/419 for an input in the upper interval and 50/419 for an input in the lower interval. The device randomizes each message independently.

The **Human review capacity** experiment and the **Review demand** view start with 22 inputs in the upper interval and 78 in the lower interval. The expected number of referrals for review is 28.68. Increasing capacity from 33 to 34 slots reduces the probability of excess demand from 7.12% to 3.96%.

The **20 upper inputs and 28 slots** option in **Review demand** reproduces the [worked example](../docs/assurance.md#how-often-will-review-demand-exceed-capacity). With 20 inputs in the upper interval and 80 in the lower interval, the expected number of referrals is 27.16. The probability of excess demand is 33.17% with 28 slots and 2.86% with 33 slots.

<a id="how-can-a-reader-verify-the-results"></a>

<a id="how-can-a-reader-verify-model-selection-decisions"></a>

<a id="could-another-team-reproduce-the-model-choices"></a>

## Reproducibility of model selection

The **Model selection** view distinguishes qualification from the decision to authorize a model. The [reproduction guide](../docs/reproduce.md) explains how to reconstruct the recorded decisions and test whether the verifier detects a change to a copy of the evidence. Reproducing a decision cannot authorize a prediction.

In the historical simulation, the study evaluated 12 models in each of five periods. The selected model met all nine requirements in each period. The **Authorization expiry** view illustrates why the service withheld predictions while it waited for the next decision.

The verification procedure uses Python 3.10 or later in a separate virtual environment. From the repository root, the first command installs the v2.1.0 wheel after checking its digest. The second checks the demonstration against the evidence in that package.

```sh
python -m pip install --only-binary=:all: --require-hashes -r validation/wheel.txt
python -I outreach/space/check.py
```

The check uses no additional privacy budget.

<a id="how-does-the-mix-of-requests-affect-expected-review-workload"></a>

<a id="how-does-the-mix-of-requests-affect-the-number-of-reviews"></a>

## Illustration of review demand in a language-model service

The [archived research study on language services](https://mohitkumarrostock.github.io/CertHead/language-services/) examines the information disclosed by a review instruction and by an assessment decision. The study limits the expected review rate to 20% and the failure probability among unreviewed requests to 5%. The [research demonstration](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) varies the distribution of requests. It specifies no number of review slots and issues no certificate.

## Demonstration files

The [Space archive](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Space.zip) contains `index.html` and `README.md` for a static HTML Space. This v2.1.0 archive reproduces the fixed-encoder demonstration. The live Space also includes the joint assessment in v2.2.0.

A voluntary check-in records participation in the demonstration. It provides no evidence of successful reproduction. The [validation dashboard](../docs/dashboard.md) counts evaluation reports separately. A report appears in the public register only with its author’s consent.
