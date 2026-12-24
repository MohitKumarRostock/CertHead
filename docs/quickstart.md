# Run your first certified task

A new machine reading arrives before the meter reports its output. Can a small model flag the readings that deserve review? This example tests two answers on artificial data. The regression model estimates power. The binary model estimates whether the reading is high. Each model must satisfy all nine checks before it can issue a shadow prediction.

## Install from the source directory

Use a fresh virtual environment. The Python import is `certhead`. The PyPI project named `certhead` is unrelated, so avoid installing it in this environment.

Use Python 3.10 or newer. Download and extract the [v2.1.0 source archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). Open the folder containing `pyproject.toml` and `examples/`. The example needs no downloaded models, credentials or datasets.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install .
python examples/first_task.py
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` in place of the `source` command. The example uses a temporary directory and removes it on exit. This is safe for the generated data. A real site needs a persistent ledger.

For offline use, download the wheel from the same release and place it in the source directory. Replace the installation line with `python -m pip install --no-index certhead-2.1.0-py3-none-any.whl`. The [historical verifier](verification.md) works with the wheel alone.

## Read the output

A successful regression run includes lines like these.

```text
Screen PROCEED
batch1 CERTIFY selected head 0
9/9 checks passed
```

The script lists each certificate, checks the live authority and times one local message and its decoding when permitted. The timings measure this example on your machine. Privacy noise and randomized predictions vary across runs. The script does not force a favorable decision.

| Output | Interpretation | What to do |
|---|---|---|
| `PROCEED` | The private screen allowed fitting. | Wait for the separate assessment. |
| `STOPPED` | The screen withheld permission to fit. | Read the screen result. Do not open training data for this run. |
| `CERTIFY` | A head passed every check on the labeled batch. | Check its current authorization before requesting a prediction. |
| `INCONCLUSIVE` | The evidence did not settle a requirement. | Withhold new predictions and follow the registered plan. |
| `SUSPENDED` or `EXPIRED` | The authority has blocked new predictions. | Keep human review in place. |

The synthetic records make the second feature informative. The benchmark uses the first feature alone. Each fifth unit is high, so a useful model can do better than the benchmark. This exercise checks the workflow. It provides no evidence about a real machine.

## Keep and verify an example

Use a fresh output directory to preserve a regression run.

```sh
python examples/first_task.py --kind regression --out tutorial-run
```

Record the value printed after `Trusted tip` separately. Substitute that value for `YOUR_SAVED_TIP` below.

```sh
python examples/first_task.py --verify tutorial-run/regression.json --tip YOUR_SAVED_TIP
```

The verifier reconstructs the released decisions. It reads no raw observations, draws no new noise and spends no privacy budget. A verified result alone grants no permission to serve. Retain the expected identifier independently of the file being verified.

- `regression.json` contains the exported release and evidence for replay.
- `regression-track/` contains local working files.
- `synthetic.sqlite` holds the private authority. Never publish a site ledger.

Use `--kind binary` with a different output directory to keep the binary run. Omit `--kind` to run both tasks.

## What the script does

1. `Task.design` reads 1,000 artificial public rows, with a fixed feature order and a split at 12 on the second feature. The plan commits to separate groups of 12,000 records for screening, training and assessment. These are example sizes.
2. `task.start` checks the plan ID, reserves the privacy budget and evaluates the screen before opening training. It locks the fitted candidates when the screen permits fitting.
3. `task.observe` reads the scheduled assessment once. The example exports the resulting evidence and verifies it against the retained ID.
4. `task.inference` checks the current authority. A single randomized symbol supplies both a score and a review flag. The score for the binary example lies in the unit interval. The regression example uses kW.

For a site trial, continue with [your own data](own-data.md). For the precise meaning of each result, see [the nine checks](certificates.md) and [verification](verification.md).
