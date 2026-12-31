<a id="how-to-cite-certhead-and-reuse-its-materials"></a>

# Citation and reuse

The [CertHead framework](foundations.md) draws on three papers about prediction and subsequent research on decisions under incomplete evidence. The appropriate citation depends on the result being used. A reproducible calculation also identifies the software version, inputs and assumptions.

<a id="credit-the-scientific-work"></a>

<a id="scientific-foundations"></a>

<a id="original-paper-on-private-prediction"></a>

## Scientific foundations of prediction

The three papers by Mohit Kumar and Somayeh Kargaran address different aspects of prediction.

**Risk of a class of predictors.** [*A Hierarchy of Risk Certificates for Representation-Based Prediction*](https://arxiv.org/abs/2611.33333v1) (2026), [arXiv:2611.33333v1](https://doi.org/10.48550/arXiv.2611.33333). The authors bound the least attainable squared error when the decoder can change only at a specified rate as its input changes. The fitted predictor may have higher error.

**Information retained by a summary.** [*Optimal Private Learning and Prediction from Representations*](https://arxiv.org/abs/2612.17990v1) (2026), [arXiv:2612.17990v1](https://doi.org/10.48550/arXiv.2612.17990). This study characterizes when a summary preserves the minimum prediction risk at a fixed local privacy budget.

**Selection from protected records.** [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1) (2026), [arXiv:2612.36569v1](https://doi.org/10.48550/arXiv.2612.36569). This study derives a private selection procedure and bounds the improvement still possible within a specified family.

The [task adaptation research repository](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc) records the experiments in the paper. The [guide to the theory](foundations.md) explains when the paper’s risk bounds apply and what the software can establish for a fixed set of test cases.

<a id="credit-the-software"></a>

<a id="which-version-produced-the-result"></a>

## Software versions

**Mohit Kumar (2026).** *CertHead: Joint privacy and risk certification for trustworthy AI systems* (Version 2.2.0) [Computer software]. [Software distribution](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.2.0) · [Python package](https://pypi.org/project/certhead-ai/2.2.0/).

For an intervention study, the [assessment edition and checksum](evaluate.md#reproducibility-of-the-software-decisions) distinguish the input files and reference results from the earlier guides. The [intervention register](intervention-results.md) identifies which calculations each edition covers.

For a [joint assessment](joint.md), readers need the exact installation file, the case file describing the available evidence and the agreement specifying what the recipient could observe. The decision record and the result of verification show what the software concluded and whether the calculation could be repeated.

**Mohit Kumar (2026).** *CertHead: Private prediction and risk certificates for fixed encoders* (Version 2.1.0) [Computer software]. Zenodo. [https://doi.org/10.5281/zenodo.25585259](https://doi.org/10.5281/zenodo.25585259).

The digital object identifier (DOI) above is specific to [CertHead 2.1.0](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0). It refers to the [Zenodo archive](https://zenodo.org/records/25585259) of the code and evidence published on 23 December 2026. Version 2.2.0 requires its own citation.

For the project as a whole, the [all-versions DOI](https://doi.org/10.5281/zenodo.25585258) leads to the most recent version on Zenodo.

The repository provides [machine-readable citation metadata](https://github.com/MohitKumarRostock/CertHead/blob/main/CITATION.cff) and [BibTeX entries for the software, research papers and intervention studies](https://github.com/MohitKumarRostock/CertHead/blob/main/CITATION.bib).

<a id="joint-privacy-and-risk-certification"></a>

<a id="research-on-when-to-ask-for-help"></a>

## Intervention under incomplete evidence

**Release method.** The [intervention specification in CertHead 2.2.0](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md) describes the evidence, observations, charges and checks used by the released verifier. A result computed with this version identifies the release and specification. The research reports below document earlier analyses and separate software candidates.

The [language-model illustration](language-models.md) combines recorded classification errors with assumptions about a service. A reproducible account identifies the source of the judgments, the decision rule and the software used for the assessment.

**Data and model.** Bowman, Angeli, Potts and Manning (2015) introduced the [Stanford Natural Language Inference corpus](https://aclanthology.org/D15-1075/). The study used 2,147 cases from its validation set. The [quantized DeBERTa-v3-small classifier](https://huggingface.co/Xenova/nli-deberta-v3-small/tree/6bc2a55c7c0f7e2bc68de60bb248e523e2612abb) produced the scores for the binary entailment rule N0. The [research archive](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/ATTRIBUTION.txt) documents the model revision, the threshold, the groups defined by word overlap and the procedure for reconstructing the error counts. Its `access` table gives the number of judgments and errors for each group.

**Intervention assessment.** The [language-model evaluation](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/check_language.py) uses those counts as inputs to CertHead v2.2.0. The [fee comparison](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/check_cost.py) and [purchasing calculation](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/check_commercial.py) have separate checks. The assumptions about missing records, delays and prices belong to the service example. Repeating this calculation checks the conclusion drawn from the counts. Recomputing the model scores requires the separate data and model files identified in the research archive.

**CertHead project (2026).** [*Qualification of joint privacy and risk assessments under incomplete evidence*](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26.pdf). Phase 12.26. [Joint certification for decision services](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25.pdf) · [Research software 0.1.0rc3](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.26) · [Citation metadata](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.26/CITATION.cff)

**CertHead project (2026).** [*Joint privacy and risk certification for trustworthy AI. Necessary conditions for private intervention and verification of a consolidated research implementation*](https://mohitkumarrostock.github.io/CertHead/research/12.19/CertHead-Phase-12.19.pdf). [Research software 0.1.0rc2](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.19) · [Citation metadata](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.19/CITATION.cff)

The Phase 12.26 study evaluates a particular rule for consulting a second source when evidence is incomplete. The Phase 12.19 study examines whether any permitted rule can meet the requirements when both sources make some of the same errors. The [release guide](releases.md) identifies the inputs and software for each study.

<a id="research-on-errors-in-reference-answers"></a>

### Uncertainty in reference answers

**CertHead project (2026).** [*Joint Privacy and Risk Certification for Trustworthy AI*](https://mohitkumarrostock.github.io/CertHead/research/12.5/). [Research Release 12.5, 29 December 2026](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5-r1). [Research kit](https://github.com/MohitKumarRostock/CertHead/tree/main/research/12.5) · [BibTeX](https://github.com/MohitKumarRostock/CertHead/blob/main/research/12.5/CITATION.bib) · [Original 12.5 release](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.5)

The report gives exact limits on risk when some of the answers used to judge the service may be wrong. It also describes how to test a service whose behavior is fixed before the assessment.

## Research on language-model services

**CertHead (2026).** [*Joint Privacy and Risk Certificates for Trustworthy Language-Model Services*](https://mohitkumarrostock.github.io/CertHead/language-services/). CertHead research series, Phase 12.0. [Project report](https://mohitkumarrostock.github.io/CertHead/language-services/CertHead-Phase-12.0.pdf) · [Research record](https://github.com/MohitKumarRostock/CertHead/releases/tag/research-12.0) · [BibTeX](https://github.com/MohitKumarRostock/CertHead/blob/main/research/language-services/CITATION.bib)

A report of this study should identify the service, the types of requests and their frequencies, the evidence required in each answer and the assessment decision. The report limits what a request for human review reveals. Sending the answer itself would require a separate privacy analysis.

<a id="describe-a-result-precisely"></a>

<a id="evidence-needed-to-reproduce-a-result"></a>

<a id="what-details-let-another-team-reproduce-a-result"></a>

## Information required to reproduce a result

A reader should be able to tell what the model predicted, which data the conclusion covers and why a repeated assessment might give a different result.

- The task description identifies the feature extractor held fixed during training, the range of possible answers, the decision rule and the model used for comparison.
- The privacy statement specifies what can change in the input, what the recipient observes and how much disclosure the rule allows.
- The evaluation record gives the planned and actual sample sizes. It identifies the records covered by each bound and whether uncertainty comes from sampling, random noise or both. It distinguishes measured conditions from simulated ones.
- The sources include the software version, the identifier of the supporting evidence and citations for the data, software and research.

The following example describes a result from the wind study.

> We used CertHead 2.1.0 to check five decisions about model selection in the v2.0 wind study. The study used ENGIE turbine measurements distributed by OpenOA. It simulated delays in receiving measured power values. The model selected in each period met all nine requirements. With the evaluation sets held fixed, the probability that all seven performance bounds hold together is at least 96%. This probability concerns the random noise added to protect individual records.

<a id="licensing"></a>

## Reuse of code, documentation and data

The [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) covers the original code. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) covers the original documentation. Reuse of the documentation requires credit to Mohit Kumar, the version and a description of any changes. The distributed license texts, `NOTICE` and `THIRD_PARTY.md` specify the sources and exclusions.

The simulation uses [ENGIE La Haute Borne records archived by OpenOA](https://github.com/NatLabRockies/OpenOA/blob/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip). The [account of the data sources](https://github.com/MohitKumarRostock/CertHead/blob/main/THIRD_PARTY.md) explains how the project processed the data and records the [published attribution to the Etalab Open Licence 2.0](https://file.techscience.com/files/onlinefirst/2026/12.9/TSP_CMES_94789/TSP_CMES_94789.pdf#page=32). The archive contains no licence file. The project could not verify the original ENGIE grant directly.

The distribution omits raw wind measurements, the trained parameters of third-party encoders and the image datasets used in other experiments. The paper has its own authorship and publication terms.
