<a id="joint-privacy-and-risk-under-uncertain-dependence"></a>

# CertHead · Joint privacy and risk certification for trustworthy AI

<a id="when-does-asking-for-help-reduce-risk-and-cost"></a>

## Joint assessment of prediction and intervention

CertHead v2.2.0 assesses whether the same prediction model or decision rule meets specified requirements for privacy, risk and cost. A certificate identifies the decision, the information available to an observer and the evidence that supports the conclusion.

An **intervention** changes how a service responds to a request. In this assessment, the service can consult a second site when the first site may lack a required record. Both sites have the same underlying answer. The second site can supply a missing record, but it cannot correct an error in that answer.

The benefit depends on how often the same record is missing at both sites. For example, each site may lack a record for one request in eight. If those requests coincide, the second site cannot supply any of the missing records. If they never coincide, it has every record missing at the first site.

The available evidence can admit several ways in which errors and missing records occur together. A pattern that meets a risk limit may fail a cost comparison. CertHead tests which patterns satisfy **all requirements together** and supplies mathematical evidence for the bounds. A verifier checks this evidence against the inputs without repeating the optimization.

A fixed rule specifies when to contact the second site and when to use its answer. A request to the second site, termed a **call**, may reveal that the first site lacks a record. The privacy assessment limits what an observer can infer from the information disclosed about that decision.

An incorrect or missing answer counts as a failure. The `certhead.joint` module evaluates the squared error in predicting failure at the first site. It also assesses failure rates across all requests and among requests without a call. The rule must reduce expected cost relative to each site used alone.

[Joint assessment guide](https://mohitkumarrostock.github.io/CertHead/joint.html) · [PyPI distribution](https://pypi.org/project/certhead-ai/2.2.0/) · [Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead)

## Illustration with language models

A quantized DeBERTa-v3-small classifier judged whether a passage implied a statement in 2,147 [validation cases](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/ATTRIBUTION.txt) from the [Stanford Natural Language Inference corpus](https://aclanthology.org/D15-1075/). The analysis used these recorded judgments. It considered a service that must have access to the passage before returning a judgment. Both sites use the same judgment, but access to the passage can differ.

The study assigns each site a 12% probability of lacking the passage. Within each of two groups of requests, the probability that both sites lack it is at most 2%. At most 5% of calls may arrive late overall.

The rule permits one call or none for each batch of five requests. Under the [stated limits on errors, delays and charges](https://mohitkumarrostock.github.io/CertHead/joint.html#illustration-with-language-model-judgments), the rule meets all requirements if the observer sees only which request receives a call or that no call occurs. If the observer also learns which site supplied the answer, the same rule fails the privacy requirement.

The [cost comparison](https://mohitkumarrostock.github.io/CertHead/intervention/cost.html) uses the cost of one failure as its unit. Under the assumed conditions, the minimum expected saving is about 0.00846 units per 1,000 requests. An extra fee of 0.100 units per 1,000 calls makes the minimum negative. The [worked example](https://mohitkumarrostock.github.io/CertHead/language-models.html) compares two fees near the point at which the minimum reaches zero.

In the [purchasing example](https://mohitkumarrostock.github.io/CertHead/application.html#illustration-of-a-purchasing-decision), one million requests at the original prices yield a minimum expected saving of about $846 if a failure costs $100. A $1,000 integration charge exceeds this amount. The buyer cannot count on recovering that charge within the first million requests.

The [evaluation kit](https://mohitkumarrostock.github.io/CertHead/evaluate.html) includes a plan for comparing procedures on the same requests. An investment decision requires evidence from the intended service. Relevant measurements include local prices, response times and the frequency with which both sites lack the same record. The illustration provides no estimate of actual financial return.

<a id="a-reproducible-comparison"></a>

<a id="how-to-reproduce-a-decision"></a>

<a id="how-to-reproduce-a-decision-with-synthetic-data"></a>

## Reproduction with synthetic data

The commands below assume a new virtual environment with Python 3.10 or later. The current directory must contain a trusted copy of the attached Python installation file, called a wheel. Each output filename must be unused.

The example stores the evidence in `case.json` and the requirements, including the observer’s access to information, in `terms.json`. The software then creates a decision record. The final command checks that record and succeeds only if the evidence supports the rule.

```sh
python -m pip install --no-index --no-deps certhead_ai-2.2.0-py3-none-any.whl
python -m certhead joint example tighter --out case.json
python -m certhead joint example terms --out terms.json
python -m certhead joint issue case.json terms.json --out record.json
python -m certhead joint verify case.json terms.json record.json --require-supported
```

For each synthetic request, each site lacks a record with probability 1/8. The first site sends a randomized signal that reports whether it lacks the record. The signal is correct with probability 4/5 and reports the opposite with probability 1/5. From five such signals the rule selects at most one request for a call. A timely call changes the source of the answer only when the chosen signal indicates a missing record. At most 1/20 of all calls may arrive late.

The examples vary the upper bound on the probability of a shared absence and the information disclosed to an observer. The **instruction** identifies the request selected for a call or states that there is no call. The **supplier** is the site selected to provide the answer.

| Example inputs | Maximum probability of a shared absence within each group | Information visible to the observer | Decision |
| --- | --- | --- | --- |
| `tighter` with `terms` | 1/51 | Instruction | **Supported** |
| `separate` with `terms` | 1/48 | Instruction | **Unresolved** |
| `tighter` with `supplier` | 1/51 | Instruction and supplier | **Excluded** |

- **Supported.** The rule meets the performance requirements for every pattern of errors and missing records consistent with the evidence. Consider two batches that differ only in whether the first site has the record for one request. Each instruction is at most 17/8 times as likely in either batch as in the other.
- **Unresolved.** Raising the limit from 1/51 to 1/48 permits some patterns for which the rule costs more on average than using the first site alone. Other patterns satisfy all requirements.
- **Excluded.** The risk and cost results match those of the first example. Under an allowed pattern of delays, the observer can see a particular supplier in one batch but never in the other. No finite factor bounds this change in probability.

The commands reproduce the first row. For each additional comparison, the example names in the table replace `tighter` and `terms` in a fresh folder. Verification without `--require-supported` checks the record for any of the three outcomes. With this option, a valid but unresolved or excluded result returns exit code 3. Invalid input produces no decision.

<a id="assumptions-and-limits"></a>

<a id="when-do-these-conclusions-apply"></a>

## Assumptions and scope of the certificate

The statistical model describes two groups of requests. Both sites have the same probability of missing evidence. Requests are independent conditional on their groups. The model permits two schedules for contacting the second site. The privacy guarantee applies to one decision and the observations specified in the agreement. It excludes request and answer text, repeated decisions and the evidence files.

Verification checks whether the calculation follows from the supplied evidence and assumptions. The operator must separately establish that those assumptions hold in the intended service and decide whether to authorize use.

<a id="compatibility-and-evidence"></a>

<a id="which-earlier-results-can-i-check"></a>

<a id="which-records-can-the-software-verify"></a>

## Verification of decision records

The `certhead-ai` package provides the Python module `certhead`. Both `certhead joint` and `certhead-joint` run the joint assessment. For prediction models with a fixed feature extractor, the software evaluates nine privacy and performance requirements. The command `certhead verify` checks the historical wind simulation.

Verification of a study 12.38 record requires the original request, agreement and record as inputs to `certhead joint verify-prior`. That study required performance across a specified range of rates of simultaneous absence. The v2.2.0 assessment treats each possible rate as a property of the population under study. The two assessments can therefore draw different conclusions from the same evidence.

The software runs without third-party packages. The optional benchmark study uses a separate installation and recorded judgments. The project used AI assistance to assess reproducibility under the tested conditions. Independent replication and validation in an operating service require separate evidence.

[Scientific framework](https://arxiv.org/abs/2612.36569v1) · [Historical wind study](https://mohitkumarrostock.github.io/CertHead/wind.html) · [Private reporting procedure](https://github.com/MohitKumarRostock/CertHead/blob/main/SECURITY.md)

<a id="provenance"></a>

<a id="where-did-the-wind-measurements-come-from"></a>

## Sources and attribution of wind measurements

The historical wind simulation uses ENGIE La Haute Borne turbine observations from 2014–2015, available through [OpenOA](https://openoa.readthedocs.io/en/latest/examples/01_utils_examples.html). The [OpenOA archive of 5 May 2021](https://github.com/NatLabRockies/OpenOA/blob/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip) matches the [recorded checksum](https://github.com/MohitKumarRostock/CertHead/blob/750c3a9ebb0a2c078b4d53069f3347ba1d7758a3/docs/verification.md). [Published documentation](https://file.techscience.com/files/onlinefirst/2026/12.9/TSP_CMES_94789/TSP_CMES_94789.pdf#page=32) attributes the series to the [Etalab Open Licence 2.0](https://www.etalab.gouv.fr/wp-content/uploads/2018/11/open-licence.pdf). The project selected records and converted timestamps to Coordinated Universal Time (UTC). It then calculated statistics, generated reports with added randomness and simulated the decisions. The distribution excludes raw data. The archive contains no licence file, and the original ENGIE grant was unavailable for verification. No endorsement by ENGIE or OpenOA is implied.

<a id="sha-256-checksums-for-the-python-distributions"></a>

<a id="how-to-identify-the-two-published-files"></a>

## SHA-256 checksums of the software distributions

~~~text
34b877b0195fbff6ab6b25bb210a21af5b30a1d0162ea59bc5a801474e7446e3  certhead_ai-2.2.0-py3-none-any.whl
5e5fbb65790039c8b19399f815db572dee9bd39165df0e93d17d5056ad011e81  certhead_ai-2.2.0.tar.gz
~~~

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
