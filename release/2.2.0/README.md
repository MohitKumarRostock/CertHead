# CertHead 2.2.0

The distribution `certhead-ai` contains the fixed-encoder prediction tools and a joint assessment of privacy, risk and cost for a specified intervention. The [package guide](../../PACKAGE.md) contains a reproducible first calculation. The [release notes](notes.md) explain how to interpret the three outcomes. The [scientific specification](../../src/certhead/joint/METHOD.md) gives the exact loss, timing and observation assumptions.

## Reconstruction from source

The following commands run from the root of a clean [v2.2.0 checkout](https://github.com/MohitKumarRostock/CertHead/tree/v2.2.0). The reference environment uses CPython 3.12.16 on Linux x86-64 with setuptools 84.2.1 and wheel 0.48.0 installed. The destination directory must be new.

~~~sh
python -IB release/2.2.0/reconstruct.py . approved
(cd approved && sha256sum -c --strict ../release/2.2.0/SHA256SUMS)
~~~

The program checks 150 input files against the [source inventory](source.json). It builds the wheel and the minimal source archive and accepts them only if both match the [recorded digests](SHA256SUMS). The Python archive uses the package guide as its description. The full repository also contains separate research material. An ordinary build of that repository produces a different archive.

Use a new environment for installation. The distribution and the historical GitHub package can share the same import name. Preserve the original environment, evidence and privacy ledger. A downgrade does not reverse a disclosure. The historical v2.1.0 software and citation remain available at the [original tag](https://github.com/MohitKumarRostock/CertHead/tree/v2.1.0).

## Evidence and limitations

The [software evaluation](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) used project tests with AI assistance. The illustrative decision covers one protected change and one declared observation. It gives no assurance about the contents of generated responses, independent field performance or realized financial savings. See the [attribution and scope](../../THIRD_PARTY.md) before redistributing the included components. The optional language-model research environment and its benchmark materials are separate.
