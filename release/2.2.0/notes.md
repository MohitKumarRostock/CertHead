<a id="joint-privacy-and-risk-under-uncertain-dependence"></a>

# CertHead · Joint privacy and risk certification for trustworthy AI

## When does asking for help reduce risk and cost?

CertHead v2.2.0 evaluates whether an AI service can reduce failures at an acceptable cost while limiting what a recipient learns from a request for help. A certificate records the result for a specific decision rule, the evidence supplied and the information the recipient can see.

Suppose two sites each lack a required record on one request in eight. If they lack exactly the same records, a second site cannot recover any of the missing answers. If different records are missing, a call may help. The individual rates alone cannot establish whether the call is worthwhile.

An **intervention** changes how the service handles a request. Here a rule chosen in advance decides when to call and which answer to use. A wrong or missing answer counts as a failure. The `certhead.joint` module checks prediction accuracy using squared error, the failure rate overall and the failure rate among requests without a call. It compares the cost with each site operating alone. A separate calculation checks how much the call can reveal.

[Joint assessment guide](https://mohitkumarrostock.github.io/CertHead/joint.html) · [PyPI distribution](https://pypi.org/project/certhead-ai/2.2.0/) · [Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead)

## Illustration with language models

A language model judged whether a passage supported a statement. The illustration uses 2,147 recorded judgments from the [Stanford Natural Language Inference corpus](https://aclanthology.org/D15-1075/). The sites share the model’s judgment but may differ in access to the passage. The second site can supply missing evidence. It cannot correct an error the sites share.

The study assumes that each site lacks the passage on 12% of requests and both lack it on at most 2% in each group. At most 5% of calls may be late overall. Under the [stated limits on errors, delays and charges](https://mohitkumarrostock.github.io/CertHead/joint.html#illustration-with-language-model-judgments), the rule allows at most one call per five requests. It meets the requirements when the recipient sees only which request receives a call or that no call occurs. Revealing which site supplied the answer makes the same rule fail the privacy test.

The [cost comparison](https://mohitkumarrostock.github.io/CertHead/intervention/cost.html) expresses costs in units of one failure. Under the assumed conditions, the smallest saving is about 0.00846 units per 1,000 requests. An extra charge of 0.100 units per 1,000 calls removes that minimum advantage. An operator would need local prices, evidence on delays and records of simultaneous failures to assess the business case. The [worked example](https://mohitkumarrostock.github.io/CertHead/language-models.html) shows how to reproduce the decision at two prices close to the point where the saving disappears. Financial returns require evidence from an operating service.

<a id="a-reproducible-comparison"></a>

<a id="how-to-reproduce-a-decision"></a>

## How to reproduce a decision with synthetic data

The following commands use a new virtual environment with Python 3.10 or later. The current folder must contain a trusted copy of the attached wheel, the Python installation file. The output filenames must be unused.

The first example writes the evidence to `case.json` and a description of what the recipient sees to `terms.json`. The software then creates a decision record. The final command checks the record and succeeds only if the evidence supports the rule.

```sh
python -m pip install --no-index --no-deps certhead_ai-2.2.0-py3-none-any.whl
python -m certhead joint example tighter --out case.json
python -m certhead joint example terms --out terms.json
python -m certhead joint issue case.json terms.json --out record.json
python -m certhead joint verify case.json terms.json record.json --require-supported
```

The three software examples below use synthetic data. Each site lacks a record with probability 1/8. For each of five requests, a randomized message reports whether the first site has the record. It reports truthfully with probability 4/5. The rule makes at most one call. At most 1/20 of all calls may arrive late.

The examples differ in how often both sites may lack the record and what a recipient can see. The instruction identifies the request selected for a call or says to skip the call. The supplier is the site chosen to provide the answer.

| Example inputs | Upper limit on the chance that both sites lack the record in each group | What the recipient sees | Decision |
| --- | --- | --- | --- |
| `tighter` with `terms` | 1/51 | Instruction | **Supported** |
| `separate` with `terms` | 1/48 | Instruction | **Unresolved** |
| `tighter` with `supplier` | 1/51 | Instruction and supplier | **Excluded** |

- **Supported.** All patterns of errors and missing records allowed by the evidence meet the performance requirements. The protected change concerns whether the first site has the record for one request. The same instruction can be at most 17/8 times as likely after this change as before, in either direction.
- **Unresolved.** Increasing the limit from 1/51 to 1/48 allows some patterns for which the rule costs more on average than relying on the first site. Other patterns still meet all the requirements.
- **Excluded.** The risk and cost results match the first example. Under an allowed pattern of delays, a recipient can observe one supplier for one input but never for the other. No finite factor can bound this change in probability across all allowed conditions.

The commands reproduce the first row. For each additional comparison, the example names in the table replace `tighter` and `terms` in a fresh folder. Verification without `--require-supported` checks the record for any of the three outcomes. With this option, a valid but unresolved or excluded result returns exit code 3. Invalid input produces no decision.

<a id="assumptions-and-limits"></a>

## When do these conclusions apply?

The model assumes two groups and the same underlying answer at both sites. Each site has the same individual probability of missing evidence. The requests are independent once their groups are known. The study allows two specified schedules for calls. The privacy comparison concerns one decision. It excludes the text of the request and answer, repeated use, evidence files and any other information beyond the agreement.

The verifier checks the arithmetic and the privacy calculation against the supplied evidence and assumptions. It cannot determine whether these inputs describe an operating service. A verified decision grants no permission to deploy.

<a id="compatibility-and-evidence"></a>

<a id="which-earlier-results-can-i-check"></a>

## Which records can the software verify?

The `certhead-ai` package provides the Python module `certhead`. Both `certhead joint` and `certhead-joint` run the joint assessment. The prediction tools retain all nine requirements for models that use a fixed feature extractor. The command `certhead verify` checks the historical wind simulation.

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
