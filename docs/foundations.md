# Scientific foundations

[**Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework**](https://arxiv.org/abs/2612.36569v1) by Mohit Kumar and Somayeh Kargaran asks how well a task-specific rule can predict from a fixed representation when the release must protect its input.

The encoder stays fixed. A small head chooses how to compress its features into an index, randomize that index and decode the result. Randomization protects the input and changes the prediction risk. Central differential privacy separately protects the records used to select and assess the rule.

CertHead v2.1.0 implements parts of that theory and adds a scheduled workflow for [nine checks](certificates.md), monitoring and recertification. The distinction matters when interpreting an experiment. A theorem about independent samples and a check on a completed cohort answer different questions.

## From a theorem to a service decision

| Layer | What to examine | Where the claim ends |
|---|---|---|
| Scientific framework | Private selection, randomized decoding and risk assessment under the stated sampling design | Each theorem depends on its hypotheses. |
| CertHead v2.1.0 | The same fixed head must meet [nine requirements](certificates.md) on the assessed cohort. | A later request still needs current authorization. |
| [Experimental assurance](assurance.md) | Group support, review bursts, encoder consistency, suspension and identity linkage | The project tested these controls separately. They add no theorem or certificate to the released package. |

## Choose the claim first

| Question | Entry point | Evidence needed |
|---|---|---|
| How well does the fitted predictor perform under a common sampling law? | `fit_and_certify` | Independent training and assessment samples, each drawn independently and identically from that law. The head is fixed before assessment. |
| Could further training improve a predictor enough on a fixed binary pool? | `fit_pool` | A public predictor, a predefined gain and a uniform assessment subset sampled without replacement. Access to the reserve depends on the decision. |
| Does one head meet all nine requirements on a labeled batch? | `Task` and `Renewal` | A fixed public design, disjoint rosters and one assessment release with differential privacy per scheduled cohort. Evidence covers those cohorts. |

A chronological split can separate identities without establishing independent sampling or a common distribution. Use the third interpretation for the delayed-label wind trial. Its evidence cannot establish accuracy for the next month.

## The prediction being assessed

A local device encodes a record, finds the corresponding leaf and looks up its assigned index. It randomizes that index once and sends the resulting symbol. A public decoder maps the symbol to a score. In the nine-check workflow the same score determines whether to request review.

For a normalized target *y*, let *μ* and *ν* be the conditional means of the randomized score and its square, respectively, at the assigned index. The expected squared loss of that record is

**y² − 2μy + ν.**

Using the squared error of *μ* alone would omit the variance *ν − μ²*. For example, if a true target of 1 receives a score of 1 with probability 0.8 and 0 otherwise, the expected loss is 0.20. Squaring the error of the average score would give only 0.04. This example illustrates the loss definition independently of any particular privacy budget.

The identity also explains why aggregated statistics suffice. For a given decoder and assignment, only the constant and linear terms vary across candidates. The target-square term is shared. CertHead can evaluate many candidate losses from one release without sending another message about a new input.

## Trace a result to its implementation

Section and theorem numbers refer to [Kumar and Kargaran, version 1](https://arxiv.org/abs/2612.36569v1). Module names are relative to `src/certhead/`.

| Relationship | Scientific result | Implementation and limits |
|---|---|---|
| Direct | §2, randomized decoding and squared risk | `optimizer.moments` and `privacy.randomize` implement the response law using the registered ratio. |
| Specialized | §3, Propositions 3.1 and 3.2 | `statistics.release` and `statistics.solve` use scaled sums and exact pruning on the supported public tree and finite decoder catalog. |
| Specialized | §4, Theorem 4.1 and Proposition 4.2 | `population.replay` and `bounds.grid_allowance` distinguish selection error from decoder approximation. A larger comparison class needs the required catalog and separate assumptions about the representation. |
| Specialized | §5, Theorems 5.1 and 5.2 and Proposition 5.3 | `population` and `comparison` combine independent assessment, gain bounds and fixed-role accounting. The built-in population comparison uses a one-leaf baseline. |
| Specialized | §6, Theorem 6.1 | `pool.fit_pool` and `paired.paired_rules` compare policies for deciding whether to open the training reserve. The fixed binary pool and sampling design matter. |
| Specialized | §7 and Appendix F, numerical error | `statistics`, `privacy` and `bounds` implement integer releases and outward error allowances. The industrial profile uses its own scaling and interval calibration. |

## What the industrial workflow adds

The SDK screens for a possible **relative** improvement on a fixed screening cohort. A pass permits fitting. The eventual head still needs a separate assessment. The best member of the screening family need not satisfy the operational constraints.

The pilot fixes two to four intervals of one encoder feature. `operations_math.fit_candidates` fits a decoder for each assignment that uses every output symbol. It combines public reference statistics with the noisy fitting table. Only the highest output level triggers review. This restricted search differs from the general tree-pruning algorithm.

The nine-check procedure freezes the candidate **list** before assessment and may select a head after observing the assessment release. The justification is a simultaneous region for the entire table. Applying a theorem for one independently chosen predictor to that selected head would miss the selection step.

The [nine certificates](certificates.md), paired operating costs, workload limit, authorization expiry and delayed-label replay are software extensions. Cite the software version for these features and describe the actual study design when reporting results.

## Scientific citation

Mohit Kumar and Somayeh Kargaran (2026). [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). arXiv:2612.36569v1. [Preprint DOI](https://doi.org/10.48550/arXiv.2612.36569).

The [authors’ reference implementation](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc) preserves the software and numerical artifacts cited by the paper. The preprint DOI identifies the scientific work. Use the specific CertHead release identifier separately for software reproducibility.
