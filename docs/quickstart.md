<a id="run-your-first-certified-task"></a>

# Binary classification and bounded regression

CertHead evaluates two types of prediction with a fixed encoder. A binary classifier returns a score for the positive class. A regression model estimates a target within a specified range. Each model must meet the [nine requirements for prediction](certificates.md).

**Illustration with synthetic measurements.** Sensor readings arrive before a meter reports a machine’s power output. The classifier distinguishes high from low output. The regression model estimates power in kilowatts.

Each prediction also requires current authorization. In **shadow mode**, the existing process controls the machine and the trial predictions cannot influence operational decisions.

## Install CertHead

The example uses [certhead-ai v2.1.0](https://pypi.org/project/certhead-ai/2.1.0/) in a separate virtual environment with Python 3.10 or later. Version 2.2.0 retains the prediction interfaces and adds a [joint assessment of intervention](joint.md). The Python import name is `certhead`. On PyPI, the distribution named `certhead` belongs to another project.

In Windows PowerShell, replace the `source` command with `.venv\Scripts\Activate.ps1`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install certhead-ai==2.1.0
python -m certhead verify
```

The final command [verifies the historical simulation](verification.md) using the published evidence. For offline installation, download the [PyPI wheel](https://pypi.org/project/certhead-ai/2.1.0/#files) in advance. From the directory containing the wheel, replace the installation command with `python -m pip install --no-index certhead_ai-2.1.0-py3-none-any.whl`.

<a id="run-the-example"></a>

## Train and evaluate both models

The [v2.1.0 source archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) contains the example script. Extract it and open the directory containing `examples/` with the virtual environment active. The script generates synthetic data and requires no external model or credentials.

```sh
python examples/first_task.py
```

For a source installation, run `python -m pip install .` in a separate virtual environment from the directory containing `pyproject.toml`. The distribution names in the tagged source and on PyPI differ. Both provide the same Python package files.

By default, the script deletes its temporary directory on exit. A study with protected records requires a persistent database of privacy charges and authorizations.

<a id="read-the-output"></a>

## Interpret screening, evaluation and authorization results

A successful regression run may include the following lines.

```text
Screen PROCEED
batch1 CERTIFY selected head 0
9/9 checks passed
```

An **encoder** maps an input to features. A **prediction head** uses those features to make a task-specific prediction. In `selected head 0`, the index `0` identifies the first candidate in the list of trained models.

One in five synthetic records represents high power output. The reference model uses only the first feature. The candidate prediction heads use the second feature, which helps distinguish high output from low output in this example.

| Output | Interpretation | Next step |
|---|---|---|
| `PROCEED` | Screening permits training. | Wait for evaluation on a separate labeled dataset before requesting predictions. |
| `STOPPED` | Screening stopped the run before training. | Inspect the screening result and leave the training records unread. |
| `CERTIFY` | The selected model met all nine requirements in this evaluation. | Check current authorization before requesting a prediction. |
| `INCONCLUSIVE` | The evidence cannot establish whether a requirement holds. | Withhold predictions and follow the evaluation plan. |
| `SUSPENDED` or `EXPIRED` | The model lacks authorization to issue predictions. | Continue human review. |

The script reports all nine results. If the model has authorization, it also measures the local time to generate and decode one randomized message. The result is a single timing observation. Privacy noise can change which models qualify, and randomization can change the score for an individual input.

<a id="keep-and-verify-an-example"></a>

## Save and verify the evaluation results

Choose a directory that does not yet exist. The following command saves a regression run in `tutorial-run`.

```sh
python examples/first_task.py --kind regression --out tutorial-run
```

The value after `Trusted tip` identifies the saved run history. Record the identifier separately from the exported file. Replace `YOUR_SAVED_TIP` with this value in the verification command.

```sh
python examples/first_task.py --verify tutorial-run/regression.json --tip YOUR_SAVED_TIP
```

The verifier reconstructs the recorded decisions. It reads no raw observations, adds no noise and consumes no additional privacy budget. Only the current authorization state can permit a prediction.

- `regression.json` contains the exported results needed for verification.
- `regression-track/` contains the plan, the candidate models if training took place, and the recorded decisions.
- `synthetic.sqlite` records privacy expenditure and authorization. Never publish a site’s database.

For binary classification, use `--kind binary` with a different output directory. Omitting `--kind` runs both tasks.

<a id="what-the-script-does"></a>

## How CertHead uses the data at each stage

1. `Task.design` reads 1,000 public synthetic records. The encoder returns features in a fixed order. The value 12 divides the second feature into two intervals. The plan assigns 12,000 records each to screening, training and evaluation. These three sets are disjoint.
2. `task.start` checks the plan identifier and reserves the privacy budget before screening. If screening permits training, CertHead fits the candidate prediction heads. Their parameters remain fixed during evaluation.
3. `task.observe` reads the labeled evaluation set once and evaluates the candidates on the same records. The script exports the results and verifies them against the saved history identifier.
4. `task.inference` checks the current authorization. For each authorized input, one randomized message determines both the score and the review flag. The classifier reports a score between 0 and 1. The regression model reports power in kilowatts.

See [how to use your own data](own-data.md), [the nine checks](certificates.md) and [verification](verification.md).
