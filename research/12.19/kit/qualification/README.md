# Reproduction and qualification

The following commands start in the extracted kit root. The standard library suffices for the offline assessment. The build, browser, installation and fresh inference studies have additional requirements. All reported tests were internal.

## Verification of research evidence

```sh
python -ISB check.py
python -ISB qualification/receipt_trial.py
python -ISB qualification/joint.py
python -ISB proof/short.py
```

The full check recomputes the earlier findings, boundary decisions, one-sided exclusions, linked assessment, stored language records and explorer. It also runs the separate policy checker and the source, prediction and linked tests against the bundled distributions. It recomputes decisions from the 120 inputs without expecting elapsed times to match.

The [reference identities](reference.json) concern 161 earlier findings, nine input, finding and proof comparisons, and 22 earlier controls. The [historical boundary records](../proof/results.json) identify the earlier research distribution. In an earlier report comparison the verifier adapts the unified version and its dependent digests on the freshly computed side. Current reports retain their own identities.

The separate [receipt trial](receipt_trial.py) copies the minimum archive into a temporary directory, checks the original, changes the Boolean verification flag and rebuilds the manifest. Both the archive check and command audit must identify the inconsistent receipt. The [record](receipt_trial.json) shows both exit statuses. This tests a specified inconsistency under trusted checking code. It cannot authenticate the program or a supposed local run.

See [the joint calculation](joint.md) for its separate register, directed probability comparisons and unresolved interval. The [language study](../language/README.md) has its own observation and requires the external files for fresh inference. The seven language files accompanied by their metadata were compared with separate packaged executions. The [reader tests](../reader/README.md) check rendering and exports, independently of the Python assessment tests.

## Comparing existence decisions

```sh
python -ISB qualification/compare_paths.py
python -ISB qualification/compare_paths.py --measure
python -ISB run.py screen qualification/unresolved.json
python -ISB run.py assess qualification/unresolved.json --summary
```

The [design](design.md) and [digest](design.sha256) describe the comparison. The [observations](paths.json) include all inputs, report identifiers, optimal margins and four times per group and method. The [266-case example](unresolved.json) is the first unresolved infeasible table in the seeded series. Only the map making signal one eligible passed all necessary checks. Five allowed changes of reference turn five harms in the other group into corrections, giving total gain 14 and eligible gain 26. Even a call probability of 2/5 on eligible positions cannot offset the alternative’s advantage. The full optimum is −50399/1762250.

| Group | Early exclusions | Infeasible after full assessment of unresolved tables | Feasible | Median full run, seconds | Median with preliminary step, seconds |
|---|---:|---:|---:|---:|---:|
| Seeded | 55 | 6 | 23 | 8.957 | 3.402 |
| Variants near the boundary | 24 | 0 | 4 | 2.455 | 0.393 |
| Favorable | 0 | 0 | 8 | 0.633 | 0.632 |

These are elapsed times per group under the [recorded design](design.md). All 79 preliminary exclusions agreed with the exact calculation. Any discrepancy would stop the comparison. No inference about field throughput follows.

## Building the research component

The [build record](build.json) specifies the tools. Use an isolated build environment with CPython 3.12.16, setuptools 84.2.1, wheel 0.48.0 and packaging 26.4 to compare with the supplied archives. The first command uses the source tree. The second begins with the source distribution.

```sh
python -IB qualification/build.py --source source
python -IB qualification/build.py
```

Each run constructs two normalized source archives with distinct hash seeds, rebuilds the wheel from each and checks a direct build. All three wheels and both normalized source archives must match their respective references. Normalization fixes archive order, permissions, timestamps and transport metadata. The procedure invokes the installed build backend without fetching dependencies. The earlier two wheels are fixed inputs.

Optional tools `cffconvert --validate -i CITATION.cff` and `python -m twine check --strict dist/certhead_unified-*` checked citation and distribution metadata. The [record](metadata.txt) refers to the unified research files. These tools check formatting. They cannot establish authorship or publication.

The [installation study](../compat/README.md) details prerequisites for clean installs, upgrade from the older wheel, rollback and earlier tests. The [external evaluation protocol](../evaluation/README.md) is a separate activity. Internal execution cannot count as an independent evaluation.
