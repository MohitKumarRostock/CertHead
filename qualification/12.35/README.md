# Qualification of the CertHead research distribution

The experiment uses the frozen [development archive](../12.34) and [RC5 reference](../12.32). The software under test remains `certhead-unified 0.2.0.dev34` with `certhead-ai 2.1.0`. The workflow tests a consumer installation in a new environment with multiple local distributions visible to the resolver. It includes the earlier migration trial. The comparison uses a public aggregate with an explicitly supplied decoder and one obtained by the stable optimizer. It checks both charge records at four bounds on joint absence. Different inputs retain their own identifiers.

## Reproduction

The following command assumes a trusted checkout of this test branch, this directory as the working directory, a fresh output name, CPython 3.12 or 3.13, pip supporting `--python` and a short writable temporary directory outside existing environments. No external model, service data or network inference is used.

```sh
python -IB trial.py --kit ../12.34/CertHead-Phase-12.34-Migration.zip --archive ../12.32/CertHead-0.1.0rc5.zip --out result.json
```

For an Apple silicon trial, adding `--apple` requires a native arm64 interpreter on Darwin. The operating system version must be checked in the returned file. The supplementary macOS 26 target is separate from macOS 15.

## Scope

A successful run concerns the exact installation and examples that produced the record. Local or hosted project tests cannot establish evaluator independence, prospective usability or benefit in service. No supported release or deployment is authorized. The existing release remains v2.1.0.

The Workbench distributed inside the preview refers to `run.py`, which is absent in this development archive. For an installed preview, the commands under **Using an installed copy** apply. A new output file is required.

```sh
certhead-unified review study.json --out verified.json
certhead-unified recheck study.json verified.json
```

The trial program follows the repository code license. The original software and data retain their notices and terms.

## Separate instructions for the installed preview

The following command creates a standalone copy of the Workbench with revised instructions. The packaged calculation scripts are compared byte for byte. The original archives and version identifiers are preserved. The command exercises the installed review and recheck commands on a public example.

~~~sh
python -IB workbench35.py --kit ../12.34/CertHead-Phase-12.34-Migration.zip --archive ../12.32/CertHead-0.1.0rc5.zip --page CertHead-Workbench-12.35.html --out workbench.json
~~~

Adding the optional flag `--chrome` also tests the local HTML page with Chrome and a compatible ChromeDriver on the command search path. This checks download, comparison of a saved result, refusal after a schedule change and restoration of the original study. The browser test is automated. No first-time user is observed.
