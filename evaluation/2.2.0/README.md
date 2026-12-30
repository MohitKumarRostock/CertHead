# CertHead 2.2.0 · Evaluation of private intervention

A service can seek help when an answer is missing. An assessment must establish whether the rule reduces failures at an acceptable cost and what the request for help reveals. This kit supports three distinct evaluations. Each has its own evidence requirements.

| Aim | Starting material | Evidence obtained |
| --- | --- | --- |
| Derive the result independently | [Worksheet](worksheet.md) | A dated mathematical argument about a specified five-position rule |
| Reproduce the published software decisions | [Study program](run_study.py) | Local results for three synthetic cases and three controls |
| Assess a proposed service comparison | [Cost illustration](cost.html) and [study plan](field-plan.md) | A sensitivity calculation and a proposal for a comparison under local conditions |

**Independent review.** The worksheet contains no reference answers. A reviewer who intends to derive the results independently should record the method, prior exposure, assumptions and conclusions before opening the solution, programs, interactive illustration or worked examples. An evaluator who has already seen a result can report reproduction or verification of that result. A separate reviewer can still attempt an independent derivation.

## Software reproduction

The kit requires Python 3.10 or later for software reproduction. The commands assume a new virtual environment with its Python interpreter available as `python` and this directory as the working directory. A separate environment preserves existing installations. The kit contains no wheel or benchmark files.

The [release checksums](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/release/2.2.0/SHA256SUMS) identify the public Python wheel. The requirement file pins its version and SHA-256 digest. Installation from PyPI requires a network connection. The actual checks run locally without a network connection or submission.

~~~sh
python -I -m pip install --only-binary=:all: --no-deps --require-hashes -r requirements.txt
python -I run_study.py
~~~

For an offline installation, a directory named `wheels` inside the extraction must contain the [public wheel](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0). The command below replaces the installation command above.

~~~sh
python -I -m pip install --no-index --find-links wheels --only-binary=:all: --no-deps --require-hashes -r requirements.txt
~~~

The program prints a JSON summary with the operating system family, Python and package versions, seven check results and an overall result. The installation check confirms the distribution and imported version. The installation command checks the wheel digest. Three tests issue records and verify them against the original evidence and observation agreement. The checks include the exact minimum saving against the primary procedure, the privacy factor, the decision and the absence of operating permission.

Three controls change one element at a time. They alter a reported margin, substitute a different case or change the observation agreement. A control passes only if the verifier rejects the comparison for the expected reason. A failure of the baseline prevents the controls from running.

| Exit code | Meaning |
| --- | --- |
| 0 | All seven checks passed. |
| 1 | At least one discrepancy occurred. The summary identifies any blocked checks. |
| 2 | A prerequisite or check was unavailable and no discrepancy was observed. |

A failed installation or interrupted run may produce no JSON. The [report](report.md) accommodates such attempts. A blocked test supplies no evidence of a pass. The [joint assessment guide](https://mohitkumarrostock.github.io/CertHead/joint.html) explains the published examples. A successful reproduction establishes agreement on those inputs only.

## Mathematical comparison and cost sensitivity

After recording a derivation, the reviewer can compare it with the [reference calculation](solution.md). The first command uses standard Python alone. The second also compares the six cases with the released implementation. The third checks two published margins and twelve changes to charges, including equality at the cost boundary.

~~~sh
python -I check_math.py
python -I check_math.py --compare
python -I check_cost.py
~~~

The mathematical exercise assumes correct answers whenever present and timely calls. The published software examples allow late calls and incorrect answers. Their privacy conclusions can therefore differ. The [mathematical specification](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) defines the observation and timing models.

Opening `cost.html` in a recent browser displays the cost illustration offline. The language-model calculation uses two published group error counts, 60 of 1,127 and 61 of 1,020, as fixed inputs. The probability of missing evidence is 3/25 at either site. In each group the probability that both sites lack evidence is at most 1/50 and the magnitude of each error–absence covariance is at most 1/4,000. At most 5% of calls may be late in aggregate. The calculation uses no individual judgments. It neither runs a language model nor estimates financial returns.

## Reporting and attribution

The [local report](report.md) separates unsuccessful, incomplete and successful results. A [public summary](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) is optional. Suspected incorrect certification, unauthorized activity or disclosure requires the [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy). No report or study grants operating permission.

CertHead 2.2.0 · Mohit Kumar, 2026. The [citation guide](https://mohitkumarrostock.github.io/CertHead/citation.html) distinguishes the software from the original research by Mohit Kumar and Somayeh Kargaran. The illustration uses aggregate results for the [Stanford Natural Language Inference corpus](https://aclanthology.org/D15-1075/) by Bowman, Angeli, Potts and Manning (2015). The benchmark and model files remain separate.

This evaluation kit is an accompanying resource. Original code is available under the [Apache License 2.0](LICENSE) and original documentation under [CC BY 4.0](CC-BY-4.0.txt). The software distribution carries its own [notices](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/THIRD_PARTY.md).
