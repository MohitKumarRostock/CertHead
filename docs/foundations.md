---
title: Mathematical foundations of joint privacy and risk certification
description: How CertHead bounds the improvement attainable through private prediction and assesses the privacy, reliability and cost of consulting a second source.
---

<a id="scientific-foundations"></a>
<a id="how-privacy-affects-prediction-and-action"></a>
<a id="privacy-and-risk-in-a-single-decision"></a>

# Mathematical foundations of joint privacy and risk certification

A model can miss an accuracy target even when it performs nearly as well as any model allowed to use the same features. When further training requires access to protected records, the relevant question is how much the error could decrease. An upper bound on that improvement can rule out a proposed gain before training begins.

A [language-model service](language-models.md) faces a related decision when a second site can supply missing evidence. Calling the second site is an **intervention**. It can prevent a failure, incur a charge and reveal that the first site lacks a record. The call rule is fixed. CertHead examines whether that rule meets the privacy, risk and cost requirements under every condition consistent with the evidence.

<a id="private-prediction-with-a-fixed-encoder"></a>
<a id="how-can-a-service-predict-from-a-private-input"></a>

## Prediction from a randomized message

An **encoder** converts an input into a representation *H*, such as a set of features derived from sensor readings. A **prediction head** uses these features to estimate a target *Y* between 0 and 1. The device assigns an index to the features and sends a randomized message *Z*. A public table, the **decoder**, maps each possible message to a score between 0 and 1.

With *k* indices and local privacy budget *ε*, **randomized response** assigns weight exp(*ε*) to the chosen index and weight 1 to each alternative. The probability of sending an index is its weight divided by the sum of the weights, exp(*ε*) + *k* − 1.

For any two inputs, the probability of each observable message under one input is at most exp(*ε*) times its probability under the other. This is **local differential privacy** for one message. For example, with two indices and *ε* = ln 4, the device sends the assigned index with probability 0.8 and the other with probability 0.2. Either message can arise from either input.

<a id="the-prediction-being-assessed"></a>
<a id="expected-squared-error-under-randomized-response"></a>
<a id="why-does-a-random-prediction-add-error"></a>
<a id="the-error-introduced-by-randomization"></a>

## Contribution of randomization to prediction error

**Risk** is the expected loss. Under squared loss, the risk of a random score *S* is E[(*Y* − *S*)²]. The expectation averages over cases and messages. For a fixed case with target *y*, averaging over messages alone gives

**E[(*y* − *S*)²] = (*y* − E[*S*])² + Var(*S*).**

Suppose the target is 1 and the decoder returns 1 with probability 0.8 and 0 with probability 0.2. The mean score of 0.8 has squared error 0.04. The expected squared error of the random score is 0.20. The difference of 0.16 is the variance of the score. The same probabilities that limit disclosure also determine this contribution to risk.

## Privacy of the study records

The records used to train and assess a head require separate protection. [Central differential privacy](privacy.md#protection-of-training-and-evaluation-records) limits what the released statistics reveal about each record. For a budget *α*, replacing one complete record changes the probability of any event in the released results by a factor of at most exp(*α*) in either direction.

Suppose training and assessment use disjoint samples fixed in advance, and each mechanism uses only its own sample and independent randomness. Replacing a record in its assigned sample affects at most one release. The joint budget is the larger of the two budgets. Further calculations based solely on these releases and public information preserve the guarantee.

## Information retained by a summary

For a known distribution, the conditional mean E[*Y* | *H*] minimizes expected squared error when disclosure is unrestricted. At any finite positive local privacy budget, an optimal private predictor can use a finite decoder table. It finds the entry nearest to this conditional mean and applies randomized response to its index. The optimal score for the resulting message *Z* is E[*Y* | *Z*].

Ghazi and colleagues established that an optimal mechanism for randomizing a bounded scalar can group values into intervals and apply randomized response to the interval index ([Theorem 15](https://arxiv.org/abs/2212.06074v3)). Kumar and Kargaran applied this result to the conditional mean and characterized the summaries that preserve optimal private risk ([Lemma 1 and Theorem 2](https://arxiv.org/abs/2612.17990)).

A **summary** is a fixed function of *H*. It preserves the optimum if and only if, for some optimal table with distinct entries, the conditional means based on *H* and on the summary select the same nearest entry with probability one. The means themselves may differ. At *ε* = 0, the message distribution is independent of the input and the constant prediction E[*Y*] is optimal.

## Selecting a prediction head from protected records

In [*Certified Private Task Adaptation for Trustworthy AI*](https://arxiv.org/abs/2612.36569v1), the encoder and a binary decision tree are fixed independently of the protected records. A **pruning** replaces selected subtrees by terminal nodes called leaves. Each leaf represents a region of the feature space and receives one index.

Within a leaf, the mean and second moment of the score are constant. Expanding the squared loss shows that the term *y*² cancels when two heads are compared on the same record. The count and sum of targets in each leaf therefore suffice for comparison. Absolute risk also requires the average of *y*², shared across all heads.

CertHead adds noise to the summaries before release. For each decoder in a finite public catalog, a dynamic program compares the cost of using each node as a leaf with that of retaining its two branches. This comparison selects a pruning and index assignments under the leaf limit. The decoder with the lowest resulting training cost minimizes the noisy objective.

### Three sources of excess risk

Each permitted combination of pruning, assignment and decoder defines a head. The selected head *f* has population risk *R*(*f*). At the same local privacy budget, *R*<sup>∗</sup> is the minimum risk in the finite family, *W*<sup>∗</sup> is the minimum over all private predictors on the permitted prunings, and *V* is the minimum using the full representation. Adding and subtracting the two intermediate optima gives

**<i>R</i>(<i>f</i>) − <i>V</i> = [<i>R</i>(<i>f</i>) − <i>R</i><sup>∗</sup>] + [<i>R</i><sup>∗</sup> − <i>W</i><sup>∗</sup>] + [<i>W</i><sup>∗</sup> − <i>V</i>].**

- **Selection.** For independent training draws and the Laplace release in the paper, Theorem 4.1 bounds the first term by 2*e* + *ξ*. Here *e* accounts for sampling error and release noise uniformly over the family. The respective failure probabilities *δ*<sub>s</sub> and *δ*<sub>z</sub> give coverage of at least 1 − *δ*<sub>s</sub> − *δ*<sub>z</sub>. Exact minimization sets the optimization allowance *ξ* to zero.
- **Decoder restriction.** For an integer *q* ≥ 1, Proposition 4.2 bounds the second term by 1/(4*q*²) on a grid of spacing 1/*q*. The catalog must include every nondecreasing grid table of each required length, including tables with repeated entries. The [required lengths](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/bounds.py#L71-L87) depend on the leaf limit and the privacy budget. At *q* = 10, rounding each optimal score changes it by at most 0.05. The squared displacement is at most 0.0025.
- **Summarization.** The last term measures the cost of replacing *H* by the best permitted pruning. A finer decoder grid cannot recover distinctions lost by every pruning.

<a id="choose-the-claim-first"></a>
<a id="which-sampling-assumptions-does-each-guarantee-require"></a>
<a id="which-cases-does-a-risk-bound-describe"></a>
<a id="the-population-a-risk-bound-describes"></a>

<a id="study-design-and-the-population-covered-by-a-guarantee"></a>

## Population and fixed-pool guarantees

In `fit_and_certify`, training and assessment records are independent draws from the same population. The head is selected independently of the assessment records and their release noise. Under Theorem 5.1, a lower bound *L* on the best risk in the family and an upper bound *U* on the fitted risk hold simultaneously at the stated confidence level.

**<i>L</i> ≤ <i>R</i><sup>∗</sup> ≤ <i>R</i>(<i>f</i>) ≤ <i>U</i>.**

The largest possible reduction in population risk is at most *U* − *L*. An optional comparison assesses the fitted head against the best one-leaf predictor in the catalog.

### Further training on a fixed pool

In `fit_pool`, the question concerns a fixed pool with binary targets. The study specifies the public predictor, comparison class, requested gain and training procedure in advance. A uniform sample drawn without replacement supplies noisy assessment counts. The remaining records form the training reserve.

A **paired comparison** bounds the risk reduction using differences in loss on the same cases. Common contributions cancel before uncertainty is taken into account. The bounds hold simultaneously for all pairs of permitted heads.

**Rule 0** uses the public predictor as its reference (Theorem 6.1). **Rule 2**, the software default, also considers a head fitted to the noisy assessment counts (Proposition 6.2). It selects the reference with the smaller upper bound on further improvement. Ties favor the public predictor. A smaller bound on further improvement need not imply a lower risk.

If the bound is strictly below the requested gain, the procedure returns the reference without reading the reserve. Otherwise it trains on the reserve. Training may still yield no improvement. The default benchmark (`finite`) covers the finite family. The broader benchmark (`summaries`) covers all private predictors on the permitted prunings and includes the decoder allowance.

### Covertype example

The second Covertype study ([Table 6](https://arxiv.org/pdf/2612.36569v1#page=41)) assessed 100,000 of 161,012 records. The broader benchmark used local budget ln 4 and allowed prunings with at most four leaves. Both upper bounds include 0.0025 for decoder rounding. The separate bound subtracts a lower bound on optimal risk from an upper bound on reference risk before adding this allowance.

| Full-pool result | Value | Conclusion |
|---|---|---|
| Bound from separate intervals | 0.03858000 | A gain of 0.01 is unresolved. |
| Paired upper bound | 0.00603608 | A gain of 0.01 is excluded. |
| Public predictor’s risk | [0.20916358, 0.24524358] | The risk target of 0.23 remains unresolved. |

Full-pool coverage was at least 95% over the partition and release noise. The prespecified rule 0 skipped training on the 61,012 reserved records. The authors had already read the public source file. The central privacy budget remained unchanged. A retrospective analysis of rule 2 gave the same decision.

<a id="what-the-industrial-workflow-adds"></a>
<a id="screening-and-model-selection-across-scheduled-evaluations"></a>
<a id="how-can-one-evaluation-compare-several-candidates"></a>
<a id="comparing-several-candidates-on-the-same-evidence"></a>

## Simultaneous bounds for model selection

The fixed-pool procedure trains when it cannot exclude the requested gain. For scheduled prediction, CertHead requires evidence of a gain of at least 5% on separate screening records before training begins. The [`Task` and `Renewal` interfaces](api.md) implement the scheduled procedure.

Let *B* denote the risk of the public reference on the screening records and *A* the minimum risk in the screening family. A relative reduction of at least 5% requires *B* > 0 and *A* ≤ 0.95*B*. CertHead therefore requires a positive lower bound on *B* and a nonnegative lower bound on 0.95*B* − *A*. An inconclusive screen leaves the training records unread.

### From screening to evaluation

For example, if the public predictor has risk 0.10, the screening family must contain a rule with risk at most 0.095. The rule that achieves this risk on the screening records may differ from the head fitted on the training records. That head must meet all nine requirements on separate evaluation records.

The scheduled procedure divides one feature into two to four fixed intervals. Each candidate assigns the intervals to two or three indices and uses every index. For each assignment, CertHead fits a decoder using public reference statistics and noisy training summaries. Only the highest score triggers review. The fitted candidates form a subset of the screening family.

The list of candidates is fixed before evaluation. The choice among them depends on the evaluation results, so the selected head may have benefited from unusually favorable noise.

CertHead constructs an interval for each released statistic and uses the same intervals for every candidate. Whenever all intervals contain the values before noise was added, the resulting bounds hold for every candidate, including the one selected.

The [scheduled calculation](certificates.md) covers one screen and up to five evaluations. With at most 18 screening statistics and 20 per evaluation, there are at most 118 statistics. For each statistic, the probability that its interval misses the true value is at most exp(−8). The probability that all intervals cover their values is therefore at least 1 − 118 exp(−8), which exceeds 96%.

With the records fixed, the probability refers to the screening and evaluation noise. The seven performance bounds cover prediction risk, excess risk, recall, the false positive rate, relative risk reduction, expected cost savings and expected review workload. The two privacy guarantees follow from the mechanisms used to release study statistics and individual predictions.

If several heads qualify at the first evaluation, CertHead selects one with the lowest upper bound on expected cost. Renewal requires the head to qualify again. [Replacement](operations.md#evidence-required-to-replace-a-model) requires a qualifying alternative to demonstrate sufficient savings in two consecutive evaluations.

<a id="from-a-theorem-to-a-service-decision"></a>
<a id="how-risk-bounds-inform-authorization-decisions"></a>
<a id="what-does-a-result-allow-a-service-to-do"></a>
<a id="from-a-risk-bound-to-permission-to-predict"></a>
<a id="scope-of-a-risk-bound-and-conditions-for-authorization"></a>

### Scope and authorization

In the [wind study](wind.md), each evaluation described measurements from a particular period. Chronological order alone gives no guarantee for the following month. A result can also remain valid for the assessed records after [permission to issue predictions](operations.md) expires. Separate [prototype studies](assurance.md) examine group performance and changes in the encoder.

<a id="joint-assessment-of-an-intervention"></a>
<a id="when-does-asking-for-help-improve-the-outcome"></a>
<a id="when-two-sources-can-fail-together"></a>

## Dependence between failures at two sources

The [language-model study](language-models.md) uses judgments recorded on 2,147 passage and statement pairs. It models a service in which two sites store the same judgment and need the passage to return it. The study treats the observed error rates as fixed. Passage availability, delivery times and charges are assumptions about the service.

A call to the second site can recover a missing passage. It cannot correct a shared judgment error. A switch can also replace an available answer with a missing one. Since a wrong or missing answer counts as a failure, the reduction in failure probability equals the probability of preventing a failure minus the probability of causing one.

Suppose each site lacks 12 out of 100 requested passages. If the same 12 are missing at both sites, the second site can recover none. If only two are missing from both, the second site holds ten of the twelve missing from the first. Preventing a failure also requires a correct judgment, selection for a call and timely delivery.

### Joint assessment of risk and cost

The [joint assessment](joint.md) fixes the call rule. The study separates requests into two groups by word overlap between passage and statement. For each group, the inputs constrain how often errors and missing passages occur separately and together. A compatible pair of group distributions qualifies only if it meets every performance requirement across the specified operating range.

The first three tests assess the squared error of the failure forecast for the first site, the overall failure rate after intervention and the failure rate among requests without a call. The other two compare expected cost with each site used alone. Both savings must be strictly positive.

A constructed example in [Table 2 of the earlier qualification study](research/12.26/CertHead-Phase-12.26.pdf#page=7) illustrates why the five tests must hold together. The evidence allowed 1,521 pairs of error counts. Each requirement held for at least one pair. The only pair satisfying the forecast requirement failed the other four. No pair met all five.

### Disclosure through the call instruction

The service uses randomized reports of passage availability to select at most one request per batch of five. The instruction identifies the selected request or indicates that no call occurs. For two batches differing only in the availability of one passage at the first site, the probability of any instruction in one batch is at most [17/8](joint.md#privacy-of-the-decision-to-contact-a-second-site) times its probability in the other.

If the observer also sees which site supplied the answer, the overall limit of 5% late calls allows delays that prevent every switch in one batch while permitting a switch in the other. No finite privacy factor then suffices.

The privacy guarantee for one instruction excludes passage text, logs and repeated observations.

### Interpretation of the decision

CertHead rejects inconsistent evidence. When privacy holds, the result is **supported** if all compatible pairs qualify, **unresolved** if only some qualify and **excluded** if none qualify. A privacy violation also excludes the rule.

The [decision record](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md#decisions-and-witnesses) supplies a feasible distribution attaining each minimum and a matching lower bound. The verifier checks both with exact fractions. A verified record can therefore establish an exclusion. Verification grants no operating permission.

<a id="trace-a-result-to-its-implementation"></a>
<a id="where-are-the-mathematical-results-implemented"></a>
<a id="from-mathematical-results-to-software"></a>

## Mathematical results and their implementation

The numbered results refer to version 1 of the [private task adaptation preprint](https://arxiv.org/pdf/2612.36569v1). The links identify the corresponding calculations in CertHead 2.2.0. The software accounts for the chosen noise mechanism and numerical rounding.

| Result | Calculation | Implementation |
|---|---|---|
| Section 2 | Prediction moments and randomized messages | [`optimizer.moments`][moments] and [`privacy.randomize`][randomize] |
| Propositions 3.1 and 3.2 | Sensitivity to replacement of one record and exact minimization of the noisy objective | [`statistics.release`][release] and [`statistics.solve`][solve] |
| Theorem 4.1 and Proposition 4.2 | Selection error and the allowance for rounding decoder values | [`population.replay`][pop] and [`bounds.grid_allowance`][grid] |
| Theorems 5.1 and 5.2 | Independent assessment and conditions for certifying or excluding a requested gain | [`population`][pop] and [`comparison`][gain] |
| Proposition 5.3 | Privacy under a fixed assignment of records to training and assessment | [`population.fit`][fit] and [`statistics.release`][release] |
| Theorem 6.1 and Proposition 6.2 | Fixed-pool rules 0 and 2, respectively | [`pool.fit_pool`][pool] and [`paired.paired_rules`][pair] |
| Section 7 and Appendix F | Integer releases and allowances for numerical error | [`statistics`][release], [`privacy`][randomize] and [`bounds`][grid] |

The [scheduled procedure][scheduled] and [joint intervention assessment][joint] are separate software and research developments. The 96% coverage statement applies to scheduled prediction. The intervention assessment takes the supplied constraints as given. Estimating them from a sample would require a separate uncertainty analysis.

<a id="relation-to-differential-privacy-and-statistical-risk-control"></a>

### Related methods

[OpenDP](https://docs.opendp.org/en/stable/index.html) provides components for differentially private computations. [Learn then Test](https://arxiv.org/abs/2110.01052) uses multiple hypothesis testing to control predictive risks.

Kumar and Kargaran derived simultaneous bounds on fitted and optimal risk for decoders whose output differences are bounded by a constant times the distance between their inputs ([Theorem 6](https://arxiv.org/abs/2611.33333)). Their [private prediction study](https://arxiv.org/abs/2612.17990) identifies when a fixed summary preserves optimal risk. The subsequent adaptation study selects a pruning from protected records and bounds the improvement that remains attainable.

## Scientific citation

Mohit Kumar and Somayeh Kargaran (2026). [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1). arXiv:2612.36569v1. [Preprint DOI](https://doi.org/10.48550/arXiv.2612.36569).

The [authors’ reference implementation](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc) preserves the study calculations. The [software citation](citation.md) identifies the CertHead release used in an application.

[moments]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/optimizer.py#L46
[randomize]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/privacy.py#L34
[release]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/statistics.py#L52
[solve]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/statistics.py#L160
[pop]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/population.py#L45
[grid]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/bounds.py#L78
[gain]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/comparison.py#L131
[fit]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/population.py#L9
[pool]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/pool.py#L48
[pair]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/paired.py#L185
[scheduled]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/monitor_math19.py
[joint]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md
