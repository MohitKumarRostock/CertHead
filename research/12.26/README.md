# Joint privacy and risk certification for decision services

**CertHead unified research software 0.1.0rc3 · Phase 12.25 software and Phase 12.26 qualification**

This candidate connects private prediction with a decision to seek assistance. It evaluates a specified observation, prediction loss, two failure limits, call capacity and savings relative to both procedures used alone. It accepts public counts, distinguishes incomplete evidence from a demonstrated violation and provides reports that can be recomputed.

[Technical study](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26.pdf) · [Demonstration](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-Demonstration.html) · [Review materials](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/research/12.26/CertHead-Phase-12.26-Review.zip)

[Research software and supporting files](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.26) · [Independent evaluation](https://github.com/MohitKumarRostock/CertHead/blob/main/docs/integrated-evaluation.md) · [File checksums](https://raw.githubusercontent.com/MohitKumarRostock/CertHead/main/research/12.26/SHA256SUMS.txt)

## Scientific findings

In an illustration, two sites apply the same language model to judge whether a statement is supported by a passage. Failure includes a missing supporting record. Each site lacks the record with probability 0.12. The joint probability is at most 0.02. At most 5% of call mass can be late. The worst expected failure probability decreased from 0.171183 to 0.164097 on 2,147 SNLI cases. The same procedure failed on a separate set of 1,000 SciTail cases. Availability, delay and charges are assumed. The calculation establishes no commercial return.

A separate implementation reproduced the original margin and call-rate bounds on 95 inputs in a project qualification exercise. Eight artificial cases remain separate for prior predictions. In a restricted sample model, an unresolved decision can occur even though no completion meets every requirement. The accompanying methods archive contains an exact supplementary test for that question. The original candidate and its reports remain unchanged.

The privacy comparison concerns randomized messages and the instruction from one fixed rule. It excludes text, complete answers, fitting, timing, logs and repeated use. The study provides internal computational evidence. Independent replication, service validation and deployment approval remain open.

## Reproduction

For a prospective evaluation, start with the reviewer archive and deposit predictions before opening the worked results. For open reproduction, compare the Phase 12.25 RC3 ZIP with its trusted SHA-256 identity `db73bb4091f3d6dfc5dbb99ff99d3d16e906e48ee54ab6d4eca1298a595c63f6`. Extract the kit and run the following inside it with CPython 3.12 or 3.13.

```sh
python -ISB run.py demo access --summary
python -ISB run.py demo science --summary
python -ISB run.py demo limited --summary
python -ISB check.py --full
```

The complete ZIP includes all three wheels needed for offline work. Use a fresh environment for an installation. The aggregate export flag applies to the 15 registered service studies. The custom example is already an aggregate. Fresh inference requires separately obtained models and source files. The wheel and source archive are included for technical review.

The stable package remains [certhead-ai v2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). The [preceding research candidate](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.19-rc2) remains available for comparison.
