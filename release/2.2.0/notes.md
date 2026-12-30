<a id="joint-privacy-and-risk-under-uncertain-dependence"></a>

# When does asking for help reduce risk and cost?

Suppose two sites each lack a required record on one request in eight. If both sites lack the record on exactly the same requests, the second site cannot supply a missing record. If the missing records differ, a call may help. This overlap matters even though each site still lacks a record one time in eight. Revealing which site supplied the answer can also expose information that the instruction alone would protect.

CertHead v2.2.0 adds an offline assessment of a **fixed intervention**, a rule chosen in advance for deciding when to call and which answer to use. The `certhead.joint` module checks how accurately the service predicts failure, using squared error. It also checks failures overall, failures among requests without a call and costs compared with using either site alone. A wrong or missing answer counts as a failure. A separate calculation checks whether the information visible to the recipient meets the privacy limit.

[Joint assessment guide](https://mohitkumarrostock.github.io/CertHead/joint.html) · [PyPI distribution](https://pypi.org/project/certhead-ai/2.2.0/) · [Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead)

<a id="a-reproducible-comparison"></a>

## How to reproduce a decision

The following commands use a new virtual environment with Python 3.10 or later. The current folder must contain a trusted copy of the attached wheel, the Python installation file. The output filenames must be unused.

The first example writes the evidence to `case.json` and a description of what the recipient sees to `terms.json`. The software then creates a decision record. The final command checks the record and requires a decision in favour of the rule.

```sh
python -m pip install --no-index --no-deps certhead_ai-2.2.0-py3-none-any.whl
python -m certhead joint example tighter --out case.json
python -m certhead joint example terms --out terms.json
python -m certhead joint issue case.json terms.json --out record.json
python -m certhead joint verify case.json terms.json record.json --require-supported
```

In each of three artificial examples, each site lacks the record with probability 1/8. For each of five requests, a randomized message reports whether the first site lacks the record. It tells the truth with probability 4/5. The rule makes at most one call for the five requests. Across all calls, at most 1/20 may arrive late.

The examples differ in how often both sites may lack the record and what a recipient can see. The instruction identifies the request selected for a call or says to skip the call. The supplier is the site chosen to provide the answer.

| Example inputs | Upper limit on the chance that both sites lack the record in each group | What the recipient sees | Decision |
| --- | --- | --- | --- |
| `tighter` with `terms` | 1/51 | Instruction | **Supported** |
| `separate` with `terms` | 1/48 | Instruction | **Unresolved** |
| `tighter` with `supplier` | 1/51 | Instruction and supplier | **Excluded** |

- **Supported.** All patterns of errors and missing records allowed by the evidence meet the performance requirements. The protected change concerns whether the first site has the record for one request. The same instruction can be at most 17/8 times as likely after this change as before, in either direction.
- **Unresolved.** Increasing the limit from 1/51 to 1/48 allows some patterns for which a call costs more on average than relying on the first site. Other patterns still meet all the requirements.
- **Excluded.** The risk and cost results match the first example. But a permitted delay can make one supplier visible for one input and impossible to observe for the other. No finite factor can bound this change in probability across all allowed conditions.

The commands reproduce the first row. For each additional comparison, the example names in the table replace `tighter` and `terms` in a fresh folder. Verification without `--require-supported` checks the record for any of the three outcomes. With this option, a valid but unresolved or excluded result returns exit code 3. Invalid input produces no decision.

<a id="assumptions-and-limits"></a>

## When do these conclusions apply?

The model assumes two groups and the same underlying answer at both sites. Each site has the same individual probability of missing evidence. The requests are independent once their groups are known. The study allows two specified schedules for calls. The privacy comparison concerns one decision. It excludes the text of the request and answer, repeated use, evidence files and any other information beyond the agreement.

The verifier checks exact arithmetic and the privacy calculation against the supplied case and agreement. It cannot tell whether they describe an operating service. The example expresses cost in units of one failure. It measures no financial return and grants no permission to operate.

<a id="compatibility-and-evidence"></a>

## Which earlier results can I check?

The `certhead-ai` package provides the Python module `certhead`. Both `certhead joint` and `certhead-joint` run the new assessment. The prediction tools retain all nine requirements for models that use a fixed feature extractor. The command `certhead verify` checks the historical wind simulation.

To check a record from study 12.38, `certhead joint verify-prior` uses the original request, agreement and record. That study required the rule to work across a specified range of rates at which both sites lacked evidence. Version 2.2.0 instead treats each possible rate as a property of the population being assessed. The same data can lead to different conclusions because the two studies ask different questions.

The core software runs without third-party packages. The optional benchmark study uses a separate installation and saved judgments. The project used AI assistance to check whether the calculations could be repeated under the tested conditions. Independent replication and performance in the field require separate evidence.

[Scientific framework](https://arxiv.org/abs/2612.36569v1) · [Historical wind study](https://mohitkumarrostock.github.io/CertHead/wind.html) · [Private reporting procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/SECURITY.md)

<a id="provenance"></a>

## Where did the wind measurements come from?

The historical wind simulation uses ENGIE La Haute Borne turbine observations from 2014–2015, available through [OpenOA](https://openoa.readthedocs.io/en/latest/examples/01_utils_examples.html). The [OpenOA archive of 5 May 2021](https://github.com/NatLabRockies/OpenOA/blob/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip) matches the [recorded checksum](https://github.com/MohitKumarRostock/CertHead/blob/750c3a9ebb0a2c078b4d53069f3347ba1d7758a3/docs/verification.md). [Published documentation](https://file.techscience.com/files/onlinefirst/2026/12.9/TSP_CMES_94789/TSP_CMES_94789.pdf#page=32) attributes the series to the [Etalab Open Licence 2.0](https://www.etalab.gouv.fr/wp-content/uploads/2018/11/open-licence.pdf). The project selected records and converted timestamps to Coordinated Universal Time (UTC). It then calculated statistics, generated reports with added randomness and simulated the decisions. The distribution excludes raw data. The archive contains no licence file, and the original ENGIE grant was unavailable for verification. No endorsement by ENGIE or OpenOA is implied.

<a id="sha-256-checksums-for-the-python-distributions"></a>

## How to identify the two published files

~~~text
34b877b0195fbff6ab6b25bb210a21af5b30a1d0162ea59bc5a801474e7446e3  certhead_ai-2.2.0-py3-none-any.whl
5e5fbb65790039c8b19399f815db572dee9bd39165df0e93d17d5056ad011e81  certhead_ai-2.2.0.tar.gz
~~~

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
