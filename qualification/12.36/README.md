# CertHead • Phase 12.36 research qualification

This test branch evaluates an isolated research distribution on CPython 3.12 and 3.13. The stable software remains v2.1.0 and the public research candidate remains RC3. This branch confers no approval for general release, service deployment or commercial use.

[Research distribution](CertHead-Research-12.36.zip) • SHA-256 `0c6272ef63defa8bd4078d2a628cc9012be1e137f9a9742b9d7fc5fd11bddef5`

The archive contains the unchanged stable wheel, the development wheel and source, instructions, a maintenance profile, historical checks and the offline interface. Obtain the archive from a trusted source. Read the enclosed README and SUPPORT documents before installation. From the parent of the extracted folder the following command creates a new environment and runs the public examples. Use CPython with venv and a host pip that supports `--python`.

~~~sh
python -IB CertHead-Research-12.36/start.py trial36
~~~

The workflow also tests migration using the [RC5 reference](../12.32/CertHead-0.1.0rc5.zip). The Chrome trial uses a fresh install of each wheel.

~~~sh
python -IB check.py --kit CertHead-Research-12.36.zip --chrome --out workbench.json
~~~

A verified calculation can return an unfavorable intervention comparison. The separate disclosure record states which information an observer receives. The demonstrations use public counts and stored language-model scores. They provide no evidence of operational service performance or external replication.

CertHead project • 30 December 2026 • Original code under Apache-2.0 and documentation under CC BY 4.0. Component notices accompany the distribution. Prepared with AI assistance.
