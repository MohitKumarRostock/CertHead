# CertHead — Risk and Privacy Certificates for Trustworthy AI

CertHead is a framework for assessing prediction risk and privacy in AI services. Each assessment specifies the task, the records or requests it covers, the information disclosed and the conditions a model or service must meet. The resulting guarantees apply under those conditions.

CertHead v2.1.0 evaluates a task-specific model, called a prediction head, on features from a fixed encoder. It supports binary classification and bounded regression.

## What does CertHead certify?

A prediction head must meet all nine requirements in a single evaluation to qualify. Seven certificates give confidence bounds on expected performance on fixed labeled records. Two establish differential privacy. A failed or inconclusive result prevents qualification. The service checks authorization separately before issuing each prediction.

The [GitHub Pages demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) and [Hugging Face Space](https://huggingface.co/spaces/MohitKumarRostock/CertHead) open on **Nine certificates**. The **Assumptions and limits** view explains the conditions for each guarantee. The **Privacy and risk** view illustrates how one randomized message determines both a prediction score and a review decision.

## Under what assumptions do the guarantees hold?

The study team fixes the encoder, preprocessing, features and evaluation plan independently of the protected records. Screening, training and each scheduled evaluation use disjoint sets of records. Central differential privacy covers replacement of one record at a fixed position. Local differential privacy covers one authorized message under a fixed model. The input and its features remain on the trusted device.

For fixed screening and evaluation records, the seven performance bounds hold simultaneously with probability at least 96% over the noise added to the statistics. This guarantee covers the candidates fixed before evaluation and up to five scheduled evaluations. It gives no estimate of accuracy on future inputs.

<a id="three-interactive-experiments"></a>

## Which decisions do the experiments illustrate?

The **Experiments** view presents a question before showing the calculation.

1. **Prediction error.** Certificate 1 bounds the average expected squared error over labeled records. A randomized message determines the prediction score. For one input with a known label, the experiment compares the expected squared error with the squared error of the mean score.
2. **Human review capacity.** Certificate 9 bounds the expected fraction flagged for review. A separate calculation addresses staffing. A team reviews cases from a batch of 100 inputs. The experiment calculates how many review slots the team needs to keep the probability of excess demand at or below 5%.
3. **Delayed labels.** If authorization expires before the next decision, the service withholds predictions. A simulation with historical wind turbine measurements illustrates how the delay affects the number withheld.

The first two experiments use synthetic data. The wind study simulated a 14-day delay in receiving the measured power values. Other delay settings are hypothetical. All calculations run in the browser. The demonstration accepts no uploads, sends no answers to a server and cannot authorize predictions.

## How does the composition of a batch affect review demand?

The **Workload limit** view compares a confidence bound with the limit specified in the evaluation plan. The **Review demand** view calculates how often demand exceeds the number of available slots in a fixed batch.

In this synthetic illustration, the model divides the range of one feature into two intervals. The probability of review is 369/419 for an input in the upper interval and 50/419 for an input in the lower interval. The device randomizes each message independently.

The **Human review capacity** experiment and the **Review demand** view start with 22 inputs in the upper interval and 78 in the lower interval. The team expects 28.68 requests. Increasing capacity from 33 to 34 slots reduces the probability of excess demand from 7.12% to 3.96%.

The **20 upper inputs and 28 slots** option in **Review demand** reproduces the [worked example](../docs/assurance.md#how-often-will-review-demand-exceed-capacity). With 20 inputs in the upper interval and 80 in the lower interval, the team expects 27.16 requests. The probability of excess demand is 33.17% with 28 slots and 2.86% with 33 slots.

<a id="how-can-a-reader-verify-the-results"></a>

## How can a reader verify model selection decisions?

The **Model selection** view distinguishes qualification from the decision to authorize a model. The [reproduction guide](../docs/reproduce.md) explains how to reconstruct the recorded decisions and test whether the verifier detects a change to a copy of the evidence. Reproducing a decision cannot authorize a prediction.

In the historical simulation, the study evaluated 12 models in each of five periods. The selected model met all nine requirements in each period. The **Authorization expiry** view illustrates why the service withheld predictions while it waited for the next decision.

The verification procedure requires Python 3.10 or later. The commands below assume that the current directory is the repository root and that a separate virtual environment is active.

```sh
python -m pip install --only-binary=:all: --require-hashes -r validation/wheel.txt
python -I outreach/space/check.py
```

The check compares the displayed results with the evidence in the published package. It uses no additional privacy budget.

## How does the mix of requests affect expected review workload?

The separate [Phase 12.0 research study](https://mohitkumarrostock.github.io/CertHead/language-services/) examines the information disclosed by a review instruction and by an assessment decision. The study limits the expected review rate to 20% and the failure probability among unreviewed requests to 5%. The [research demonstration](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) varies the distribution of requests. It specifies no number of review slots and issues no certificate.

## Demonstration files

The [Space archive](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Space.zip) contains `index.html` and `README.md` for a static HTML Space. After the documentation build, `python -I outreach/assemble.py --out site` creates the archive and copies the same HTML file to `site/demo/index.html`.

A voluntary check-in records participation in the demonstration. The [validation dashboard](../docs/dashboard.md) counts evaluation reports separately. A report appears in the public register only with its author’s consent.
