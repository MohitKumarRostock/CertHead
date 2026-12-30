# CertHead 2.2.0

## Joint privacy and risk certification for trustworthy AI systems

CertHead evaluates whether the same prediction model or decision rule satisfies requirements for privacy, risk and cost. The Python package supports two assessments.

- **Prediction.** A fixed encoder converts each input into numerical features. CertHead trains small models on a selected feature and compares them with a reference model. A candidate must meet [nine requirements](https://mohitkumarrostock.github.io/CertHead/certificates.html), including limits on prediction error, disclosure and demand for human review.
- **Access to evidence.** A service may need a supporting record before it can return an answer. A second site may have the missing record. The request for that record can itself reveal what the first site lacks. CertHead assesses whether a rule for contacting the second site limits this disclosure, controls failures and costs less on average than using either site alone.

The [language-model study](https://mohitkumarrostock.github.io/CertHead/language-models.html) uses 2,147 recorded judgments about whether a passage supports a statement. Both sites use the same judgment. A second site can supply a missing passage but cannot correct a shared error. The study shows how the fee for retrieval can change the cost conclusion and how identifying the source of the answer can invalidate the privacy guarantee. Availability, delays and prices are assumptions about a hypothetical service. A [commercial assessment](https://mohitkumarrostock.github.io/CertHead/application.html) requires evidence from the intended service.

### A first calculation

CertHead requires Python 3.10 or later and has no third-party runtime dependencies. The distribution name on PyPI is `certhead-ai`. The Python import name is `certhead`. The following commands assume a [fresh virtual environment](https://mohitkumarrostock.github.io/CertHead/quickstart.html#install-certhead).

```sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
```

The expected output is `CertHead 2.2.0`. For offline installation with the [verified wheel](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md) in the working directory, the first command becomes `python -m pip install --no-index --no-deps certhead_ai-2.2.0-py3-none-any.whl`.

In this synthetic example, each site lacks the answer to one request in eight on average. How often both sites lack the **same** answer determines how much a second site can help. The evidence sets an upper limit on that overlap. CertHead tests the proposed rule across all patterns of errors and missing answers consistent with the evidence.

The first two commands create the evidence file (`case.json`) and the agreement specifying the observation, privacy limit and extra charges (`terms.json`). The third writes the decision and its mathematical justification to `record.json`. Each output filename must be unused. The final command checks the record against both original files.

```sh
python -m certhead joint example tighter --out case.json
python -m certhead joint example terms --out terms.json
python -m certhead joint issue case.json terms.json --out record.json
python -m certhead joint verify case.json terms.json record.json --require-supported
```

The receipt reports `verified=true`, `status=supported` and `operating_permission=false`. The calculation agrees with the supplied inputs. The rule meets the requirements under all conditions allowed by those inputs. Authorization to use the rule remains the operator’s responsibility.

Both `certhead joint` and `certhead-joint` provide the same commands. The separate command `certhead verify` checks the [historical wind simulation](https://mohitkumarrostock.github.io/CertHead/verification.html).

### What a verified certificate establishes

The service processes five requests together and can contact the second site for at most one of them. Each request has an independent randomized report of whether the first site lacks the answer. The report is correct with probability 4/5. The service switches to the second site only for a timely response to a selected request whose report indicated an absence. A wrong or missing answer counts as a failure.

The following [Python example](https://mohitkumarrostock.github.io/CertHead/api.html) varies the evidence and the information visible to the observer.

```python
from certhead import joint

for data, agreement in [("tighter", "terms"), ("separate", "terms"), ("tighter", "supplier")]:
    case = joint.example(data)
    terms = joint.example(agreement)
    record = joint.issue(case, terms)
    receipt = joint.verify(case, terms, record)
    print(receipt["verified"], receipt["status"], receipt["factor"])
```

| Maximum probability of absence at both sites in each group | Observer sees | Verified decision | Privacy factor |
| --- | --- | --- | --- |
| 1/51 | Which request receives a call, or that none does | `supported` | 17/8 |
| 1/48 | The same instruction | `unresolved` | 17/8 |
| 1/51 | The instruction and which site supplied the answer | `excluded` | `infinity` |

Increasing the overlap limit from 1/51 to 1/48 admits patterns under which retrieval costs too much. Other patterns still yield a saving. The evidence therefore leaves the decision unresolved.

The first and third cases differ only in what the observer sees. When the first site’s access to one answer changes, the probability of any observable instruction can increase by at most a factor of 17/8 in either direction. If the observer also learns the supplier, a permitted pattern of delays makes an event possible in one batch and impossible in the other. No finite factor covers this observation.

All three results verify. The verifier checks the exact bounds and the evidence that each bound is attained. It cannot establish the accuracy of the input data. The privacy result concerns one decision and the specified observation. It provides no protection for the input files, the text of an answer or repeated disclosures. Additional observations such as scores, logs and timing traces require separate analysis. The certificate gives no assurance of safety for an individual case.

A successful calculation normally returns exit code 0. Invalid input returns 2 and yields no decision. With `--require-supported`, a verified unresolved or excluded decision returns 3.

### Evidence and continuity

The [mathematical specification](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) is also available in the installation as `certhead/joint/METHOD.md`. It describes the inputs, costs, timing assumptions and proofs. The calculation assumes trusted local files and sufficient computing resources. Fractional inputs use strings in lowest terms, such as `"1/8"`.

The [intervention assessment](https://mohitkumarrostock.github.io/CertHead/joint.html) considers two groups of requests. In each group the sites have the same probability of lacking an answer. Equal probabilities alone do not establish independence. Requests are independent given their group assignments. The second group accounts for one quarter to three quarters of requests in expectation. The software also supports a second schedule with exactly one call per ten requests.

- `joint.from_census(req, mode, cap=None)` converts public counts for a finite population into a case. The modes are `joint`, `separate`, `marginal` and `bounded`. Only `bounded` takes a limit on absolute covariance, such as `"1/4000"`. When the request calls for fitting a decoder, the function uses the exact optimizer.
- `joint.dependence_limit(case, terms)` finds how far the evidence can allow departures from independence between errors and missing answers while retaining support. The `inclusive` field indicates whether a finite boundary qualifies. A decision at a proposed limit requires a new assessment.
- `joint.aggregate.assess` and `joint.aggregate.verify` reproduce the four forms of aggregate evidence in Phase 12.37. The version field identifies the calculation used. For Phase 12.38, `joint.verify_prior(request, term, record)` reconstructs the historical comparison. It cannot authenticate the earlier installation.
- `certhead joint research --help` describes the separate environment for the Phase 12.37 archive, which requires its original software versions and fitted language-model judgments. The wheel contains no language-model weights, benchmark texts or derived language records.

Version 2.2.0 retains the prediction and verification interfaces from version 2.1.0. The source archive includes the earlier README as `LEGACY.md` with the original section names and commands. The reference to Section 2 in `METHOD.md` concerns the allocation rule in Phase 12.39, described in Section 5 of the consolidated report.

Earlier installations named `certhead` share the same Python import name as `certhead-ai`. A separate environment avoids conflicts and preserves the original installation. Reproducing an earlier assessment also requires its evidence and record of privacy expenditure.

### Attribution and use

Mohit Kumar and Somayeh Kargaran describe the foundations of private prediction in [Certified Private Task Adaptation for Trustworthy AI](https://arxiv.org/abs/2612.36569v1). The intervention assessment extends this work to a finite decision problem under explicit assumptions. The [citation guide](https://mohitkumarrostock.github.io/CertHead/citation.html) identifies the software and studies separately.

The [CertHead repository](https://github.com/MohitKumarRostock/CertHead) includes `LICENSE`, `NOTICE`, `NOTICE.aggregate` and the [third-party attribution record](https://github.com/MohitKumarRostock/CertHead/blob/main/THIRD_PARTY.md). Original code is available under Apache 2.0 and original documentation under CC BY 4.0. The historical simulation uses ENGIE’s [La Haute Borne data in OpenOA](https://github.com/NatLabRockies/OpenOA/blob/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip), attributed to the Etalab Open Licence 2.0 in the source record. Each component retains its own terms.
