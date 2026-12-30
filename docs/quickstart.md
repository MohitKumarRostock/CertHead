<a id="run-your-first-certified-task"></a>

<a id="binary-classification-and-bounded-regression"></a>

<a id="how-to-predict-a-category-or-a-numerical-value"></a>

# Classification and prediction of numerical values

A service may need a category, an estimate or both. **Binary classification** assigns a score to one of two categories. **Bounded regression** estimates a numerical value within a specified range.

**Illustration with synthetic measurements.** Sensor readings arrive before a meter reports a machine’s power output. A classifier distinguishes high from low output. A regression model estimates the output in kilowatts. Both use a fixed **encoder**, a function that turns readings into numerical features. CertHead trains several models on those features and checks each against [nine requirements](certificates.md).

In both tasks, meeting all nine requirements allows a model to qualify for a trial. Each prediction also needs current authorization. In this **shadow evaluation**, the application records predictions while the existing process retains control of the machine.

<a id="install-certhead"></a>

## Python environment and installation

The commands reproduce the example with [certhead-ai v2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) in a separate Python 3.10 or later environment. Version 2.2.0 supports the same prediction commands and also [evaluates decisions to request assistance](joint.md).

The package name for installation from PyPI is `certhead-ai`. The import name in Python is `certhead`. A different project uses `certhead` as its package name on PyPI.

In Windows PowerShell, replace the `source` command with `.venv\Scripts\Activate.ps1`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install certhead-ai==2.1.0
python -m certhead verify
```

The final command [checks the published results of a historical simulation](verification.md). An offline installation requires the [PyPI wheel](https://pypi.org/project/certhead-ai/2.1.0/#files), a file containing the Python package. With that file in the working directory, `python -m pip install --no-index certhead_ai-2.1.0-py3-none-any.whl` replaces the installation command.

<a id="run-the-example"></a>

<a id="train-and-evaluate-both-models"></a>

<a id="run-the-two-prediction-examples"></a>

## Running both prediction tasks

The example script comes with the [v2.1.0 source archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). After extraction, the command below runs from the directory containing `examples/`, with the virtual environment active. The script generates its own data. It needs no external model or credentials.

```sh
python examples/first_task.py
```

To install from source, the command `python -m pip install .` runs in a separate virtual environment from the directory containing `pyproject.toml`. The tagged source and PyPI distributions have different names but contain the same Python package files.

The script normally deletes its temporary files on exit. A study with protected records needs a permanent database that keeps track of privacy use and permission to predict.

<a id="read-the-output"></a>

<a id="interpret-screening-evaluation-and-authorization-results"></a>

<a id="did-the-model-qualify-and-may-it-predict-now"></a>

## Model selection and permission to predict

A successful evaluation and an active authorization answer different questions. The regression example might report the following result.

```text
Screen PROCEED
batch1 CERTIFY selected head 0
9/9 checks passed
```

A **prediction head** is the model that turns a selected feature into a prediction. The message `selected head 0` identifies the first model in the list of trained candidates.

In this example, one in five records represents high output. The reference model uses the first feature. Each candidate uses the second feature, which helps distinguish high output from low output. The difference in features matters when interpreting any improvement.

| Output | Interpretation | Next step |
|---|---|---|
| `PROCEED` | Screening found enough evidence to begin training. | The trained models still need a separate evaluation on records with known outcomes. |
| `STOPPED` | The run ended before training. | Check why screening stopped. The training data should remain unread. |
| `CERTIFY` | The selected model met all nine requirements in this evaluation. | Check that its authorization is still active before requesting a prediction. |
| `INCONCLUSIVE` | The available evidence cannot settle at least one requirement. | Withhold predictions and follow the evaluation plan. |
| `SUSPENDED` or `EXPIRED` | Permission to predict has ended. | Continue human review. |

If the evaluation identifies a model, the script prints its nine results. If predictions are authorized, a device uses randomization to limit what one message reveals about its input. The software converts that message into a score and a decision about review. The reported time covers one local attempt to generate and decode a message.

Noise added to protect the data can change which models qualify. Randomization in the message can also change the score for one input.

<a id="keep-and-verify-an-example"></a>

<a id="save-and-verify-the-evaluation-results"></a>

<a id="how-to-save-and-check-the-results"></a>

## Saving and verifying the evidence

The following command saves a regression run in a new directory named `tutorial-run`. It requires a directory name that is still unused.

```sh
python examples/first_task.py --kind regression --out tutorial-run
```

The value after `Trusted tip` identifies the history of decisions at the end of this run. A copy kept separately lets a reviewer check that the exported file matches that history. In the verification command, `YOUR_SAVED_TIP` stands for that independently stored value.

```sh
python examples/first_task.py --verify tutorial-run/regression.json --tip YOUR_SAVED_TIP
```

The verifier repeats the recorded calculations. It needs no raw observations, adds no noise and uses no further privacy budget. A successful check establishes that the calculations agree. Permission to predict still depends on the current authorization.

The saved directory contains three items of interest.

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

See [how to use your own data](own-data.md), [the nine checks](certificates.md) and [verification](verification.md).
