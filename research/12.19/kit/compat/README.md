# Installation, migration and rollback

## Scope

The [compatibility study](compatibility.py) examines the integrated research distribution as a separately installed Python package. Stable software remains `certhead-ai` 2.1.0. The finite review dependency remains `certhead-review` 0.1.0rc1. Only `certhead-unified` changes, from 0.1.0rc1 in Phase 12.17 to 0.1.0rc2. No external evaluation, fresh inference or service deployment is part of the study.

## Procedure

The host installer manages empty disposable environments with no access to a package index. Paths include spaces and non-ASCII characters. Commands run in a directory outside the source and installation trees.

1. **Clean installation.** Two dry runs omit one prerequisite at a time. A third uses an erroneous stable hash. The [supplied lock](../requirements.lock) then installs all three packages. Removing the unified package must leave the earlier two operational.
2. **Migration.** If the Phase 12.17 wheel is supplied, a second environment first receives the prerequisites and then the old unified wheel. That wheel produces all 16 individual reports and the linked study from archived scores. Their digests must agree with the earlier reference values. An upgrade with an incorrect candidate hash must leave that environment unchanged. The new lock then replaces only the unified package.
3. **Forward verification.** The new library verifies each earlier individual report against its request. The command checks the earlier saved receipt for the Tie example. The linked verifier checks the earlier linked report. The test checks that these comparisons leave the older evidence files unchanged.
4. **Rollback.** Reinstalling the precise earlier wheel from a local hash-pinned lock must restore every ordinary file in the previous installation. The earlier command must reproduce its own linked result. Removing the earlier wheel must restore the prerequisite inventory. These tests do not require the earlier verifier to understand a report produced by the newer release.

At every installed stage the program checks package metadata, import origins, all module import orders, the complete installed runtime trees against their wheels, entry point presence and dependency compatibility. The stable verifier and two finite review examples must agree with previous results. The monitor command must exist. It is never started.

For each new installation the Python API and the command must agree with the entire archived linked report. The installed `check` command must reproduce the 16 decisions and verify the bundled evidence. The `audit` command must agree with the seven external files in the kit. If the earlier language directory is supplied, the new verifier checks the seven records in their original format. The one-sided screen must leave the Tie case unresolved and exclude the Orders case. The negative controls include a false verification flag in a receipt and a modified conclusion after recomputing the report digest. The migration experiment also tests a false flag on a receipt from the earlier wheel.

## Reproduction

The commands below start at the root of the extracted Phase 12.19 package. The host needs pip with support for `--python` and `--dry-run`. The target needs the Python virtual environment module. The first command tests a clean installation on the invoking interpreter. All paths supplied by the user are local and should refer to trusted material.

```sh
python -IB compat/compatibility.py
```

The additional flags below reproduce the more extensive trial. The second interpreter path is an example for Linux. The old wheel and old language directory come from the preserved Phase 12.17 software distribution. They are not required for the clean installation. The older wheel is checked against a fixed reference digest before use.

```sh
python -IB compat/compatibility.py \
  --also-python /usr/bin/python3.13 \
  --previous-wheel ../CertHead-Phase-12.17-Software/dist/certhead_unified-0.1.0rc1-py3-none-any.whl \
  --previous-language ../CertHead-Phase-12.17-Software/language \
  --stable-source ../CertHead \
  --review-source ../certhead_review-0.1.0rc1.tar.gz \
  --adapters-python ../adapters/bin/python
```

The optional earlier test suites use the [stable source snapshot](https://github.com/MohitKumarRostock/CertHead/tree/570d148d1ca970b9bf5076c031c7a55d337e5431) and the Phase 12.16 finite review source distribution. The program verifies their test materials against reference identities. It executes the earlier tests against a new extraction of all three current wheels. Supplying an interpreter with NumPy, scikit-learn, SciPy and PyTorch exercises three optional stable tests that otherwise remain skipped. Additional installation targets do not expand the earlier suite runs.

## Interpretation

The program prints a JSON record. The [record supplied here](results.json) documents the project run. Inventories compare relative names and file contents, excluding bytecode caches, modes, timestamps, directories and state outside the disposable environment. The comparison concerns package files and saved research reports. No private ledger, customer record, operational service or deployed model was migrated.

## Recorded results

The internal study used pip 26.3 on one Linux x86-64 host. The four candidate installations, covering a clean installation and an upgrade on each interpreter, matched the 146 runtime files of the three wheels. The installation trials used no optional inference packages.

| CPython | Clean installation and removal | Upgrade and rollback | Files restored at rollback | Files after final removal |
|---|---|---|---:|---:|
| 3.12.16 | Passed | Passed | 180 | 154 |
| 3.13.5 | Passed | Passed | 181 | 155 |

The file counts in the last two columns refer to the migration environments. All 16 earlier individual reports, the earlier linked assessment and the earlier individual receipt were verified after each upgrade. Both sets of seven language records agreed with the recomputed evidence in all four installations. The stable verifier and both finite review examples gave their original results at all 14 observed stages. The study rejected 18 deliberate inconsistencies across the four environments, including repeated controls. The optional earlier test runs passed 219 stable and nine finite review tests without skips on CPython 3.12.16.
