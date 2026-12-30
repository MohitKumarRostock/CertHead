<a id="certhead-220-evaluation-of-private-intervention"></a>

<a id="when-should-an-ai-service-ask-for-help"></a>

# Privacy, risk and cost of consulting a second source

**CertHead · Joint privacy and risk certification for trustworthy AI**

An AI service may need a record to support its answer. If the primary source lacks the record, the service may request it from a second source. This action is an **intervention**. The second source might infer from the request that the first source lacks the record, even if it sees none of the user’s text.

CertHead 2.2.0 evaluates the rule that determines when the service intervenes. The rule must limit what the recipient can infer, meet the specified performance requirements and reduce expected cost relative to each source used alone.

The [evaluation kit](https://mohitkumarrostock.github.io/CertHead/intervention/CertHead-2.2.0-Evaluation-Guide.zip) contains examples, programs and reporting forms. The [archive checksum](https://mohitkumarrostock.github.io/CertHead/intervention/CertHead-2.2.0-Evaluation-Guide.zip.sha256) identifies the distributed kit. The [language-model illustration](https://mohitkumarrostock.github.io/CertHead/language-models.html) examines the influence of fees and disclosure on a separate decision.

<a id="which-question-would-you-like-to-investigate"></a>

## Scope of the evaluation

| Assessment | Materials | Evidence |
| --- | --- | --- |
| Privacy and risk | [Worksheet without answers](worksheet.md) | A derivation for a rule that selects at most one of five requests |
| Software reproducibility | [Study program](run_study.py) | Agreement or disagreement with the expected results in three synthetic cases and three tests with altered inputs |
| Suitability for a service | [Cost comparison](cost.html) and [study plan](field-plan.md) | Sensitivity to prices and measurements required for a local comparison |

**Independent derivation.** The reviewer starts with the worksheet and records the date, method, prior knowledge of the results, assumptions and conclusions before consulting the solution, programs, interactive comparison or worked examples. A reviewer who already knows a result can check the calculation. An independent derivation of that result requires a reviewer without prior knowledge of it.

<a id="software-reproduction"></a>

<a id="how-to-repeat-the-software-checks"></a>

## Reproduction of the software tests

The commands assume that `python` starts Python 3.10 or later in a new virtual environment and that the current directory contains the extracted kit. The kit excludes benchmark files and the Python package itself.

The first command downloads a Python installation file, called a **wheel**, from PyPI and checks it against the version and SHA-256 checksum in `requirements.txt`. The [release checksums](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/release/2.2.0/SHA256SUMS) identify the published wheel. Only this installation step requires network access. The second command runs the tests locally and sends no report.

~~~sh
python -I -m pip install --only-binary=:all: --no-deps --require-hashes -r requirements.txt
python -I run_study.py
~~~

**Offline installation.** If the [published wheel](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) is available in a `wheels` folder inside the extracted directory, the following command replaces the installation command above. The command that runs the tests remains unchanged.

~~~sh
python -I -m pip install --no-index --find-links wheels --only-binary=:all: --no-deps --require-hashes -r requirements.txt
~~~

<a id="what-do-the-seven-checks-mean"></a>

### Interpretation of the seven checks

The JSON summary identifies the operating system family, Python and package versions, seven individual results and the overall outcome.

- **One installation check** confirms that Python loaded the expected distribution and version. The installation command checks the wheel’s checksum separately.

- **Three decision checks** generate records and verify them against the original evidence and the specification of what the recipient observes. Each check covers the exact minimum saving relative to the primary procedure, the privacy factor, the decision and the absence of authorization to operate a service.

- **Three controls** test whether the verifier detects a change to a reported saving, the supporting evidence or the information visible to the recipient. Each control changes one item and passes only if the verifier rejects the comparison for the expected reason. The controls require successful verification of the original comparison.

| Exit code | Meaning |
| --- | --- |
| 0 | All seven checks passed. |
| 1 | At least one discrepancy occurred. The summary identifies any blocked checks. |
| 2 | A prerequisite or check was unavailable and no discrepancy was observed. |

An installation failure or an interruption may prevent the creation of a JSON file. The [local report](report.md) provides space to document such attempts. A blocked check cannot count as a pass. Reproduction establishes agreement only for the inputs in the [published examples](https://mohitkumarrostock.github.io/CertHead/joint.html).

<a id="mathematical-comparison-and-cost-sensitivity"></a>

<a id="how-do-the-mathematical-exercise-and-cost-comparison-differ"></a>

## Mathematical derivation and sensitivity to costs

After recording an independent derivation, the reviewer can compare it with the [reference calculation](solution.md). The first command uses only the Python standard library. The second compares all six cases with the released software. The third tests two initial savings and twelve changes in charges, including cases with exactly zero savings.

~~~sh
python -I check_math.py
python -I check_math.py --compare
python -I check_cost.py
~~~

The mathematical exercise assumes that the second source responds on time and that every available answer is correct. The software examples allow delays and errors, which can change what a recipient learns. The [mathematical specification](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) defines the treatment of observations and timing.

### Illustration with language-model judgments

The file `cost.html` runs offline in a browser. The language-model example uses 2,147 judgments by a quantized DeBERTa-v3-small classifier on the Stanford Natural Language Inference validation set. Each judgment states whether a passage implies a statement. The [source record](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/ATTRIBUTION.txt) describes the model and the binary decision rule.

When fewer than half of the distinct words in the statement appeared in the passage, the model made 60 errors in 1,127 cases. In the other group, it made 61 errors in 1,020 cases. The assessment takes these two fractions as fixed inputs and makes the following assumptions about the service.

- Each site lacks evidence with probability 3/25. In each group both sites lack evidence together with probability at most 1/50.

- For either site in each group, the probability of both an error and missing evidence differs from the product of their separate probabilities by at most 1/4,000. This is the bound on absolute covariance.

- Across both groups combined, at most 5% of requests to the second source may be late.

The illustration uses aggregate counts and requires neither individual judgments nor a running language model. At the original prices the minimum expected saving is about 8.461 times the cost of a failure per million eligible requests. The [study plan](field-plan.md) explains how a buyer can compare this amount with local costs, including any additional fixed charge. The calculation establishes no financial return for a working service.


<a id="how-to-report-and-cite-an-evaluation"></a>

## Reporting and attribution

The [local report](report.md) distinguishes unsuccessful, incomplete and successful attempts. A [public summary](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) is optional. Suspected errors in certification, unauthorized activity or disclosure require the [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy). Authorization to operate a service remains a separate decision.

CertHead 2.2.0 · Mohit Kumar, 2026. The [citation guide](https://mohitkumarrostock.github.io/CertHead/citation.html) distinguishes the software from the original research by Mohit Kumar and Somayeh Kargaran. The illustration uses aggregate results for the [Stanford Natural Language Inference corpus](https://aclanthology.org/D15-1075/) by Bowman, Angeli, Potts and Manning (2015). The benchmark and model files remain separate.

This evaluation kit is an accompanying resource. Original code is available under the [Apache License 2.0](LICENSE) and original documentation under [CC BY 4.0](CC-BY-4.0.txt). The software distribution carries its own [notices](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/THIRD_PARTY.md).
