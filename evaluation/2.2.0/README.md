<a id="certhead-220-evaluation-of-private-intervention"></a>

# When should an AI service ask for help?

**CertHead · Joint privacy and risk certification for trustworthy AI**

A second source may supply a missing answer. The request for help may itself reveal that the first source lacks information. CertHead 2.2.0 tests whether the same rule can limit disclosure, control failures and cost less than either source used alone.

The [evaluation kit](https://mohitkumarrostock.github.io/CertHead/intervention/CertHead-2.2.0-Evaluation.zip) includes the examples, checks and reporting forms. The [archive checksum](https://mohitkumarrostock.github.io/CertHead/intervention/CertHead-2.2.0-Evaluation.zip.sha256) identifies the tested files. The [language-model example](https://mohitkumarrostock.github.io/CertHead/language-models.html) illustrates a separate assessment of fees and disclosure.

## Which question would you like to investigate?

| Question | Starting point | What the result can show |
| --- | --- | --- |
| What can the recipient learn from a call? | [Worksheet without answers](worksheet.md) | A mathematical argument about a rule that can select one of five requests |
| Can I reproduce the reported decisions? | [Study program](run_study.py) | Whether three synthetic cases and three deliberate changes give the expected results |
| Would a second source be useful in my service? | [Cost comparison](cost.html) and [study plan](field-plan.md) | How prices affect the decision and what a local comparison would need to measure |

**For an independent derivation**, the reviewer starts with the worksheet and records the date, method, prior exposure, assumptions and conclusions before consulting the solution, programs, interactive comparison or worked examples. Someone who already knows a result can check its calculation. Another reviewer can still attempt an independent derivation.

<a id="software-reproduction"></a>

## How to repeat the software checks

The commands run in this directory with Python 3.10 or later. They assume that `python` starts the interpreter in a new virtual environment. This keeps the example separate from existing installations. The kit omits benchmark files and the Python package itself.

The first command downloads the package file, called a **wheel**, from PyPI. It checks the version and SHA-256 checksum specified in `requirements.txt` against the downloaded file. The [release checksums](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/release/2.2.0/SHA256SUMS) identify the published wheel. Only installation needs network access. The second command runs the checks locally and sends no report.

~~~sh
python -I -m pip install --only-binary=:all: --no-deps --require-hashes -r requirements.txt
python -I run_study.py
~~~

**Offline installation.** The [public wheel](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) must be in a folder named `wheels` inside the extracted directory. The following command replaces the first command above. The second command remains the same.

~~~sh
python -I -m pip install --no-index --find-links wheels --only-binary=:all: --no-deps --require-hashes -r requirements.txt
~~~

### What do the seven checks mean?

The JSON summary identifies the operating system family, Python and package versions, seven individual results and the overall outcome.

- **One installation check** confirms that Python loaded the expected distribution and version. The installation command checks the wheel’s checksum separately.

- **Three decision checks** create records and verify them against the original evidence and the agreement about what the recipient sees. Each check covers the exact minimum saving relative to the primary procedure, the privacy factor, the decision and the absence of permission to operate a service.

- **Three controls** change one item at a time. They alter a reported saving, substitute different evidence or change what the recipient can observe. A control passes only when the verifier rejects the comparison for the expected reason. The controls cannot run if the original comparison fails.

| Exit code | Meaning |
| --- | --- |
| 0 | All seven checks passed. |
| 1 | At least one discrepancy occurred. The summary identifies any blocked checks. |
| 2 | A prerequisite or check was unavailable and no discrepancy was observed. |

A failed installation or interrupted run may leave no JSON file. The [local report](report.md) accommodates these attempts. A blocked check cannot count as a pass. Reproduction establishes agreement only for the inputs in the [published examples](https://mohitkumarrostock.github.io/CertHead/joint.html).

<a id="mathematical-comparison-and-cost-sensitivity"></a>

## How do the mathematical exercise and cost comparison differ?

Once the independent derivation is recorded, the [reference calculation](solution.md) provides a comparison. The first command uses only standard Python. The second checks all six cases against the released software. The third checks two initial savings and twelve changes in charges, including cases where the saving is exactly zero.

~~~sh
python -I check_math.py
python -I check_math.py --compare
python -I check_cost.py
~~~

The exercise assumes timely calls and correct answers whenever available. The software examples allow delays and errors. These different assumptions can change what an observation reveals. The [mathematical specification](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) defines how the model treats observations and timing.

### Illustration with language-model judgments

The file `cost.html` opens offline in a recent browser. The calculation takes two reported error counts as fixed inputs, 60 of 1,127 judgments in one group and 61 of 1,020 in the other. It uses the following assumptions.

- Each site lacks evidence with probability 3/25. In each group both sites lack evidence together with probability at most 1/50.

- For either site in each group, the probability of both an error and missing evidence differs from the product of their separate probabilities by at most 1/4,000. This is the bound on absolute covariance.

- At most 5% of calls may be late across the groups combined.

The illustration uses aggregate counts. It requires no individual judgments and runs no language model. The cost comparison cannot estimate financial return without local evidence.

<a id="reporting-and-attribution"></a>

## How to report and cite an evaluation

The [local report](report.md) separates unsuccessful, incomplete and successful results. A [public summary](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) is optional. Suspected incorrect certification, unauthorized activity or disclosure requires the [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy). No report or study grants operating permission.

CertHead 2.2.0 · Mohit Kumar, 2026. The [citation guide](https://mohitkumarrostock.github.io/CertHead/citation.html) distinguishes the software from the original research by Mohit Kumar and Somayeh Kargaran. The illustration uses aggregate results for the [Stanford Natural Language Inference corpus](https://aclanthology.org/D15-1075/) by Bowman, Angeli, Potts and Manning (2015). The benchmark and model files remain separate.

This evaluation kit is an accompanying resource. Original code is available under the [Apache License 2.0](LICENSE) and original documentation under [CC BY 4.0](CC-BY-4.0.txt). The software distribution carries its own [notices](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/THIRD_PARTY.md).
