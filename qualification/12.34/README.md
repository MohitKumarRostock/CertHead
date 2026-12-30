# Isolated migration of CertHead research software

This qualification experiment concerns CPython 3.12 and 3.13. The stable distribution remains v2.1.0. This branch contains a development build for technical assessment only. The tests use disposable environments, artificial inputs and previously recorded scores. A successful run concerns the recorded installations and examples. Independent evaluation, field validation and operating permission remain separate questions.

The [development archive](CertHead-Phase-12.34-Migration.zip) includes the migration and qualification programs, the two wheels, the source distribution, the source tree and instructions. Its SHA-256 is `10ff1421654fb748d93a9b5abe379b4e27223e2ba7eb820558047c3d812a9c79`. It uses the [frozen RC5 archive](../12.32/CertHead-0.1.0rc5.zip). The reference remains compressed.

From a fresh copy of this directory with its sibling 12.32 in place, the complete disposable test is

```sh
python -ISB -m zipfile -e CertHead-Phase-12.34-Migration.zip .
python -IB CertHead-Phase-12.34-Migration/qualify.py --archive ../12.32/CertHead-0.1.0rc5.zip --out result.json
```

The original v2.1.0 GitHub wheel and the distribution named `certhead-ai` share a module and command names. This experiment keeps them in different virtual environments. Installation over an existing environment is outside the procedure. The standalone finite reviewer remains available only in its earlier environment.
