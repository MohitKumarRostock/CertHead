# CertHead · Unified research software

Phase 12.19 supplies `certhead-unified 0.1.0rc2` for evaluation of joint privacy and risk decisions. The general method identifies the observation, loss, evidence and authority of each calculation. A language illustration links two fixed model score registers, the stable prediction library and a subsequent intervention. This is a research candidate with no operating authority.

## Installation and first assessment

Use a fresh Python 3.12 or 3.13 environment from the extracted distribution root. The three local wheels are pinned by the supplied requirements file. Installation uses no index.

```sh
python -m pip install --no-index --find-links dist --only-binary=:all: --require-hashes -r requirements.lock
certhead-unified check
certhead-unified pipeline
certhead-unified pipeline --out ../linked.json
certhead-unified pipeline --verify ../linked.json
```

The launcher `python -ISB run.py` provides the same commands without installation. `check` verifies the recorded examples, linked assessment and seven packaged language records using stored scores. The linked calculation uses 15 original artificial requests for fitting, then evaluates the same 15 other requests in two presentation orders. Both procedures give a wrong reply on five assessment cases in one presentation and four in the other. Either shared-error count excludes the proposed error limit. The privacy statement covers the five transmitted indices and subsequent instruction for a fixed rule. Prompts, returned text, fitting tables and logs lie outside this observation.

## Decisions and evidence

```sh
certhead-unified screen counts/tie.json
certhead-unified assess counts/tie.json --out ../result.json
certhead-unified verify counts/tie.json ../result.json --out ../receipt.json
certhead-unified verify counts/tie.json ../result.json --receipt ../receipt.json
certhead-unified audit language
```

The screen is one-sided. It can exclude all permitted rules. An unresolved result requires the full assessment. Verification recomputes the entire result. The optional receipt comparison requires agreement on all fields. The audit checks consistency of the seven archived files against replay and the stated reference environment. It runs no model.

The ordinary `assess` command returns a full report unless `--summary` is supplied. The linked `pipeline` command displays a summary by default. Use `--full` for the complete record on standard output or `--out NEW` to save that record. Output paths must be new. Exit zero means the calculation or comparison completed. A valid result can record failure or uncertainty.

```python
from certhead_unified import example, assess, verify, screen
from certhead_unified.pipeline import calculate

counts = example("tie")["data"]
diagnostic = screen(counts)
report = assess(counts)
receipt = verify(counts, report)
assert verify(counts, report, receipt=receipt)["verified"]
linked = calculate()
assert not linked["operating_permission"]
```

Use `list` for the 16 individual studies and `suite` for computed summaries. The earlier head and paired count formats remain valid. Earlier rc1 reports use the same scientific calculations. During verification, only the unified package version and dependent digests of the recomputed record are adapted to its earlier representation.

## Scope

The earlier `certhead-ai 2.1.0` and `certhead-review 0.1.0rc1` packages retain their own versions, entry points and notices. The core does not require model weights. Fresh inference needs the separately documented six local files and the optional Python dependencies. Only artificial public inputs belong in the examples. Never infer production authority from a successful software check.
