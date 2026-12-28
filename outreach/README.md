# CertHead — Risk and Privacy Certificates for Trustworthy AI

The [GitHub Pages demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) and the [Hugging Face Space](https://huggingface.co/spaces/MohitKumarRostock/CertHead) present the same three experiments and nine certificates for CertHead v2.1.0. Each experiment asks a question and shows the calculation after the reader selects an answer.

## Three interactive experiments

1. **Prediction error.** A randomized message determines the prediction score. For one input with a known label, the experiment compares the expected squared error with the squared error of the mean score.
2. **Human review capacity.** A team reviews cases from a batch of 100 inputs. The experiment calculates how many review slots the team needs to keep the probability of excess demand at or below 5%.
3. **Delayed labels.** A simulation uses historical wind turbine measurements. The experiment shows how many predictions the service must withhold if authorization expires before the evaluation labels arrive.

The first two experiments use synthetic data. The wind study simulated a 14-day delay in receiving the measured power values. Other delay settings are hypothetical. All calculations run in the browser. The demonstration accepts no uploads, sends no answers to a server and cannot authorize predictions.

## How does the composition of a batch affect review demand?

The model divides the range of one feature into two intervals. The probability of review is 369/419 for an input in the upper interval and 50/419 for an input in the lower interval. The device randomizes each message independently.

The **Human review capacity** experiment and the **Review demand** view start with 22 inputs in the upper interval and 78 in the lower interval. The team expects 28.68 requests. Increasing capacity from 33 to 34 slots reduces the probability of excess demand from 7.12% to 3.96%.

The **20 upper inputs and 28 slots** option in **Review demand** reproduces the [worked example](../docs/assurance.md#how-often-will-review-demand-exceed-capacity). With 20 inputs in the upper interval and 80 in the lower interval, the team expects 27.16 requests. The probability of excess demand is 33.17% with 28 slots and 2.86% with 33 slots.

<a id="how-can-a-reader-verify-the-results"></a>

## How can a reader verify model selection decisions?

The **Model selection** view shows how the nine requirements determine which candidates qualify. The example compares 12 models across five evaluation periods in a historical wind power simulation. The [reproduction guide](../docs/reproduce.md) explains how to reconstruct the five selection decisions and test whether the verifier detects a change to a copy of the evidence.

The verification procedure requires Python 3.10 or later. The commands below assume that the current directory is the repository root and that a separate virtual environment is active.

```sh
python -m pip install --only-binary=:all: --require-hashes -r validation/wheel.txt
python -I outreach/space/check.py
```

The check compares the displayed results with the evidence in the published package. It uses no additional privacy budget.

## Demonstration files

The [Space archive](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Space.zip) contains `index.html` and `README.md` for a static HTML Space. After the documentation build, `python -I outreach/assemble.py --out site` creates the archive and copies the same HTML file to `site/demo/index.html`.

A voluntary check-in records participation in the demonstration. The [validation dashboard](../docs/dashboard.md) counts evaluation reports separately. A report appears in the public register only with its author’s consent.
