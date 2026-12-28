<a id="run-your-first-certified-task"></a>

# Binary classification and bounded regression

This example uses CertHead to train and evaluate a binary classifier and a bounded regression model with a fixed encoder. The classifier predicts a score for the positive class. The regression model estimates a value within a specified range.

Synthetic sensor readings are available before a meter reports a machine’s power output. The classifier distinguishes high output from low output. The regression model estimates power in kilowatts.

Each model must meet all nine requirements and have current authorization before it can issue predictions in **shadow mode**. In this mode, operators can inspect the predictions while the existing process controls the machine.

## Install CertHead

Use Python 3.10 or later in a separate virtual environment. Install the [PyPI distribution](https://pypi.org/project/certhead-ai/2.1.0/) named `certhead-ai`. The Python import name is `certhead`. The PyPI distribution named `certhead` belongs to an unrelated project.

In Windows PowerShell, replace the `source` command with `.venv\Scripts\Activate.ps1`.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install certhead-ai==2.1.0
python -m certhead verify
```

The final command [verifies the decisions from a historical simulation](verification.md) using results included in the package. For offline installation, download the [PyPI wheel](https://pypi.org/project/certhead-ai/2.1.0/#files) in advance. In the directory containing the wheel, replace the installation command with `python -m pip install --no-index certhead_ai-2.1.0-py3-none-any.whl`.

<a id="run-the-example"></a>

## Train and evaluate both models

Download and extract the [v2.1.0 source archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). With the virtual environment active, open the directory that contains `examples/`. The script generates its own data and requires no external models or credentials.

```sh
python examples/first_task.py
```

For installation directly from source, use a separate virtual environment. Run `python -m pip install .` in the directory containing `pyproject.toml`. The distribution name in the tagged source differs from the PyPI name, but both installations provide the same Python package files.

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

The script reports the result of each of the nine checks. If the model has authorization, the script measures how long the local computer takes to generate and decode one randomized message. Noise added to protect the training and evaluation records can change which models qualify across runs. Randomization at inference can change the prediction for a given input.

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

The verifier reconstructs the decisions from the saved results. It reads no raw observations, adds no noise and consumes no additional privacy budget. Verification cannot authorize predictions.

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
