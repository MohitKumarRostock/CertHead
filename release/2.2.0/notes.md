# CertHead v2.2.0 · Joint privacy and risk under uncertain dependence

When the primary procedure has no answer, a timely alternative can help. How often are **both** procedures unavailable, and who learns which one supplied the answer? Either question can change the decision even if the two individual absence rates stay fixed.

CertHead adds an offline assessment of a fixed intervention to the existing fixed-encoder prediction tools. The new `certhead.joint` module checks prediction loss, overall failure, failure among requests without a call, and savings against each of two reference procedures. It separately checks the likelihood ratio for the observation the recipient is allowed to see. A wrong or absent answer counts as a failure.

## A reproducible comparison

Activate a new virtual environment and run the commands from a directory containing a trusted copy of the wheel. Choose unused output filenames.

```sh
python -m pip install --no-index --no-deps certhead_ai-2.2.0-py3-none-any.whl
python -m certhead joint example tighter --out case.json
python -m certhead joint example terms --out terms.json
python -m certhead joint issue case.json terms.json --out record.json
python -m certhead joint verify case.json terms.json record.json --require-supported
```

All three examples use the five-position schedule. Each procedure is unavailable with probability 1/8, the report of primary absence is truthful with probability 4/5, and at most 1/20 of calls may be late in aggregate.

The first comparison below uses the two exported files. To reproduce either of the others, export the named examples into a fresh directory, issue a new record and verify it there. Omit `--require-supported` to check a record regardless of the decision.

| Synthetic case and agreement | What the recipient sees | Verified decision |
| --- | --- | --- |
| `tighter` with `terms` | The instruction | **Supported.** With joint absence capped at 1/51 in each group, every compatible distribution qualifies. The likelihood ratio bound is 17/8. |
| `separate` with `terms` | The instruction | **Unresolved.** Raising the cap to 1/48 allows both passing and failing distributions. The worst saving against the primary procedure turns negative. |
| `tighter` with `supplier` | The instruction and the identity of the supplying procedure | **Excluded.** Under the pooled delay allowance there is no uniform finite privacy bound, even though every compatible distribution passes the risk and cost tests. |

A verified record shows that the conclusion follows from the supplied case and agreement. Verification checks exact arithmetic witnesses and the privacy calculation. It cannot establish that the inputs describe a real service. With `--require-supported`, a verified unresolved or excluded decision returns exit code 3. Invalid input gives no decision.

## Assumptions and limits

The model uses two groups, a common underlying answer, equal marginal absence rates and one of two fixed call schedules. Positions are independent conditional on their groups. The privacy comparison changes a single primary absence indicator in one decision. It does not cover prompt text, repeated use, the evidence files or additional observations outside the agreement. Savings are measured in failure units. No operating permission follows from any result.

## Compatibility and evidence

The distribution is `certhead-ai`. The import remains `certhead`. The new command is available as `certhead joint` or `certhead-joint`. The existing `certhead verify` command checks the historical wind simulation. The fixed-encoder evaluation retains its nine requirements.

For old Phase 12.38 comparisons, preserve the original request, agreement and record and use `certhead joint verify-prior`. Those comparisons treated the range of joint absence rates as an operating requirement. In the new assessment, the unknown joint absence rate is part of the distribution being assessed. A finding of insufficient evidence under the new definition does not amend a historical decision.

The core requires no third-party packages at runtime. The optional benchmark comparison uses a separate installation and earlier recorded judgments. The project’s checks are internal and AI-assisted. They establish neither independent human validation nor field performance.

[Scientific framework](https://arxiv.org/abs/2612.36569v1) · [Historical wind study](https://mohitkumarrostock.github.io/CertHead/wind.html) · [Private reporting procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/SECURITY.md)

## Provenance

The retrospective wind study uses ENGIE La Haute Borne turbine observations from 2014–2015, available through [OpenOA](https://openoa.readthedocs.io/en/latest/examples/01_utils_examples.html). The [OpenOA archive of 5 May 2021](https://github.com/NatLabRockies/OpenOA/blob/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip) matches the [recorded checksum](https://github.com/MohitKumarRostock/CertHead/blob/750c3a9ebb0a2c078b4d53069f3347ba1d7758a3/docs/verification.md). [Published documentation](https://file.techscience.com/files/onlinefirst/2026/12.9/TSP_CMES_94789/TSP_CMES_94789.pdf#page=32) attributes the series to the [Etalab Open Licence 2.0](https://www.etalab.gouv.fr/wp-content/uploads/2018/11/open-licence.pdf). CertHead selected records, converted times to UTC and generated statistics, randomized reports and simulated decisions. The raw data are omitted. No endorsement by ENGIE or OpenOA is implied.

Checksums for the Python files

~~~text
34b877b0195fbff6ab6b25bb210a21af5b30a1d0162ea59bc5a801474e7446e3  certhead_ai-2.2.0-py3-none-any.whl
5e5fbb65790039c8b19399f815db572dee9bd39165df0e93d17d5056ad011e81  certhead_ai-2.2.0.tar.gz
~~~
