# CertHead 2.2.0

## Joint privacy and risk certification for trustworthy AI systems

CertHead 2.2.0 combines the fixed-encoder prediction and verification interfaces in CertHead 2.1.0 with an offline assessment of interventions under uncertain dependence. The distribution name is `certhead-ai`. The import name is `certhead`. There are no third-party runtime requirements.

### A first calculation

Installation uses the supplied wheel in a new virtual environment. All commands below use that environment's Python. The two example files specify a synthetic class of distributions and an observation agreement. The issue command computes the worst margins and supplies exact witnesses. The verify command checks those witnesses against both original files.

```sh
python -m pip install --no-index --no-deps certhead_ai-2.2.0-py3-none-any.whl
python -m certhead joint example tighter --out case.json
python -m certhead joint example terms --out terms.json
python -m certhead joint issue case.json terms.json --out record.json
python -m certhead joint verify case.json terms.json record.json --require-supported
```

The receipt reports `supported`. Both `certhead joint` and `certhead-joint` provide the same commands. The original `certhead verify` command still checks the historical wind evidence. Section names and commands for that study are preserved in the archived 2.1.0 README supplied as LEGACY.md in the source archive.

### What a verified certificate establishes

The illustration compares an intervention with two reference procedures. Both procedures use the same underlying answer. The intervention can substitute a timely alternative after a randomized report of primary absence. The assessment varies the joint distribution of error and the two absences within explicit bounds. In each group the marginal absence rates agree. Positions are independent conditional on group assignments. The randomized report of primary absence is truthful with probability 4/5. There are two fixed schedules and two groups. The second group occupies between a quarter and three quarters of positions in expectation.

The protected change is one assigned absence indicator in a single decision. A bound on the likelihood ratio applies to the specified recipient observation. A recipient who sees an additional score, log, supplier, answer or timing trace can require a separate analysis. This procedure does not make its inputs private. It supplies no text privacy, repeated-use accounting, individual safety guarantee or permission to deploy.

```python
from certhead import joint

for data, agreement in [("tighter", "terms"), ("separate", "terms"), ("tighter", "supplier")]:
    case = joint.example(data)
    terms = joint.example(agreement)
    record = joint.issue(case, terms)
    receipt = joint.verify(case, terms, record)
    print(receipt["verified"], receipt["status"], receipt["factor"])
```

The three verified outcomes are supported, unresolved and excluded, respectively. In the last case the supplier is visible and only average delay is restricted. A finite pure factor cannot be guaranteed uniformly. A correct computation of exclusion remains a valid record. The ordinary exit status is zero on successful computation, two for invalid assessment input, and three for a valid negative or unresolved decision when `--require-supported` is specified. A file named by `--out` must be new.

### Evidence and continuity

- `joint.from_census(request, mode, cap=None)` converts a public finite census. A fitted decoder uses the existing exact optimizer. Modes are `joint`, `separate`, `marginal` and `bounded`. Only the last takes a cap, such as `"1/4000"`. Symmetric marginal rates do not establish independence.
- `joint.dependence_limit(case, terms)` computes the covariance boundary within the declared intervals. Its inclusivity depends on which requirement binds. An exact decision requires a new assessment at the desired cap.
- `joint.aggregate.assess` and `joint.aggregate.verify` preserve the Phase 12.37 four-form aggregate calculations. Their version field identifies that calculation profile. `joint.verify_prior(request, terms, record)` reconstructs the comparison in a Phase 12.38 record using the recorded historical profile. It cannot authenticate the earlier installation.
- `certhead joint research --help` describes the separate reference environment. The Phase 12.37 archive uses its original software versions and fitted language-model judgments. It must have a different environment. No language-model weights, benchmark texts or derived language records are bundled in this wheel.
- `certhead/joint/METHOD.md` in the installed package gives input fields, explicit costs, timing models and proof conventions. JSON inputs use canonical reduced rationals. Calculations assume trusted resources and local files. An error gives no decision.

### Attribution and use

The underlying scientific framework is described by Mohit Kumar and Somayeh Kargaran in [Certified Private Task Adaptation for Trustworthy AI](https://arxiv.org/abs/2612.36569v1). The extension is a conditional finite decision analysis. A positive value in failure units does not measure financial return. Evidence quality, actual recipients, deployment procedures and commercial terms require separate review.

See LICENSE, NOTICE, NOTICE.aggregate and THIRD_PARTY.md. The earlier wind evidence remains to preserve the original verifier. The project repository is [CertHead](https://github.com/MohitKumarRostock/CertHead).

Use a new virtual environment when moving from an earlier installation named `certhead`. The two distribution names share the same Python import. Preserve the original environment, evidence and ledger. The guide's historical reference to Section 2 in METHOD.md denotes the allocation in Phase 12.39, described in Section 5 of the consolidated report.

The package includes original code under Apache 2.0 and original documentation under CC BY 4.0. The historical simulation derives from ENGIE's [La Haute Borne data in OpenOA](https://github.com/NatLabRockies/OpenOA/blob/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip), attributed to the Etalab Open Licence 2.0 in the sources listed in THIRD_PARTY.md. Each component retains its own terms.
