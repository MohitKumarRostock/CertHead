<a id="run-your-first-certified-task"></a>

<a id="binary-classification-and-bounded-regression"></a>

<a id="how-to-predict-a-category-or-a-numerical-value"></a>

# Classification and prediction of numerical values

A prediction model can distinguish between categories or estimate a quantity. In **binary classification**, a score indicates which of two categories the model favors. In **bounded regression**, the model estimates a numerical value within a specified range.

**Illustration with synthetic measurements.** A machine provides sensor readings before a meter reports its power output. A classifier distinguishes high output from low output. A regression model estimates output in kilowatts. Both use the same fixed **encoder**, a function that converts the readings into numerical features. CertHead trains several models on those features and checks each against [nine requirements](certificates.md).

A model that meets all nine requirements can qualify for **shadow evaluation**, a trial in which the application records predictions while the existing process retains control of the machine. The service must check that authorization is current before each prediction.

<a id="install-certhead"></a>

## Python environment and installation

[CertHead 2.2.0](https://pypi.org/project/certhead-ai/2.2.0/) supports both the prediction tasks on this page and the [assessment of a rule for obtaining evidence from a second source](joint.md#reproducible-calculation). It requires Python 3.10 or later. The package name on PyPI is `certhead-ai`. Python programs import it as `certhead`. The package listed on PyPI under the name `certhead` belongs to a different project.

The following commands create a virtual environment, install the software and display its version. In Windows PowerShell, the activation command is `.\.venv\Scripts\Activate.ps1` in place of `source .venv/bin/activate`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install certhead-ai==2.2.0
python -m certhead --version
```

The expected output is `CertHead 2.2.0`. The command `python -m certhead verify` performs a separate [check of the historical wind simulation](verification.md).

**Offline installation.** With the [wheel from PyPI](https://pypi.org/project/certhead-ai/2.2.0/#files) in the working directory, the installation command becomes `python -m pip install --no-index --no-deps certhead_ai-2.2.0-py3-none-any.whl`.

**Historical reproduction.** The [original prediction study](evaluation.md) uses [version 2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) in a separate environment. That version supports prediction only. The intervention examples require version 2.2.0.

<a id="run-the-example"></a>

<a id="train-and-evaluate-both-models"></a>

<a id="run-the-two-prediction-examples"></a>

## Running both prediction tasks

The [example script](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/examples/first_task.py) generates its own data and requires no external model or credentials. GitHub includes the script in **Source code (zip)** under the [v2.2.0 release assets](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0). The PyPI distributions omit the script.

The command below runs from the extracted repository directory containing `examples/`, with the virtual environment active.

```sh
python examples/first_task.py
```

For a source installation, `python -m pip install .` installs the package from the directory containing `pyproject.toml` in a fresh environment.

By default, the script removes its temporary files on exit. A study involving protected records requires a persistent database to retain the history of privacy use and authorizations.

<a id="read-the-output"></a>

<a id="interpret-screening-evaluation-and-authorization-results"></a>

<a id="did-the-model-qualify-and-may-it-predict-now"></a>

## Model selection and permission to predict

The evaluation determines which models meet the requirements. A separate authorization determines whether the selected model may issue a prediction at a particular time. The regression example illustrates both decisions.

```text
Screen PROCEED
batch1 CERTIFY selected head 0
9/9 checks passed
```

A **prediction head** is a model that uses a selected feature to produce a prediction. The message `selected head 0` identifies the first model in the list of trained candidates.

In this example, one in five records represents high output. The reference model uses the first feature. Each candidate uses the second feature, which helps distinguish high output from low output. Any observed improvement may therefore reflect the choice of feature.

| Output | Interpretation | Next step |
|---|---|---|
| `PROCEED` | Screening found enough evidence to begin training. | The trained models still need a separate evaluation on records with known outcomes. |
| `STOPPED` | The run ended before training. | The operator checks the screening result and confirms that the training data remain unread. |
| `CERTIFY` | The selected model met all nine requirements in this evaluation. | The service checks that authorization is still active before each prediction. |
| `INCONCLUSIVE` | The evidence is insufficient to assess at least one requirement. | The service withholds predictions pending further evaluation under the study plan. |
| `SUSPENDED` or `EXPIRED` | Permission to predict has ended. | Human review continues. |

When the evaluation selects a model, the script displays the results of all nine checks. If authorization is current, a device sends one randomized message to limit what the recipient can infer about the input. The software converts the message into a score and a decision about review. The reported time covers one local attempt to generate and decode a message.

Noise added to protect the data can affect model selection. Randomization of the message can also produce different scores for the same input.

<a id="keep-and-verify-an-example"></a>

<a id="save-and-verify-the-evaluation-results"></a>

<a id="how-to-save-and-check-the-results"></a>

## Saving and verifying the evidence

The following command saves the regression results in a new directory named `tutorial-run`. Each run requires an unused directory name.

```sh
python examples/first_task.py --kind regression --out tutorial-run
```

The value following `Trusted tip` identifies the decision history at the end of the run. Verification requires a copy of that value stored separately from the exported results. In the command below, `YOUR_SAVED_TIP` stands for this independently stored value.

```sh
python examples/first_task.py --verify tutorial-run/regression.json --tip YOUR_SAVED_TIP
```

The verifier repeats the recorded calculations without access to raw observations. It adds no noise and consumes no additional privacy budget. Successful verification confirms that the calculations agree. Permission to predict still depends on the current authorization.

The saved directory contains the evidence, the model information and a local record of privacy use.

- `regression.json` holds the results needed to repeat the check.
- `regression-track/` contains the plan, the recorded decisions and any trained models.
- `synthetic.sqlite` records privacy use and authorization. A site’s own database must remain confidential.

The option `--kind binary` selects classification and requires a different output directory. Without `--kind`, the script runs both tasks.

<a id="what-the-script-does"></a>

<a id="how-certhead-uses-the-data-at-each-stage"></a>

<a id="which-data-does-each-step-use"></a>

## How each stage uses the records

1. **Design.** `Task.design` reads 1,000 public synthetic records. The encoder returns the features in a fixed order. A threshold of 12 divides the second feature into two intervals. The plan reserves three separate sets of 12,000 records for screening, training and evaluation.
2. **Training.** `task.start` checks the plan identifier and reserves the privacy budget. Screening determines whether training can proceed. If it can, CertHead fits the candidate models and holds them fixed during evaluation.
3. **Evaluation.** `task.observe` reads the evaluation set once. Each record includes its observed outcome, called the label. All candidates face the same test. The script exports the results and checks them against the saved history identifier.
4. **Prediction.** `task.inference` checks current authorization. For each authorized input, one randomized message determines both the score and the review flag. The classification score lies between 0 and 1. The regression estimate is in kilowatts.

[Local data](own-data.md) · [The nine checks](certificates.md) · [Verification](verification.md)
