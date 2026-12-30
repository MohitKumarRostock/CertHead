# CertHead 2.2.0rc1 qualification

This development branch compares two specific wheels in disposable environments. The candidate is a test build. Stable software remains v2.1.0. Only the qualification folder and its dedicated workflow belong to this experiment. The repository root describes the earlier public project.

From this directory, extraction of checks.zip into the current directory adds scripts to checks/ beside the existing checks/dist/ folder. Run `python -IB checks/qualify.py trial` using a fresh output directory and a trusted Python with venv and pip supporting --python. The checks install both local wheels, inspect the payload, compare old interfaces, exercise synthetic records and the historical wind verifier, and restore the previous version. Results are in trial/qualification.json. No publish action runs.

The candidate contains no language-model benchmark records. The previous wind evidence remains included in both wheels. Licensing and attribution are in their dist-info directories. This test establishes no service performance, external review, distribution approval or operating permission.

SHA-256 digests

- checks.zip — 31911bc9619c1ec5f5ac1a9700cc5cb78aca6e83cf73c4dd1902f0cb830ae9d6
- certhead-ai 2.1.0 — f6603785354450a4e7bf313f1a5f2f3f836e662ce86c1ccfa8549db9f7b86d90
- certhead-ai 2.2.0rc1 — 7e870b45345696d21237f4cb645537fe49f59cfb02a3c67a19df4c24f6fa8e91

CertHead project, Mohit Kumar, 30 December 2026. Original code under Apache 2.0 and original text under CC BY 4.0. The project used AI assistance.
