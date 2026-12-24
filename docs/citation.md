# Citation and reuse

## Credit the software

**Mohit Kumar (2026).** *CertHead: Private prediction and risk certificates for fixed encoders* (Version 2.1.0) [Computer software]. Zenodo. [https://doi.org/10.5281/zenodo.25585259](https://doi.org/10.5281/zenodo.25585259).

Use the version DOI above for results obtained with [CertHead 2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). The [Zenodo archive](https://zenodo.org/records/25585259) preserves the source and evidence from the 23 December 2026 release. The [all-versions DOI](https://doi.org/10.5281/zenodo.25585258) points to the latest archived version and is suitable for referring to the project as a whole.

The repository provides [machine-readable citation metadata](https://github.com/MohitKumarRostock/CertHead/blob/main/CITATION.cff) and [BibTeX entries for the software and paper](https://github.com/MohitKumarRostock/CertHead/blob/main/CITATION.bib). The original release files predate the software DOI.

## Credit the scientific work

**Mohit Kumar and Somayeh Kargaran (2026).** [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). arXiv:2612.36569v1. [Preprint DOI](https://doi.org/10.48550/arXiv.2612.36569).

The [scientific repository](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc) records the experiments referenced in the paper. The [scientific map](foundations.md) distinguishes the paper's results from specialized implementations and later extensions.

## Describe a result precisely

When reporting your own study, give the software version, decision rule, encoder identity, task, comparator, clipping interval, privacy unit, budget, registered cohort sizes, coverage and evidence identifier. State which records the guarantee covers and identify any simulated conditions. Cite the dataset provider as well as the framework.

For example, a description of the included demonstration could read as follows.

> We used CertHead 2.1.0 to verify the recorded v2.0 wind study. The selected head met the nine registered requirements in each of five fixed cohorts. The study used ENGIE turbine measurements distributed by OpenOA and simulated delayed labels. Its statistical coverage concerns the noise added for differential privacy on the observed cohorts.

## Licensing

The original code is offered under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0). The original documentation is offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribute the documentation to Mohit Kumar, identify the version and indicate changes. See the distributed license texts, NOTICE and THIRD_PARTY.md for source attribution and exclusions.

No raw wind measurements, third-party encoder weights or earlier image benchmark bundles are distributed. The paper has its own authorship and publication terms.
