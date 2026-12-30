# CertHead 2.2.0

## Joint privacy and risk certification for trustworthy AI systems

CertHead assesses whether **one prediction model or decision rule** meets requirements for privacy, risk and cost together. The Python package supports two applications.

- **Private prediction.** A device sends a randomized message about a new input. A recipient converts that message to a score. CertHead uses protected summaries of study records to compare predictors with a fixed feature extractor.
- **Access to evidence.** A document review service judges whether a passage supports a claim. Readers need the original passage to check the judgment. A call to a second site may recover a missing copy. The call also costs money and can reveal which passage the first site lacks. CertHead assesses a rule for making these calls under a specified limit on disclosure.

[Documentation](https://mohitkumarrostock.github.io/CertHead/) · [GitHub release](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) · [Interactive examples](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Evaluation kit](https://mohitkumarrostock.github.io/CertHead/evaluate.html)

### A first calculation

CertHead requires Python 3.10 or later and has no third-party runtime dependencies. The distribution name is `certhead-ai` and the Python import name is `certhead`. The following commands assume a [fresh virtual environment](https://mohitkumarrostock.github.io/CertHead/quickstart.html#install-certhead).

```sh
python -m pip install certhead-ai==2.2.0
python -m certhead --version
```

The expected output is `CertHead 2.2.0`. For an offline installation with the [verified wheel](https://github.com/MohitKumarRostock/CertHead/blob/main/RELEASE.md) in the working directory, the [release checksum](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/release/2.2.0/SHA256SUMS) identifies the file. The installation command is `python -m pip install --no-index --no-deps certhead_ai-2.2.0-py3-none-any.whl`.

The first calculation uses **synthetic data**. Two sites store the same answer. Each lacks the supporting record with probability 1/8. The evidence limits how often both sites lack the same record in each group of requests. A wrong or missing answer counts as one failure.

The first two commands create the evidence file and the agreement specifying the observer’s information, privacy limit and charges. The third writes a decision record. Each output filename must be unused. The final command verifies the record against both inputs and requires a supported decision.

```sh
python -m certhead joint example tighter --out case.json
python -m certhead joint example terms --out terms.json
python -m certhead joint issue case.json terms.json --out record.json
python -m certhead joint verify case.json terms.json record.json --require-supported
```

| Receipt field | Meaning |
|---|---|
| `verified=true` | The calculation agrees with the evidence and agreement. |
| `status=supported` | The rule satisfies all requirements under every condition allowed by the inputs. |
| `operating_permission=false` | The operator retains responsibility for authorization. |

Both `certhead joint` and `certhead-joint` provide the same commands. The separate command `certhead verify` checks the [historical wind simulation](https://mohitkumarrostock.github.io/CertHead/verification.html).

### What a verified certificate establishes

If the service called only for missing records, a call would reveal that a record was missing. To limit disclosure, the first site randomizes its report of availability for each of five requests. Each report is truthful with probability 4/5, independently across requests. The service uses the reports to select at most one request for a call. It switches to the second site only if the chosen report indicates absence and the reply arrives in time. The example allows at most 5% of calls to arrive late overall. The agreement sets a privacy factor of at most 17/8.

The [Python interface](https://mohitkumarrostock.github.io/CertHead/api.html) allows the evidence and the observer’s information to vary separately.

```python
from certhead import joint

for name, agreement in (("tighter", "terms"), ("separate", "terms"), ("tighter", "supplier")):
    case = joint.example(name)
    terms = joint.example(agreement)
    record = joint.issue(case, terms)
    receipt = joint.verify(case, terms, record)
    print(name, agreement, receipt["verified"], receipt["status"], receipt["factor"])
```

| Maximum probability of joint absence in each group | Observer sees | Privacy factor | Decision |
|---|---|---:|---|
| 1/51 | Selected request or instruction to make no call | 17/8 | `supported` |
| 1/48 | The same instruction | 17/8 | `unresolved` |
| 1/51 | Instruction and site used | `infinity` | `excluded` |

The first two cases differ only in the upper limit on joint absence. At 1/51, every distribution consistent with the evidence satisfies all risk and cost requirements. At 1/48, some satisfy all requirements and others fail the cost test.

The **privacy factor** compares batches that differ only in whether the first site has one record. For the instruction alone, the probability of each observable event in either batch is at most 17/8 times its probability in the other. When the observer also sees which site the service used, the permitted delays can make a switch possible in one batch and impossible in the other. No finite factor then suffices.

A privacy violation or the absence of any qualifying distribution excludes the rule. All three decisions verify because each follows from its inputs. The verifier checks exact bounds and recomputes the privacy factor. The operator must establish the accuracy of the inputs.

The privacy guarantee covers one decision and the stated observation. It excludes text, input files, logs, timing traces and repeated disclosures.

Successful verification normally returns exit code 0. With `--require-supported`, a verified unresolved or excluded decision returns 3. Invalid input returns 2 and yields no decision.

### Language-model application

**Recorded judgments.** A report that 120 people completed a study supports the claim that more than 100 completed it. This illustrates the task of recognizing whether a passage implies a statement. In the [archived evaluation](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/ATTRIBUTION.txt), a quantized DeBERTa-v3-small classifier made 121 errors on 2,147 pairs from the Stanford Natural Language Inference validation set. The [language-model assessment](https://mohitkumarrostock.github.io/CertHead/language-models.html) uses the observed error fractions in two groups defined by word overlap as fixed inputs.

**Hypothetical service.** Both sites store the same judgment. Retrieving a passage can restore access to the evidence. A shared judgment error persists at either site. In each group, the study assumes a 12% probability that each site lacks the passage and at most a 2% probability that both lack it. At most 5% of calls arrive late overall. Under the [full assumptions](https://mohitkumarrostock.github.io/CertHead/language-models.html#assumptions-about-the-service), the five-request rule is supported when the observer sees only the instruction. Disclosing the site used excludes the rule under the same privacy limit.

The minimum expected reduction against the first site is 6.887149 failures per 1,000 requests. One cost unit equals the assigned cost of one failure. At the highest price, additional charges absorb 6.878688 units per 1,000 requests. Minimum expected savings per 1,000 requests are **0.008461 units** against the first site and **1.516200** against the second.

**Illustrative purchase.** In the [purchasing example](https://mohitkumarrostock.github.io/CertHead/application.html#illustration-of-a-purchasing-decision), a buyer expects one million eligible requests and assigns USD 100 to each failure. A USD 1,000 integration charge reduces the minimum expected operating saving of USD 846.11 to a first-year minimum of −USD 153.89. The negative minimum means the evidence allows a loss in the first year.

The [evaluation kit](https://mohitkumarrostock.github.io/CertHead/evaluate.html) supplies `check_language.py` for four cases and `check_commercial.py` for the [purchasing calculations](https://mohitkumarrostock.github.io/CertHead/intervention/purchasing.html). These examples use aggregate error counts. The wheel contains no language-model weights, benchmark text or individual judgments. Evidence from an operating service is necessary to estimate financial returns.

### Prediction guarantees

A prediction head estimates an outcome from features produced by a fixed encoder. The [study design](https://mohitkumarrostock.github.io/CertHead/api.html#population-and-fixed-pool-comparisons) determines which cases the risk bounds describe.

- `fit_and_certify` uses independent training and assessment samples from the same population.
- `fit_sample` uses one release of noisy counts to fit and assess on the supplied records.
- `fit_fixed_holdout` assesses the trained head on a separate, fixed test set.
- `fit_pool` samples without replacement to assess whether the requested improvement remains possible on the full pool. The procedure can leave the reserved training records unread.

The last three designs require binary targets. The [scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html) explain how each design accounts for uncertainty.

For scheduled prediction, the same head must meet [nine requirements](https://mohitkumarrostock.github.io/CertHead/certificates.html). Two limit disclosure about a study record and a new input, respectively. The other seven concern prediction risk, excess risk, recall, the false positive rate, relative risk reduction, expected cost savings and expected review workload.

Under the [stated assumptions](https://mohitkumarrostock.github.io/CertHead/privacy.html), the seven performance bounds hold simultaneously across the fitted candidates and up to five scheduled evaluations with probability at least 96%. The probability concerns noise added to screening and evaluation summaries for fixed records. The intervention assessment has a separate mathematical specification.

<a id="evidence-and-continuity"></a>

### Assumptions and compatibility

The [intervention model](https://mohitkumarrostock.github.io/CertHead/joint.html) uses two groups of requests. Both sites in both groups have the same probability of lacking a record. Requests are independent given their groups. The second group’s share ranges from one quarter to three quarters. The software also supports exactly one call per block of ten requests.

The installed [specification](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) at `certhead/joint/METHOD.md` describes the inputs and proof checks. Fractional inputs use strings in lowest terms, such as `"1/8"`. Calculations assume trusted local files and sufficient computing resources. The [selection probabilities](https://mohitkumarrostock.github.io/CertHead/joint.html#decision-rule-for-consulting-a-second-source) describe the two schedules referenced in the specification.

- `joint.from_census(req, mode, cap=None)` converts public counts into a case. The modes are `joint`, `separate`, `marginal` and `bounded`. Only `bounded` takes a limit on absolute covariance, such as `"1/4000"`.
- `joint.dependence_limit(case, terms)` assesses how far the association between an error and each site’s absence can depart from independence within the supplied intervals. For a finite boundary, `inclusive` indicates whether the boundary qualifies. A decision at a proposed limit requires a new assessment.
- `joint.aggregate.assess` and `joint.aggregate.verify` assess and check earlier studies of aggregate evidence. The command `certhead joint research --help` describes the separate research environment. The function `joint.verify_prior(request, term, record)` reconstructs a historical comparison. The check cannot authenticate the earlier installation.

Version 2.2.0 retains the prediction and verification interfaces from 2.1.0. The source archive includes the earlier guide as `LEGACY.md`. Older distributions named `certhead` share the same import name as `certhead-ai`. Separate environments avoid conflicts. Reproducing a past assessment also requires its evidence and record of privacy expenditure.

### Attribution and use

Mohit Kumar and Somayeh Kargaran describe private model selection in [Certified Private Task Adaptation for Trustworthy AI](https://arxiv.org/abs/2612.36569v1). The scheduled prediction procedure and the [intervention assessment](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) are subsequent developments. The [citation guide](https://mohitkumarrostock.github.io/CertHead/citation.html) identifies the software and research studies separately.

The [CertHead repository](https://github.com/MohitKumarRostock/CertHead) includes [LICENSE](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/LICENSE), [NOTICE](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/NOTICE), [NOTICE.aggregate](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/NOTICE.aggregate) and the [third-party attribution record](https://github.com/MohitKumarRostock/CertHead/blob/main/THIRD_PARTY.md). Original software is available under Apache 2.0 and original documentation under [CC BY 4.0](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/LICENSES/CC-BY-4.0.txt). The historical simulation uses ENGIE’s [La Haute Borne data in OpenOA](https://github.com/NatLabRockies/OpenOA/blob/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip), attributed to the Etalab Open Licence 2.0 in the source record. Each component retains its own terms.
