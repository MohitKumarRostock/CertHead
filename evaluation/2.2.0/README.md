<a id="certhead-220-evaluation-of-private-intervention"></a>
<a id="when-should-an-ai-service-ask-for-help"></a>

# Privacy, risk and cost of consulting a second source

**CertHead 2.2.0 · Joint privacy and risk certification for trustworthy AI**

Two sites store the same judgment about a passage. If the first site lacks the passage, a call to the second may restore access. A call also costs money and can reveal that the first site lacks the record. The assessment asks whether one rule for making calls limits disclosure, controls failures and reduces expected cost relative to each site used alone.

**Independent mathematical review.** The [worksheet](worksheet.md) contains the problem without answers. Reviewers seeking an independent derivation record their prior knowledge, assumptions, method and dated conclusions before reading further or consulting any program, solution or example. Prior exposure to an answer still permits a check of that answer.

<a id="which-question-would-you-like-to-investigate"></a>

## Scope of the evaluation

| Question | Material | Evidence obtained |
| --- | --- | --- |
| Do the mathematical limits follow from the rule? | [Worksheet](worksheet.md) and [solution](solution.md) | A derivation for a five-request batch with correct available answers and timely calls |
| Does the installed software reproduce the decisions? | [Synthetic study](run_study.py) and [language-model assessment](check_language.py) | Two separate reports covering seven and five checks, respectively |
| How do prices and delays affect the proposed purchase? | [Fee comparison](cost.html), [purchasing example](purchasing.html) and [calculations](check_commercial.py) | Conditional comparisons for hypothetical contracts |
| Does the model describe an operating service? | [Prospective study plan](field-plan.md) and [local report](report.md) | A design for measuring outcomes, costs and disclosure on the same eligible requests |

The [assessment archive](https://mohitkumarrostock.github.io/CertHead/intervention/CertHead-2.2.0-Assessment.zip) and its [SHA-256 checksum](https://mohitkumarrostock.github.io/CertHead/intervention/CertHead-2.2.0-Assessment.zip.sha256) identify this edition. The [evaluation page](https://mohitkumarrostock.github.io/CertHead/evaluate.html) also lists earlier archives. This edition retains the earlier synthetic tests, mathematical exercise and fee calculations. The language-model and purchasing checks are additions. Results from tests of earlier archives apply only to the files tested.

<a id="software-reproduction"></a>
<a id="how-to-repeat-the-software-checks"></a>

## Installation and offline checks

The commands assume Python 3.10 or later in a fresh virtual environment and the extracted kit as the working directory. The kit contains aggregate counts. The Python package, benchmark texts and model files are distributed separately.

The following command downloads the wheel from PyPI and checks it against the version and SHA-256 digest in [requirements.txt](requirements.txt). The [release checksums](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/release/2.2.0/SHA256SUMS) identify the wheel.

~~~sh
python -I -m pip install --only-binary=:all: --no-deps --require-hashes -r requirements.txt
~~~

For an offline installation with the [published wheel](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) in a local folder named `wheels`, the corresponding command is

~~~sh
python -I -m pip install --no-index --find-links wheels --only-binary=:all: --no-deps --require-hashes -r requirements.txt
~~~

After installation, each command below runs locally without a network connection. The programs write results to the terminal. They submit no reports.

~~~sh
python -I run_study.py
python -I check_language.py
~~~

<a id="what-do-the-seven-checks-mean"></a>

### Synthetic study

The first program checks the installation and verifies three decisions. It then tests whether changing a saving, the evidence or the observer invalidates the original record. Each of these three controls changes one item. A control passes only if the original record verified and the altered comparison fails for the expected reason.

### Language-model study

The second program reads [language.json](language.json), which supplies the counts, case, agreement and exact reference results. It issues and verifies four records. For each one, the program checks the privacy factor, decision, risk measures, call probability and minimum saving against each site. A fifth check replaces the positive primary saving in a copy of the verified base record with zero. The verifier must reject the altered record for the expected reason.

Both programs print a JSON summary. Exit code 0 means that every check passed. Code 1 indicates a discrepancy. Code 2 means a prerequisite was unavailable and no discrepancy was observed. A blocked check supplies no evidence of agreement. Installation failures and interruptions can prevent the program from printing a summary. The [local report](report.md) provides space for such attempts.

<a id="mathematical-comparison-and-cost-sensitivity"></a>
<a id="how-do-the-mathematical-exercise-and-cost-comparison-differ"></a>

### Mathematical and price checks

The first command evaluates six worksheet cases using the Python standard library. The second compares them with the package. The third checks two initial savings and twelve price changes, including exact break-even cases. The last reproduces the commercial scenarios and reports the effect of integration costs separately.

~~~sh
python -I check_math.py
python -I check_math.py --compare
python -I check_cost.py
python -I check_commercial.py
~~~

The worksheet assumes timely calls and correct available answers. The synthetic and language-model studies allow errors and late responses. Timing affects what a recipient can infer from the identity of the site used.

## Illustration with language-model judgments

A quantized DeBERTa-v3-small classifier judged whether a passage implied a statement for 2,147 pairs from the Stanford Natural Language Inference (SNLI) validation set. The [archived rule N0](https://github.com/MohitKumarRostock/CertHead/blob/c5c9cbdd162869eca9fb6e0b385e0c1605e429a7/research/12.26/ATTRIBUTION.txt) predicted entailment at a probability of at least one half. Neutral and contradictory pairs had negative reference labels.

When fewer than half the distinct words of the statement occurred in the passage, the classifier made 60 errors in 1,127 cases. It made 61 errors in the remaining 1,020. The [assessment](https://mohitkumarrostock.github.io/CertHead/language-models.html) treats these fractions as fixed group error probabilities. Replaying these calculations requires no classifier inference and gives no estimate of the quality of generated text.

### Assumptions and requirements

Each site lacks the passage with probability 12% in each group. Both sites lack it together with probability at most 2%. For each site and group, the probability of a simultaneous judgment error and absence differs from the product of their probabilities by at most 0.00025. Requests are independent conditional on their groups. The high-overlap share can range from 25% to 75%.

Each of five requests produces an independent report of availability that is correct with probability 4/5. The [rule](https://mohitkumarrostock.github.io/CertHead/joint.html) selects at most one request for a call. A switch requires a report of absence and a timely response. At most 5% of calls may be late overall. A missing passage or an incorrect judgment counts as one failure.

The forecast of first-site failure is 0 for reported availability and 0.5 for reported absence. Its mean squared error must be at most 0.20. Failure after the decision must be below 20% overall and among requests without a call. Expected cost must fall strictly below the cost of each site used alone over the permitted price range.

The protected fact is the availability of one passage at the first site. For a single decision, the agreement requires that changing this fact increase the probability of any observed event by at most a factor of 17/8 in either direction. This requirement concerns the stated observation. Text, logs, timing traces and repeated decisions require separate analyses.

### Expected results

One cost unit equals the cost assigned to one failure. The [cost model](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) includes site charges, operating costs and additional charges of 0.0005 per request and 0.005 per call. The table shows further fees and the smaller of the two minimum savings. The software compares exact fractions before rounding.

| Observer sees | Extra fee per 1,000 calls | Minimum saving per 1,000 requests | Decision |
| --- | ---: | ---: | --- |
| Instruction | 0 | +0.008461 | Supported |
| Instruction | 0.088 | +0.000088 | Supported |
| Instruction | 0.089 | −0.000007 | Unresolved |
| Instruction and site used | 0 | +0.008461 | Excluded |

With only the instruction visible, the privacy factor is 17/8. At the highest fee, some compatible distributions satisfy all performance requirements and others fail. Disclosing the site used leaves costs unchanged. Under the overall delay limit, a switch can be possible in one batch and impossible in a neighboring batch. No finite privacy factor then covers that observation.

All four records verify. Verification checks what follows from the supplied inputs. The buyer also needs evidence that these inputs describe the intended service. For one million eligible requests and an illustrative value of USD 100 per failure, the original minimum expected saving is USD 846.11. A separate integration charge of USD 1,000 reduces the first-year minimum to −USD 153.89. These amounts are conditional calculations. The operator retains authority over deployment.

<a id="how-to-report-and-cite-an-evaluation"></a>

## Reporting and attribution

A [public summary](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) is optional. Suspected certification errors, unauthorized activity or disclosure require the [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy).

CertHead 2.2.0 · Mohit Kumar, 2026. The [citation guide](https://mohitkumarrostock.github.io/CertHead/citation.html) distinguishes the software from the research by Mohit Kumar and Somayeh Kargaran. The examples use aggregate results from [SNLI](https://aclanthology.org/D15-1075/) and, in the commercial calculations, [SciTail](https://cdn.aaai.org/ojs/12022/12022-13-15550-1-2-20201228.pdf).

Original code is available under the [Apache License 2.0](LICENSE) and original documentation under [CC BY 4.0](CC-BY-4.0.txt). The software distribution carries its own [notices](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/THIRD_PARTY.md).
