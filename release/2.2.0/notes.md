# Joint privacy and risk under uncertain dependence

Two procedures can each be unavailable on one request in eight and still differ in how often both are unavailable together. That overlap can determine whether an intervention reduces expected cost. Revealing which procedure supplied the answer can invalidate the privacy guarantee even when the intervention improves performance.

CertHead v2.2.0 adds an offline assessment of a fixed intervention to the fixed-encoder prediction tools. The `certhead.joint` module checks squared prediction loss, overall failure, failure among requests without a call and cost relative to each procedure used alone. It separately checks what the specified recipient can infer. A wrong or missing answer counts as a failure.

[Joint assessment guide](https://mohitkumarrostock.github.io/CertHead/joint.html) · [PyPI distribution](https://pypi.org/project/certhead-ai/2.2.0/) · [Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead)

## A reproducible comparison

The following commands assume a new virtual environment with Python 3.10 or later, a trusted copy of the attached wheel in the working directory and unused output filenames.

```sh
python -m pip install --no-index --no-deps certhead_ai-2.2.0-py3-none-any.whl
python -m certhead joint example tighter --out case.json
python -m certhead joint example terms --out terms.json
python -m certhead joint issue case.json terms.json --out record.json
python -m certhead joint verify case.json terms.json record.json --require-supported
```

In all three synthetic cases, each procedure is unavailable with probability 1/8. Each of five positions reports primary absence truthfully with probability 4/5. The rule makes at most one call. At most 1/20 of calls may be late in aggregate.

| Case and agreement | Maximum probability of simultaneous absence in each group | Recipient observes | Verified decision |
| --- | --- | --- | --- |
| `tighter` with `terms` | 1/51 | Instruction | **Supported** |
| `separate` with `terms` | 1/48 | Instruction | **Unresolved** |
| `tighter` with `supplier` | 1/51 | Instruction and supplier | **Excluded** |

In the first comparison, every compatible distribution satisfies the performance requirements. The largest probability ratio for the instruction is 17/8. Raising the absence limit to 1/48 admits distributions with negative savings relative to the primary procedure. Other distributions still qualify. In the third comparison, the risk and cost results agree with the first. The permitted delays can make one supplier observable under one input and impossible under a neighboring input. No finite privacy factor then holds uniformly.

The commands reproduce the first case. The other comparisons use the corresponding example names in a fresh directory. Verification without `--require-supported` checks the record for any of the three decisions. With that option, a verified unresolved or excluded result returns exit code 3. Invalid input yields no decision.

## Assumptions and limits

The model uses two groups, a common underlying answer, equal marginal absence rates and one of two fixed call schedules. Positions are independent conditional on group membership. The privacy comparison changes one primary absence indicator in a single decision. It excludes text, repeated use, evidence files and observations outside the agreement.

The verifier checks the exact arithmetic and the privacy calculation against the supplied case and agreement. It cannot establish whether those inputs describe an operating service. One failure is the unit of cost. The comparisons measure no financial return and confer no operating permission.

## Compatibility and evidence

The distribution `certhead-ai` provides the Python module `certhead`. Both `certhead joint` and `certhead-joint` access the joint assessment. The fixed-encoder evaluation retains its nine requirements. The command `certhead verify` checks the historical wind simulation.

For research records from study 12.38, `certhead joint verify-prior` uses the original request, agreement and record. That study treated the range of simultaneous absence rates as an operating requirement. Version 2.2.0 treats the unknown rate as part of the distribution under assessment. The same data can therefore yield different findings under the two definitions.

The core software requires no third-party packages at runtime. The optional benchmark study uses a separate installation and recorded judgments. The project’s AI-assisted checks establish computational reproducibility under the tested conditions. Independent replication and field performance require separate evidence.

[Scientific framework](https://arxiv.org/abs/2612.36569v1) · [Historical wind study](https://mohitkumarrostock.github.io/CertHead/wind.html) · [Private reporting procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/SECURITY.md)

## Provenance

The retrospective wind study uses ENGIE La Haute Borne turbine observations from 2014–2015, available through [OpenOA](https://openoa.readthedocs.io/en/latest/examples/01_utils_examples.html). The [OpenOA archive of 5 May 2021](https://github.com/NatLabRockies/OpenOA/blob/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip) matches the [recorded checksum](https://github.com/MohitKumarRostock/CertHead/blob/750c3a9ebb0a2c078b4d53069f3347ba1d7758a3/docs/verification.md). [Published documentation](https://file.techscience.com/files/onlinefirst/2026/12.9/TSP_CMES_94789/TSP_CMES_94789.pdf#page=32) attributes the series to the [Etalab Open Licence 2.0](https://www.etalab.gouv.fr/wp-content/uploads/2018/11/open-licence.pdf). CertHead selected records, converted times to UTC and generated statistics, randomized reports and simulated decisions. The distribution excludes raw data. The archive contains no licence file, and the original ENGIE grant was unavailable for verification. No endorsement by ENGIE or OpenOA is implied.

## SHA-256 checksums for the Python distributions

~~~text
34b877b0195fbff6ab6b25bb210a21af5b30a1d0162ea59bc5a801474e7446e3  certhead_ai-2.2.0-py3-none-any.whl
5e5fbb65790039c8b19399f815db572dee9bd39165df0e93d17d5056ad011e81  certhead_ai-2.2.0.tar.gz
~~~

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
