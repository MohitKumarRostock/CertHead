# CertHead · Joint privacy and risk certification for trustworthy AI

**Phase 12.19, 29 December 2026**  
Research candidate `certhead-unified 0.1.0rc2` · Stable software `certhead-ai 2.1.0`

A decision rule can limit what an observer learns and still fail its risk requirement. CertHead makes the observation, rule, evidence and loss explicit. This distribution connects the stable predictor, finite intervention review and a worked illustration with two language models. The research interface, software checks and paper form one offline study.

[Manuscript](CertHead-Phase-12.19.pdf) · [Interactive evidence](reader/index.html) · [Interface](docs/INTERFACE.md) · [Changes](CHANGELOG.md) · [Qualification](qualification/README.md) · [Release status](RELEASE.md)

**Independent reviewers** may wish to start with the [evaluation protocol](evaluation/README.md) before opening the worked results. The archive contains expected answers. Record prior exposure and choose an original public artificial case.

## Reproduce the calculation

After comparing the archive identity with a separately trusted reference, extract it into a new directory. The following commands start in the directory containing `run.py`. The tested interpreters were CPython 3.12.16 and 3.13.5 on Linux x86-64. These commands use only the standard library and local wheels. No installation, network connection or model files are needed.

```sh
python -ISB check.py --quick
python -ISB run.py pipeline
python -ISB run.py audit language
python -ISB check.py
```

The quick check verifies listed files, the 16 individual studies, earlier result identities, both copies of the seven language records and the linked assessment. The full check also compares the arithmetic limits, all 120 tables, earlier findings, other checkers, software tests and the reconstructed explorer. The JSON result should report `verified` as true. Fresh inference, external replication, field validation and operating permission remain false. The separate installation, timing, browser and model studies have their own instructions.

## Understand a decision

```sh
python -ISB run.py screen qualification/unresolved.json
python -ISB run.py assess qualification/unresolved.json --out ../decision.json
python -ISB run.py verify qualification/unresolved.json ../decision.json --out ../receipt.json
python -ISB run.py verify qualification/unresolved.json ../decision.json --receipt ../receipt.json
```

Use unused output paths. The screen leaves this 266-case example unresolved. The exact assessment excludes the family at an allowance of five reference changes. Verification succeeds because the adverse result is reproducible. The [mathematical specification](docs/METHOD.md) and [necessary conditions](proof/README.md) explain why. Only the full calculation supports a positive finding or reports the optimum.

## Study the evidence

| Question | Material |
|---|---|
| How does stable prediction enter? | [Fitted head, randomized assessment and historical replay](stable_study/README.md) |
| Which assumptions make the counts sufficient? | [Finite model](docs/METHOD.md) and [second calculation](checker/README.md) |
| How does additional observed information affect privacy? | [Joint observation](qualification/joint.md) |
| What happened in the illustrative application? | [Language study and fresh inference](language/README.md) |
| Can an earlier installation be restored? | [Installation and rollback study](compat/README.md) |
| Which assets and claims are proposed for release? | [Release record](RELEASE.md), [notices](NOTICE), [attribution](THIRD_PARTY.md) and [citation](CITATION.cff) |

## Optional installation

Use an empty Python environment. These commands pin all three local wheels. The extracted archive also contains the unified [source](source), [source distribution](dist) and [build procedure](qualification/README.md).

```sh
python -m pip install --no-index --find-links dist --only-binary=:all: --require-hashes -r requirements.lock
certhead-unified check
certhead-unified pipeline --verify language/pipeline.json
```

## Scope

Use public artificial inputs only. Counts, scores and reports can reveal information. The privacy bound concerns the specified randomized observation under its adjacency relation. A favorable finite calculation gives no population guarantee. The language study ranks fixed replies on artificial cases. No result permits operation or establishes commercial performance. The [offline explorer](reader/README.md) presents stored results and supports export for verification.

Code and original documentation have separate terms in [LICENSE](LICENSE) and [CC-BY-4.0.txt](CC-BY-4.0.txt). The stable and finite review wheels retain their own notices.
