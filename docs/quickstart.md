# Run your first certified task

A new machine reading arrives before the meter reports its output. Can a small model flag the readings that deserve review? This example tests two answers on artificial data. The regression model estimates power. The binary model estimates whether the reading is high. Each model must satisfy all nine checks before it can issue a shadow prediction.

## Install CertHead

Use Python 3.10 or newer in a fresh virtual environment. Install [`certhead-ai`](https://pypi.org/project/certhead-ai/2.1.0/) and use `import certhead` in Python. The PyPI project named `certhead` is unrelated. On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` in place of the `source` command.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install certhead-ai==2.1.0
python -m certhead verify
```

The [historical verifier](verification.md) works with the wheel alone. For offline use, download the [PyPI wheel](https://pypi.org/project/certhead-ai/2.1.0/#files) in advance and replace the installation line with `python -m pip install --no-index certhead_ai-2.1.0-py3-none-any.whl` from its directory.

## Run the example

Download and extract the [v2.1.0 source archive](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) for the example scripts. With the environment still active, open the folder containing `examples/`. The example generates its own data and needs no downloaded models or credentials.

```sh
python examples/first_task.py
```

If you prefer to install from the tagged source, run `python -m pip install .` in a separate fresh environment from the directory containing `pyproject.toml`. The GitHub release uses the original distribution name and provides the same Python package files.

The example uses a temporary directory and removes it on exit. This is safe for the generated data. A real site needs a persistent ledger.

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
| `PROCEED` | The privacy-preserving screening step allowed fitting. | Wait for the separate assessment. |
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
