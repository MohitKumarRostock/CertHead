# CertHead 2.2.0 | Test branch for Phase 12.41

These files are qualification inputs. The stable release remains v2.1.0. Neither a release tag nor a package upload is created here. The files at the repository root describe the existing public release. Only this directory and its three test workflows concern the new build.

The checks archive contains the staged wheel, the test programs and synthetic joint cases. The reference wheel is separate. The source archive is included for strict distribution metadata checks. The language-model research companion, private evaluation records and any release credentials are excluded.

An offline comparison starts in this directory after checking the files against a trusted reference. Extracting checks.zip into this directory adds files under checks/ beside the reference wheel. The command `python -IB checks/qualify.py trial` uses a trusted interpreter with venv and pip supporting --python. It creates two disposable environments, exercises an upgrade and a rollback, and writes trial/qualification.json. A successful replay does not confer operating permission or establish customer benefit.

## SHA-256

- Native checks archive — 4895ccaff7143ef82f3f86bad24207435c214a7e7390518f9bac1b57e922cbe6
- Reference wheel 2.1.0 — f6603785354450a4e7bf313f1a5f2f3f836e662ce86c1ccfa8549db9f7b86d90
- Test wheel 2.2.0 — b28d55fb3e0a864bc277df3992f6e2a32ae112d9941d16e3ffb922172f7414e9
- Source 2.2.0 — b51c7b6de2acad0acd07c30e55ce88fa30002411fd0aff91b4ff21ca709c32dc

CertHead project, Mohit Kumar. Prepared with AI assistance. Original software under Apache 2.0 and original text under CC BY 4.0. See the embedded notices for other material, including the earlier wind evidence.

## Reconstruction

The source workflow applies only the software patch to a disposable checkout of 750c3a9ebb0a2c078b4d53069f3347ba1d7758a3. A normal repository build retains the additional notice for the research directory. The command below reproduces the minimal Python distribution in a new directory from the patched tree. It checks each source file and both resulting digests. The repository keeps the complete notices. The build environment is Linux x86-64 with CPython 3.12.16, setuptools 84.2.1 and wheel 0.48.0.

```sh
python -IB reconstruct.py PATH_TO_PATCHED_CHECKOUT NEW_DIRECTORY
```
