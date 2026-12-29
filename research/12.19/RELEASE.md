# CertHead Research 12.19 · Joint privacy and risk certification for trustworthy AI

**Public evaluation in Phase 12.20 · Research candidate 0.1.0rc2**

[Review protocol](https://mohitkumarrostock.github.io/CertHead/research-evaluation.html) · [Manuscript](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19.pdf) · [Interactive evidence](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-Explorer.html) · [Offline research kit](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19-RC2.zip) · [Source and checksums](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.19)

  
Stable software remains CertHead v2.1.0.

CertHead examines whether a decision rule can meet a privacy requirement and a risk limit under explicit assumptions about what is observed. The research interface links private prediction, finite intervention review and verification of the resulting evidence.

## What the calculation establishes

In the finite intervention study, five independent draws form a batch. A private instruction selects at most one position. The assessment requires strict limits on overall and uncalled error and positive savings relative to each procedure used alone. A preliminary test can exclude every permitted eligibility map under a specified allowance for changes to reference answers. All other cases require the full assessment.

On 120 artificial tables the preliminary test excluded 79. Exact optimization confirmed every exclusion. Of the remaining 41 tables, 35 were feasible and six were infeasible. These results concern the specified family of rules. The experiment does not estimate the prevalence of feasible decisions in an operating service.

## Illustration with language models

The illustration uses two quantized FLAN-T5 models to rank three fixed responses. On 15 artificial assessment cases the two models were both wrong on five in one presentation and four in the other. Both counts alone rule out the proposed error limit. With the fitted head and rule fixed, the probability factor of four covers the five randomized messages and their subsequent instruction for one change of assigned bit. It excludes prompts, returned text, model fitting and logs.

## Reproduction

The complete file `CertHead-Phase-12.19-RC2.zip` contains the three locked wheels, research source, tests, paper, explorer and reviewer materials. Extract the archive and start in its top-level directory with Python 3.12 or 3.13.

```sh
python -ISB check.py --quick
python -ISB run.py pipeline
python -ISB check.py
```

The offline commands replay stored scores. The language guide documents fresh local inference using six separately obtained files. The unified wheel and source archive are also supplied for inspection. The full kit is the entry point for a self-contained installation.

## Evidence and limitations

Internal qualification includes two Python versions on one Linux x86-64 host, upgrades from the earlier candidate, rollback and comparisons of complete verification receipts. The candidate has no independent technical evaluation or service validation. It authorizes no operation. A reviewer can register an original artificial case before running the software using `evaluation/README.md` in the kit.

The candidate has its own citation record. The [original scientific contribution](https://arxiv.org/abs/2612.36569v1) and [stable software](https://doi.org/10.5281/zenodo.25585259) have separate identities. Project code is supplied under Apache License 2.0. Original documentation and teaching materials use CC BY 4.0. Component notices apply.
