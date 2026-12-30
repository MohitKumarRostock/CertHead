# Release preparation for 2.2.0

The reviewed distribution is certhead-ai 2.2.0. The [build guide](release/2.2.0/README.md) identifies the package description, required build environment and SHA-256 values. The software and documentation use separate licensing terms. Attribution for the historical evidence is in [THIRD_PARTY.md](THIRD_PARTY.md).

The release workflow accepts an approved full revision of main. Without either publication selection it only verifies the two files. Creating the GitHub release attaches the wheel, the source distribution and their checksums to v2.2.0 at that revision. PyPI publication requires a matching tag and uses the existing pypi environment. Documentation deployment is separate. The [earlier 2.1.0 workflow](https://github.com/MohitKumarRostock/CertHead/blob/750c3a9ebb0a2c078b4d53069f3347ba1d7758a3/.github/workflows/publish-pypi.yml) and tools/pypi_build.py apply to that earlier distribution alone.

The following material documents the previous publication and its original references.

# Release checklist

Use this checklist for each public release. Local validation, public source publication, website deployment, software archiving and package-index uploads are separate actions. Running the checks below publishes nothing.

## 1. Confirm the scope

- [ ] Identify the exact source revision, intended version, release owner and destination. Match the version in package metadata, the Python package, the changelog and the [software citation](CITATION.cff).
- [ ] Check attribution for the software and the [research paper](docs/citation.md) separately. Cite the original scientific work and its reference implementation. Describe the operational extensions and evidence limits.
- [ ] Confirm authority to publish the code, documentation and evidence under the stated terms. Review [NOTICE](NOTICE), both license texts and [third-party material](THIRD_PARTY.md). Resolve any uncertain ownership or permissions before including an asset.
- [ ] Inspect tracked files, prior commits intended for publication, generated archives and documentation output. Exclude private records, ledgers, secrets, private service URLs, restricted model assets and build caches.

## 2. Reproduce the checks

Start with a fresh checkout and clean environments. Run the [contributor checks](CONTRIBUTING.md), including the strict documentation build and the printable guide. Compare the results with continuous integration for the exact revision when available. Investigate any skipped check or inconsistent result.

Install the release tooling in a clean build environment and use an empty distribution directory.

```sh
python -m pip install -r requirements-release.txt
cffconvert --validate
python -m build
python -m twine check --strict dist/*.whl dist/*.tar.gz
```

Inspect the wheel and source distribution file lists. Confirm the approved evidence and application templates are present, the declared licenses are included and the package has no undeclared runtime dependencies. Preserve the artifact checksums and the build log privately.

## 3. Test the artifacts

Install the wheel in a fresh virtual environment using its exact path. Repeat with the source distribution in a second environment. Run these checks from a new, empty directory outside the repository, with no source path overrides.

```sh
python -m pip check
python -m certhead --version
python -m certhead verify
python -m certhead report --out wind.html
python -m certhead export --out evidence.json
python -m certhead verify --file evidence.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
```

The verifier reconstructs five decisions from 60 candidate reports and 3,461 event log entries. The model selected in each period met all nine requirements. Verification consumes no additional privacy budget and grants no authorization to issue predictions.

The evidence identifier above applies only to the [historical wind power simulation](docs/verification.md). Compare the exported evidence across installations. In the offline explorer, compare a withheld prediction with a later authorized prediction.

Have a second reader follow the quickstart without the development workspace. Check the public-facing description of simulated timing, fixed cohorts, illustrative costs and record-level privacy. Keep any unresolved limitations in the release notes.

## 4. Publish only after approval

- [ ] Confirm the approved repository owner, visibility, version, rights and private reporting route. Verify that release credentials and workflow permissions are limited to their intended tasks.
- [ ] Publish the reviewed revision and versioned release only at the approved destination. Record the exact commit and artifact checksums.
- [ ] If website publication is authorized, verify that `main` points to the approved revision. Run the manual Pages workflow on `main` with its approval input selected. Check the workflow's actual commit, deployed navigation, installation instructions and citation links.
- [ ] If software archiving or package publication is separately authorized, verify the destination and release identity first. Record a software DOI or package URL only after it resolves to the intended version. Keep the paper DOI separate.
- [ ] Test a clean download and archive the release notes, checksums, validation results and known limitations. If any check fails, pause further distribution and follow [incident handling](SECURITY.md) where appropriate.

## First release workflows

The one-time **Publish CertHead v2.1.0** workflow accepts `v2.1.0` on the original repository's main branch. Run it after reviewing CI and the distribution contents. It checks the installed wheel, generates the guides, creates checksums and publishes the release at the tested commit. A changed main branch or existing tag stops publication. The job does not publish to a package index.

For **Publish approved documentation**, select GitHub Actions as the Pages source, then run the workflow from the approved main revision. This builds the documentation and writes the verified wind explorer to `site/explorer.html`. Confirm that the release tag and the published site correspond to the same revision for the initial release.

## CertHead 2.1.0 on PyPI

The distribution name is `certhead-ai`. Keep the Python import `certhead` in a fresh environment. The similarly named PyPI project `certhead` has a different owner and purpose.

The [PyPI workflow](.github/workflows/publish-pypi.yml) checks the tagged source from commit `84dd7233e08665cf83180b860c857557f5608d69`. It adapts the distribution name and installation description in a temporary copy and compares all 109 installed package files against the source, including the historical evidence. The original GitHub release remains unchanged.

The [publication run](https://github.com/MohitKumarRostock/CertHead/actions/runs/51484949634) uploaded [certhead-ai 2.1.0](https://pypi.org/project/certhead-ai/2.1.0/#files) through PyPI Trusted Publishing from `MohitKumarRostock/CertHead`, workflow `publish-pypi.yml`, environment `pypi`. Pushes that change the workflow or its build helper run checks only. This workflow targets the published version and should not be dispatched for a new release.

| Published file | SHA-256 |
|---|---|
| `certhead_ai-2.1.0-py3-none-any.whl` | `f6603785354450a4e7bf313f1a5f2f3f836e662ce86c1ccfa8549db9f7b86d90` |
| `certhead_ai-2.1.0.tar.gz` | `6f3c7fc519908d7645a5350a77d5adcec1f096da28666d4d7a16d9497ca432a3` |
