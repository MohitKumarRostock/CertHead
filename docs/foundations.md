---
title: Mathematical foundations of joint privacy and risk certification
description: The CertHead framework connects bounds on attainable prediction risk, learning from protected records and joint assessment of privacy, risk and cost.
---

<a id="scientific-foundations"></a>
<a id="how-privacy-affects-prediction-and-action"></a>
<a id="privacy-and-risk-in-a-single-decision"></a>

# Mathematical foundations of joint privacy and risk certification

CertHead is a mathematical framework for trustworthy AI. It assesses whether **one predictor or decision rule meets privacy and risk requirements together**. An assessment can also include limits on cost and workload. For a specified family of predictors, the framework bounds how much a better choice could reduce risk.

## The certification problem

An accurate predictor may disclose sensitive information. Limiting disclosure can change its predictions and the decisions based on them. The accuracy measured before this change may no longer describe the predictions that users receive.

A **certificate** identifies the procedure, the evidence, the assumptions and the conclusion they support. The privacy requirement specifies what must remain protected and what an observer can see. The risk requirement specifies the loss assigned to an outcome and the cases over which that loss is averaged. **Risk** is the expected loss, including the effect of any random choices in the procedure.

An upper bound on a fitted predictor’s risk can establish that it meets a target. A lower bound on the smallest risk attainable by a family of predictors can rule out that target for the entire family. When both bounds hold together, their difference limits the possible benefit of further training within that family.

For a decision rule, several requirements may depend on the same unknown facts. For instance, the cases that incur an extra cost may also be the ones most likely to fail. CertHead examines whether a single distribution of outcomes consistent with the evidence can satisfy all requirements, and whether every such distribution satisfies them. The [guide to certificates](guide.md) explains how to interpret the resulting decisions.

<a id="relation-to-differential-privacy-and-statistical-risk-control"></a>

<a id="related-methods"></a>

## Research contributions and related methods

Three [research papers by Mohit Kumar and Somayeh Kargaran](#scientific-citation) establish the mathematical basis for prediction. The papers address different restrictions on what a predictor can do.

**Risk certificates for a fixed representation.** A representation is the set of features a model extracts from an input. A decoder maps those features to a prediction. The [first paper](https://arxiv.org/abs/2611.33333) studies decoders whose outputs can change by at most a fixed multiple of the distance between two representations. This is the Lipschitz condition. The authors construct a sequence of lower bounds on the least mean squared error attainable by such decoders.

A decoder chosen separately for each group of independent observations can fit that group at least as well as any fixed decoder from the same class. Within each group, the best decoder minimizes average loss. The expectation of this minimum over random groups gives a lower bound on the population optimum. Under the compactness assumptions of Theorem 2, these bounds increase to the optimum as the group size grows. Theorem 6 uses independent calibration data to bound both the fitted risk and the optimum.

**Optimal private prediction.** The [second paper](https://arxiv.org/abs/2612.17990) studies the least squared error attainable when the recipient learns about an input through a randomized message subject to a privacy constraint. For a known distribution, the authors characterize an optimal way to generate the message. They also establish [when a summary retains enough information](#when-the-summary-preserves-the-optimum) to attain the same minimum risk as the full representation.

**Learning from protected records.** In practice the distribution is usually unknown. The [third paper](https://arxiv.org/abs/2612.36569v1) gives a procedure for selecting a predictor from statistics released under differential privacy. It separates the effects of learning from finite data, restricting the possible prediction scores and discarding information. A separate assessment bounds the improvement still possible within the permitted family.

### Subsequent research on intervention

An **intervention** changes how a service handles a case, for example by requesting a human review. The request itself may reveal information. The subsequent project studies examine the disclosure, reliability and cost of such decisions. [Research release 12.5](research-12.5.md) studies uncertainty in the judgments used to assess correctness. The [later studies](research-integrated.md) ask whether all requirements can hold together when the evidence leaves several possible distributions of outcomes.

The [intervention method in version 2.2.0][joint] fixes the probability of an incorrect judgment in each group of cases. It allows uncertainty about how often an incorrect judgment coincides with missing evidence. Earlier results that allow uncertainty in the error counts apply under their own assumptions.

### Relation to other methods

[OpenDP](https://docs.opendp.org/en/stable/index.html) supplies components for differentially private computation. [Learn then Test](https://arxiv.org/abs/2110.01052) uses multiple testing to control predictive risks. CertHead relates the risk of a fitted predictor to the best risk attainable under specified restrictions and assesses joint requirements for a decision rule. The first task requires bounds on attainable risk. The second requires an analysis of which outcomes remain possible under incomplete evidence.

<a id="private-prediction-with-a-fixed-encoder"></a>
<a id="how-can-a-service-predict-from-a-private-input"></a>

## Prediction from a randomized message

A fixed **encoder** maps an input to a representation *H*. A **prediction head** assigns an index to *H* and sends a randomized index *Z*. A public table, the **decoder**, converts *Z* into a score *S*. The recipient sees the message in place of the original representation.

### Privacy of a single message

The privacy budget *ε* limits how strongly the distribution of messages can depend on the input. With *k* indices, **randomized response** gives the assigned index weight exp(*ε*) and every other index weight 1. Each probability equals its weight divided by exp(*ε*) + *k* − 1. For example, with two indices and *ε* = ln 4, the assigned index has probability 4/5 and the other index has probability 1/5.

For any two inputs, each message is at most exp(*ε*) times as likely under one as under the other. This is *ε*-local differential privacy for one message. The decoded score has the same guarantee.

<a id="the-prediction-being-assessed"></a>
<a id="expected-squared-error-under-randomized-response"></a>
<a id="why-does-a-random-prediction-add-error"></a>
<a id="the-error-introduced-by-randomization"></a>

### Contribution of randomization to prediction error

The same input can produce different scores. For a fixed input and target *y*, the expected squared error includes the variance of those scores over the possible messages.

**E[(*y* − *S*)²] = (*y* − E[*S*])² + Var(*S*).**

A calculation based only on the mean score omits the variance term. For example, if *y* = 1 and the score is 0.5 with probability 0.8 and 0 otherwise, the mean score is 0.4. The squared error of the mean is 0.36. The expected squared error is 0.40. The [failure forecast](#forecasting-failure-from-an-availability-report) illustrates this difference.

For a random target *Y*, the risk E[(*Y* − *S*)²] averages over both the cases and the messages.

## Information retained by a summary

A **summary** *T*(*H*) is a fixed function of the representation *H*. For example, a summary may retain only the interval containing a numerical feature. Whether this loss of detail affects the best attainable prediction depends on the privacy constraint.

For targets in [0, 1] and a known distribution, the **minimum private risk** is the least expected squared error attainable at a given local privacy budget. A predictor with access to *H* can also compute *T*(*H*). Restricting access to the summary can therefore only preserve or increase this minimum.

### Two summaries with different effects on risk

In a [mathematical example](https://arxiv.org/pdf/2612.17990#page=12), *Y* = *H* and the values 0, 1/2 and 1 are equally likely. The table compares two ways of grouping these values at *ε* = ln 2.

| Information available to the predictor | Minimum private risk | Increase |
|---|---:|---:|
| All three values remain distinct | 37/240 | 0 |
| The summary groups 1/2 and 1 together | 37/240 | 0 |
| The summary groups 0 and 1 together | 1/6 | 1/80 |

Grouping 0 with 1 gives an average target of 1/2 in both groups, so the constant prediction 1/2 is optimal. Grouping 1/2 with 1 keeps 0 separate, which suffices for one optimal predictor.

### When the summary preserves the optimum

[Ghazi and colleagues](https://arxiv.org/abs/2212.06074v3) showed that an optimal mechanism for a single bounded value under squared loss can group values into intervals and randomize the interval index. Kumar and Kargaran applied this result to the conditional mean E[*Y* | *H*], the average target given the representation ([Lemma 1](https://arxiv.org/pdf/2612.17990#page=9)).

For finite *ε* > 0, an optimal predictor can use a finite decoder table. It selects the entry nearest to E[*Y* | *H*] and applies randomized response to its index. The optimal score for a received message *z* is E[*Y* | *Z* = *z*].

In the example, one optimal table is (3/8, 3/5). Its midpoint is 39/80. Both 1/2 and 1 exceed the midpoint, as does their average, 3/4. Grouping them changes the conditional mean but preserves the selected index. A second optimal table, (2/5, 5/8), has midpoint 41/80. For this table, grouping 1/2 with 1 changes the selected index at *H* = 1/2. Preserving one optimal choice is sufficient.

For a decoder table *g* with strictly increasing entries, *B*<sub><i>g</i></sub>(*u*) denotes the index of the entry nearest to *u*. Ties favor the smaller index. By [Theorem 2(iii)](https://arxiv.org/pdf/2612.17990#page=11), for 0 < *ε* < ∞ the summary preserves the minimum private risk if and only if **at least one** such table is optimal for *H* and satisfies

**<i>B</i><sub><i>g</i></sub>(E[<i>Y</i> | <i>H</i>]) = <i>B</i><sub><i>g</i></sub>(E[<i>Y</i> | <i>T</i>(<i>H</i>)]) with probability one.**

With the same index, randomized response gives the same message probabilities for that input. At *ε* = 0, the constant prediction E[*Y*] is optimal for every summary.

## Privacy of the study records

Learning a predictor when the distribution is unknown introduces a second privacy question. A randomized message protects the input to one prediction. The statistics used to choose the predictor can themselves disclose information about individuals in the study.

[Central differential privacy](privacy.md#protection-of-training-and-evaluation-records) protects study records. With budget *α*, replacing one record changes the probability of any event in the released results by a factor of at most exp(*α*) in either direction.

In the study design considered here, each record is assigned to training or assessment before its contents are observed. Each release uses only its assigned records and independent randomness. Replacing a record in its assigned role affects at most one release. The larger budget covers both releases and all calculations based solely on them and public information ([Proposition 5.3](https://arxiv.org/pdf/2612.36569v1#page=20)).

## Selecting a prediction head from protected records

The [paper on private task adaptation](https://arxiv.org/abs/2612.36569v1) describes how to learn a summary and a decoder for a fixed encoder. It restricts the set of available summaries so that many candidate predictors can be compared using the same privately released statistics.

### How a tree defines the available summaries

A decision tree groups inputs by testing features along a path from the root. For example, a tree for a numerical feature in [0, 1] first divides the range at 1/2. It then divides the lower half at 1/4 and the upper half at 3/4. The four resulting groups are the **leaves** of the tree.

A **pruning** stops some branches early. Omitting the split at 1/4 leaves three groups. The identity of the group containing an input is its summary. The procedure assigns each group an index, randomizes that index and converts the message to a score.

The encoder, tree, maximum number of leaves, privacy budgets and catalog of allowed decoder tables are fixed independently of the protected records. Together with the permitted index assignments, these choices determine the family of predictors.

### Which statistics suffice for training?

Within a leaf, every input has the same distribution of scores. If the score has mean *μ* and second moment *ν* = E[*S*²], its expected squared error for a target *y* is

**E[(*y* − *S*)²] = *y*² − 2*μy* + *ν*.**

Across the same training records, the sum of *y*² is common to every predictor. The number of records and the sum of their targets in each group therefore suffice to compare predictors. For absolute risk, assessment also needs the average of *y*². For binary targets, *y*² = *y*.

To limit what these totals reveal, the method adds noise before releasing them. For a sample of size *n*, a record contributes (1 − *y*)/*n* and *y*/*n* at each node it visits. These numbers sum to 1/*n*. If a path visits at most *d* nodes, replacing one record changes the vector of totals by at most 2*d*/*n* in the sum of absolute differences. Including the average of *y*² adds at most 1/*n*.

### Selection under a limit on the number of leaves

The algorithm uses only the released statistics and public information. For each decoder table, a dynamic program works from the leaves towards the root. At each node it compares stopping there with retaining both branches, subject to the leaf limit. It reuses the best result for each feasible number of leaves. The best combination across tables minimizes the noisy training objective.

### Three sources of excess risk

A predictor can minimize the noisy training objective exactly and still have a larger expected error than another predictor. The size of this difference depends on which alternatives the comparison allows.

The **population risk** *R*(*f*) of the selected head *f* averages squared error over new cases from the study population and over the randomized message. Three benchmarks use the same population, loss and local privacy budget.

| Benchmark | Minimum risk over |
|---|---|
| *R*<sup>∗</sup> | All heads in the finite family of prunings, index assignments and decoder tables. |
| *W*<sup>∗</sup> | All locally private predictors based on a permitted pruning. |
| *V* | All locally private predictors using the full representation *H*. |

Each successive comparison permits at least as many predictors. Inserting the two intermediate risks separates the overall difference into three nonnegative terms.

**<i>R</i>(<i>f</i>) − <i>V</i> = [<i>R</i>(<i>f</i>) − <i>R</i><sup>∗</sup>] + [<i>R</i><sup>∗</sup> − <i>W</i><sup>∗</sup>] + [<i>W</i><sup>∗</sup> − <i>V</i>].**

**Selection.** The first term measures how much better another head in the finite family could perform. Under the independent sampling and Laplace noise assumptions of [Theorem 4.1](https://arxiv.org/pdf/2612.36569v1), this term is at most 2*e* + *ξ* with probability at least 1 − *δ*<sub>s</sub> − *δ*<sub>z</sub>. Here *δ*<sub>s</sub> and *δ*<sub>z</sub> bound the probabilities of excessive sampling error and release noise, respectively. The error allowance *e* applies to all candidates at once, including the one selected from the noisy data. It enters twice because both the chosen head and its best competitor can have estimation errors. Exact optimization sets the numerical optimization allowance *ξ* to zero.

**Decoder restriction.** The rounding guarantee requires a catalog with every nondecreasing table on a grid of spacing 1/*q* for all [required lengths](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/bounds.py#L71-L87), including repeated entries. [Proposition 4.2](https://arxiv.org/pdf/2612.36569v1#page=11) bounds the second term by 1/(4*q*²). At *q* = 10, rounding a conditional mean to the nearest grid point changes it by at most 0.05. Because the mean minimizes expected squared error, the increase equals the squared displacement. It is at most 0.05² = 0.0025.

**Information loss.** The final term measures the cost of retaining only the best permitted summary. A finer grid cannot recover information discarded by every pruning. The constant score E[*Y*] is always available and has risk Var(*Y*) ≤ 1/4 for targets in [0, 1]. This gives a general upper bound of 1/4 on the final term. At zero local budget the gap is zero. A smaller allowance at positive budget requires [separate justification](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/bounds.py#L108-L150).

<a id="choose-the-claim-first"></a>
<a id="which-sampling-assumptions-does-each-guarantee-require"></a>
<a id="which-cases-does-a-risk-bound-describe"></a>
<a id="the-population-a-risk-bound-describes"></a>

<a id="study-design-and-the-population-covered-by-a-guarantee"></a>

## Population and fixed-pool guarantees

A service may want to know whether a predictor meets a target on future requests from a stable population. A study of a fixed collection of requests answers a narrower question. The [study design](api.md) determines what a risk interval covers.

| CertHead interface | Cases covered | Source of uncertainty in the assessment |
|---|---|---|
| `fit_and_certify` | The population from which the training and assessment records are independently drawn. | Sampling and release noise. |
| `fit_pool` | All records in a fixed pool, including the training reserve. | Sampling without replacement and release noise. |
| `fit_sample` | The supplied records, used for both fitting and assessment. | Noise in one set of counts used for both purposes. |
| `fit_fixed_holdout` | The fixed test records, kept separate from training. | Noise in the test counts, conditional on the fitted head. |

The three fixed-record procedures use binary targets and counts at the original leaves. They average over the random message for each case. A guarantee for those records alone cannot establish the risk on a future population.

### How much improvement remains possible?

For population assessment, the fitted head is fixed before the assessment records or their noise are observed. In [Theorem 5.1](https://arxiv.org/pdf/2612.36569v1#page=17), *L* is a lower bound on the smallest risk in the finite family and *U* is an upper bound on the fitted risk. The bounds hold together at the stated confidence level.

**<i>L</i> ≤ <i>R</i><sup>∗</sup> ≤ <i>R</i>(<i>f</i>) ≤ <i>U</i>.**

The improvement over *f* within this family therefore cannot exceed **<i>U</i> − <i>L</i>**. For example, if *L* = 0.120 and *U* = 0.126, the most any alternative can gain is 0.006. This rules out an improvement of 0.010. Whether the fitted risk is at most 0.123 remains unresolved.

With a complete decoder catalog at *q* = 10, the same example also excludes a gain of 0.010 across all private predictors on the permitted prunings. The combined allowance is 0.006 + 0.0025 = 0.0085. The conclusion still leaves open what a predictor could gain from the full representation.

### Comparison with an existing predictor

The software can also compare the fitted head with the best one-leaf predictor in the catalog. If the baseline risk lies between *L*<sub>B</sub> and *U*<sub>B</sub> on the same confidence event, the fitted gain is at least *L*<sub>B</sub> − *U*. No head in the family can gain more than *U*<sub>B</sub> − *L*. A requested gain above the lower bound and at most the upper bound remains unresolved by this comparison.

### Further training on a fixed pool

An organization holds a fixed collection of labeled records. Further training would require access to a reserved portion. The organization specifies in advance the improvement that would justify this access.

The [fixed-pool procedure](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/pool.py#L48) draws assessment records uniformly without replacement. It releases noisy counts for these records and retains the rest as a training reserve. A **paired comparison** evaluates two heads on the same cases. Common contributions to their errors cancel before the uncertainty allowance is applied.

The bounds hold simultaneously for all permitted pairs. This makes it possible to choose a reference after observing the released counts.

| Rule | Choice of reference |
|---|---|
| Rule 0 · Theorem 6.1 | A public predictor specified before sampling. |
| Rule 2 · Proposition 6.2 | The public predictor or a head fitted to the noisy assessment counts, whichever has the smaller upper bound on further improvement. Ties favor the public predictor. |

Rule 2 is the software default. A smaller bound on remaining improvement can accompany a higher current risk. The default comparison covers the finite family. The broader `summaries` option includes the decoder allowance and covers all private predictors on the permitted prunings.

If the upper bound is strictly below the requested gain, the procedure returns the reference without reading the reserve. Otherwise it trains on the reserve. The second outcome leaves the gain uncertain.

<a id="what-the-industrial-workflow-adds"></a>
<a id="screening-and-model-selection-across-scheduled-evaluations"></a>
<a id="how-can-one-evaluation-compare-several-candidates"></a>
<a id="comparing-several-candidates-on-the-same-evidence"></a>

## Simultaneous bounds for model selection

A service that evaluates several predictors may choose the one whose measurement errors happened to be favorable. The scheduled procedure addresses this problem by placing bounds on the statistics shared by all candidates. Those bounds continue to apply after selection.

### From screening to evaluation

The [scheduled procedure](api.md), implemented by `Task` and `Renewal`, starts with a screening sample. Its purpose is to establish that the permitted rules offer enough improvement over a public reference to justify training. If the evidence is inconclusive, the training records remain unread. In the fixed-pool procedure, uncertainty about the gain leads to training.

For a reference with a mean squared error of 0.10, a relative reduction of 5% requires a risk of at most 0.095. More generally, if *B* is the reference risk and *A* is the minimum risk in the screening family, the screen requires a positive lower bound on *B* and a nonnegative lower bound on 0.95*B* − *A*.

The procedure divides one feature into two to four fixed intervals and assigns them to two or three message indices, using every index. For each assignment, public reference statistics and noisy training summaries determine the decoder. Only the highest score triggers review. The resulting candidates are fixed before evaluation on separate records.

### What the coverage probability means

A single candidate must satisfy [all nine requirements](certificates.md) in the same evaluation. Two concern privacy. The remaining seven concern prediction risk, excess risk, recall, the false positive rate, improvement over the reference, expected cost savings and expected review workload.

A screen releases at most 18 statistics. Each of up to five evaluations releases at most 20 more. The chance that any one interval misses its underlying value is at most exp(−8). Adding these probabilities gives a bound on the chance that at least one of the 118 intervals fails. Simultaneous coverage is therefore at least

**1 − 118 exp(−8) ≈ 0.9604.**

The records are fixed. The probability concerns the screening and evaluation noise. Whenever all intervals cover their values, the performance bounds hold for every candidate, including the selected one. The two privacy guarantees follow from the release mechanisms.

<a id="from-a-theorem-to-a-service-decision"></a>
<a id="how-risk-bounds-inform-authorization-decisions"></a>
<a id="what-does-a-result-allow-a-service-to-do"></a>
<a id="from-a-risk-bound-to-permission-to-predict"></a>
<a id="scope-of-a-risk-bound-and-conditions-for-authorization"></a>

### Scope and authorization

At the first evaluation, the qualifying candidate with the lowest upper bound on expected cost is selected. Renewal requires fresh evidence. [Replacement](operations.md#evidence-required-to-replace-a-model) requires sufficient savings in two consecutive evaluations.

## Joint requirements under incomplete evidence

A different problem arises when the decision rule is already fixed. Even with exact information about the frequency of each type of failure, the evidence may leave open how often two failures occur together. This matters whenever the rule can correct one failure only if another does not occur.

In the [joint assessment][joint], the evidence determines a set *D* of possible distributions of outcomes. If this set is empty, the evidence is inconsistent. Otherwise, each performance requirement determines a subset of *D* for which it holds throughout the specified range of operating conditions. The distributions that meet **all** requirements form the intersection of these subsets.

Each subset may contain some distributions even when their intersection is empty. In a [research example](research/12.26/CertHead-Phase-12.26.pdf#page=7), each of five requirements held for some of 1,521 possible pairs of error counts. No single pair met all five. Testing each requirement under its own favorable assumptions would have missed the incompatibility.

### Interpretation of the decision

CertHead checks privacy for the specified observer. It then distinguishes three outcomes for consistent evidence.

| Result | Meaning for the specified rule |
|---|---|
| Supported | Privacy holds and every distribution in *D* meets all performance requirements. |
| Unresolved | Privacy holds and some, but not all, distributions in *D* meet all performance requirements. |
| Excluded | Privacy fails or no distribution in *D* meets all performance requirements. |

These statements concern the full set of possibilities allowed by the inputs. A statistical confidence level for those inputs requires a separate analysis of how the evidence was collected.

<a id="trace-a-result-to-its-implementation"></a>
<a id="where-are-the-mathematical-results-implemented"></a>
<a id="from-mathematical-results-to-software"></a>

## Mathematical results and their implementation

The [paper on private task adaptation](https://arxiv.org/pdf/2612.36569v1) analyzes selection and assessment for a public family of predictors. CertHead 2.2.0 implements several study designs. The noise mechanism, rounding convention and comparison class determine which numerical bounds apply.

### Two different sources of rounding error

The decoder grid restricts which predictions are available. The target grid controls the precision with which the software represents a numerical outcome in the protected training statistics. The two grids affect different terms in the risk calculation.

The [default contract](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/contract.py#L20-L75) uses integer statistics and two-sided geometric noise. In regression the default target scale is *Q* = 32. Rounding each target to the nearest grid point changes it by at most *h* = 1/(2*Q*).

In the population calculation the training bound includes a correction of 2*h* = 0.03125 before it is limited to the possible range of risks. The correction to a single risk is 2*h* − *h*². Binary targets require no such correction. The separate decoder allowance is 0.0025 when the complete decoder grid has spacing 0.1.

The [Laplace option][release] rounds each noisy sum down in integer units. The software uses an error allowance appropriate to the selected mechanism. For a decimal privacy budget it rounds the randomized response ratio down to avoid exceeding the specified budget.

### Correspondence between results and code

| Result in the paper on private task adaptation | Calculation in version 2.2.0 |
|---|---|
| Section 2 | [Score moments][moments] and [randomized messages][randomize]. |
| Propositions 3.1 and 3.2 | [Sensitivity and release][release] of statistics and [minimization][solve] over permitted trees. |
| Theorem 4.1 and Proposition 4.2 | [Selection error][pop] and [decoder grid requirements][grid]. |
| Theorems 5.1 and 5.2 | [Population assessment][fit] and [gain over a baseline][gain]. |
| Proposition 5.3 | [Disjoint releases][fit] and the joint privacy budget. |
| Theorem 6.1 and Proposition 6.2 | [Fixed-pool decisions][pool] and [paired comparisons][pair]. |
| Section 7 and Appendix F | [Integer statistics][release], [message probabilities][randomize] and [rounding allowances][pop]. |

The [fixed-sample][sample] and [fixed-holdout][holdout] procedures reuse simultaneous bounds on counts. The [scheduled procedure][scheduled] and [joint assessment][joint] have separate assumptions. The coverage calculation for scheduled prediction does not transfer to an intervention decision.

For interventions, the case records the evidence and the agreement specifies the observer and operating terms. The [verification procedure](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/joint/METHOD.md#decisions-and-witnesses) checks the recorded calculations against the case and agreement using exact fractions. For a reported minimum, it checks a feasible example attaining that value and a matching lower bound. A verified exclusion can be correct for the supplied case. Applying it to a service requires evidence that the assumptions hold there.

## Evidence from prediction studies

The distinction between the risk of a fitted predictor and the possible gain from a better one affects decisions about further training. A separate question arises when one evaluation can authorize predictions for only a limited time.

### Covertype example

In a forest cover classification task, the [second Covertype study](https://arxiv.org/pdf/2612.36569v1#page=41) assessed 100,000 of 161,012 records. It used a local budget of ln 4 and at most four leaves. The study compared the possible gain over a public predictor using separate risk intervals and a [paired comparison](#further-training-on-a-fixed-pool). Both improvement bounds include the decoder allowance of 0.0025.

| Evidence for the full pool | Result | Decision |
|---|---:|---|
| Separate risk intervals | 0.03858000 | This bound alone leaves a gain of 0.01 unresolved. |
| Paired upper bound | 0.00603608 | A reduction of 0.01 is excluded. |
| Public predictor’s risk | [0.20916358, 0.24524358] | A risk limit of 0.23 remains unresolved. |

Coverage was at least 95% over the partition and release noise. The prespecified rule 0 skipped training on 61,012 records. The public source file had already been read, and the central privacy budget remained unchanged. A retrospective application of rule 2 gave the same decision.

### Wind power simulation

In the [wind power simulation](wind.md), a model qualified at each of five evaluations. Delayed measurements interrupted authorization for nine days, during which the simulated service withheld 36 predictions. Evidence from the preceding period could not establish that the model still met the requirements.

## Application to a language-model service

A [document review service](language-models.md) uses a language model to decide whether a passage supports a claim. In this example, the report states, “Of the 150 people who enrolled, 120 completed the study.”

| Claim | Correct judgment | Reason |
|---|---|---|
| More than 100 people completed the study. | Supported | 120 people completed the study. |
| Everyone who enrolled completed the study. | Unsupported | 30 people did not finish. |

The service returns a judgment only with the original passage, so readers can check the evidence. A request counts as **one failure** if the judgment is wrong, the passage is unavailable or both.

### When a second site can help

The model evaluates each claim once. The service stores the judgment and the passage at two computing sites. If the first site loses access to its copy of the passage, the second may still have one.

If the model labels both claims as supported, it is correct only about the first. A copy from the second site lets the reader verify that answer. Both sites store the same incorrect judgment for the second claim. Retrieving the passage leaves that error unchanged.

### What a call reveals

A **call** is a request for a copy from the second site. If the service called only for missing passages, each call would reveal that the first site lacked the requested passage.

To limit disclosure, the first site sends a randomized **availability report** for each request. It reports the true status with probability 0.8 and the opposite status with probability 0.2. For each [batch of five requests](joint.md#decision-rule-for-consulting-a-second-source), the service uses the reports to select at most one request for a call.

In this assessment, an observer sees only which request the service selects, if any. A call can occur even when the passage is available. The [privacy guarantee](joint.md#privacy-of-the-decision-to-contact-a-second-site) limits what the observer can infer from that decision.

### What CertHead assesses

Every call incurs a charge. The service switches to the second site only if the report indicates absence and the response arrives on time. A mistaken report can therefore cause a failure if only the first site has the passage.

CertHead 2.2.0 checks whether the [rule](joint.md) meets the privacy and reliability requirements and costs less on average than each site used alone. The assessment includes failure costs and operating charges. A **supported** decision requires all the conditions to hold in every scenario consistent with the evidence.

The [language-model study](language-models.md#recorded-judgments-and-errors) uses recorded judgments. Passage availability, response times and charges are assumptions about a hypothetical service.

### Forecasting failure from an availability report

The service uses the availability report *Z* to [forecast failure at the first site](language-models.md#reliability-and-operating-cost). The target *Y* equals 1 if the first site alone would fail and 0 otherwise. The scores *S* for the two possible reports are fixed in advance. When the passage is missing, *Y* = 1 regardless of the report.

| Report when the passage is missing | Probability | Forecast *S* | Squared error (1 − *S*)² |
|---|---:|---:|---:|
| Missing | 0.8 | 0.5 | 0.25 |
| Available | 0.2 | 0 | 1 |

For a missing passage, the expected squared error is **0.8 × 0.25 + 0.2 × 1 = 0.40**. The mean forecast is 0.8 × 0.5 = 0.4. Using that mean gives a smaller squared error of (1 − 0.4)² = 0.36.

The difference of 0.04 is the [variance of the randomized forecast](#contribution-of-randomization-to-prediction-error). The value 0.40 applies only when the first site lacks the passage. The risk limit in the assessment concerns the average over all requests.

<a id="joint-assessment-of-an-intervention"></a>
<a id="when-does-asking-for-help-improve-the-outcome"></a>
<a id="when-two-sources-can-fail-together"></a>

### Dependence between failures at two sources

In a collection of 100 passages, each site lacks 12. If the same 12 are missing at both sites, a call cannot recover any of them. If only two are missing at both sites, ten of the twelve are available at the second site. Recovering a passage prevents a failure only if the shared judgment is correct and the service switches in time.

### Evidence from language models

A classifier judged whether a passage supported a statement. The [archived scores](language-models.md#recorded-judgments-and-errors) give the following error counts. A pair has high word overlap when the passage contains at least half the distinct words in the statement.

| Selected records | Low overlap | High overlap | Total errors |
|---|---:|---:|---:|
| Stanford Natural Language Inference (SNLI) validation | 60/1,127 | 61/1,020 | 121/2,147 |
| SciTail training | 127/606 | 83/394 | 210/1,000 |

The assessment treats each observed fraction as the error probability for its group. In SciTail both fractions exceed 20%. Even perfect retrieval leaves the service above the failure limit of 20%. In SNLI both fractions are below 6%, so the availability of the passages can change the decision.

The SciTail grouping was retrospective. SNLI appears among the classifier’s training sources. Exposure to individual validation pairs is unknown. These records describe classification of supplied texts. They provide no estimate of factual accuracy for newly generated answers.

### Joint assessment of risk and cost

For each group, three facts determine the possible outcomes. The judgment may be wrong, the first site may lack the passage and the second site may lack it. Each fact has two possibilities, giving eight combinations. The [assessment](joint.md) represents each group by a table of their probabilities.

Here each member of the [set of possible distributions](#joint-requirements-under-incomplete-evidence) *D* consists of two such tables, one for each group. A pair qualifies if it meets five conditions for every permitted group share, pattern of delays and price. The first-site forecast must have mean squared error at most 0.20. Both the overall failure probability and the failure probability among requests without a call must be below 20%. Expected cost must be strictly lower than at each site used alone.

### Disclosure through the call instruction

The report indicates absence with probability 0.8 when the passage is missing and 0.2 when it is available. Their ratio is 4. An observer who sees only the [call instruction](joint.md#the-instruction-alone) receives less information. For the five-request rule, the protected fact is whether the first site has one particular passage. The other four requests remain unchanged.

For fixed reports on those four requests, *a* denotes the probability of selecting the remaining request if its report indicates absence. A report of availability gives probability *a*/4. Averaging over its two possible reports gives

| Actual status | Probability of a call for this request |
|---|---|
| Missing | 0.8*a* + 0.2(*a*/4) = 17*a*/20 |
| Available | 0.2*a* + 0.8(*a*/4) = 2*a*/5 |

The ratio is 17/8 for each configuration of the other reports. Averaging over those reports preserves the ratio. The [other possible instructions](joint.md#the-instruction-alone), including no call, have smaller ratios in both directions. The exact privacy factor for one instruction is therefore **17/8**.

The guarantee excludes passage text, logs and repeated decisions. If the observer also sees the reports, the factor rises to 4. If the observer learns which site supplied the result, a different problem arises. For example, with independent requests and a 12% absence rate, the chance that all five passages are missing is 0.12⁵. Every call in these rare batches could arrive late within an overall limit of 5% late calls. A switch can then be impossible in one batch and possible in another that differs in one passage. No finite factor covers the instruction together with the site used under this delay assumption.

## Commercial significance of the language-model example

A reliable decision rule may offer too little saving to cover the cost of introducing it. The [purchasing example](application.md#illustration-of-a-purchasing-decision) illustrates how a buyer can distinguish these decisions.

The SNLI calculation assumes a 12% probability of absence at each site, a joint absence probability of at most 2% in each group and at most 5% late calls overall. The high-overlap group accounts for 25% to 75% of requests. The [remaining assumptions](language-models.md#conditions-of-the-assessment) constrain how judgment errors and missing passages can coincide. The observer sees only the instruction.

The maximum mean squared error of the forecast is 0.133146. Failure probabilities reach at most 16.4462% overall and 16.1070% among requests without a call. All three requirements hold. The economic calculation assigns one cost unit to a failure.

| Comparison with the first site alone | Per 1,000 eligible requests |
|---|---:|
| Minimum expected reduction in failures | 6.887149 failures |
| Expected calls to the second site | 95.147526 calls |
| Additional operating charges at the highest price | 6.878688 cost units |
| Minimum expected operating saving | 0.008461 cost units |

The operating margin against the first site is 6.887149 − 6.878688 = 0.008461 units per 1,000 requests. The corresponding minimum against the second site is 1.516200 units. The smaller saving against the first site determines how much additional expense the rule can bear.

### How a fee changes the decision

An additional fee of 0.088 units per 1,000 **calls** leaves a minimum expected saving of 0.000088 units per 1,000 **requests**. A fee of 0.089 reduces that minimum to −0.000007. A negative minimum rules out universal support. Some permitted pairs still meet all five requirements, so the decision changes from [supported to unresolved](#interpretation-of-the-decision).

### A first-year purchasing decision

In the purchasing example, the service handles one million eligible requests a year and assigns a cost of $100 to a failure. At the original prices, the unrounded calculation gives a minimum expected annual operating saving of **$846.11**. An integration charge of $1,000 brings the first-year minimum to **−$153.89**. A buyer requiring a positive minimum in the first year would decline the offer under these terms.

These are conditional estimates. A [service study](evaluate.md#expected-cost-and-evidence-from-the-intended-service) would need observations at both sites for the same requests, independent judgments of correctness, delivery times and actual charges. The operating rule would also need comparison with the buyer’s current practice.

## Scope and limitations

A certificate applies to the procedure, evidence and observations it specifies. A claim about a family of predictors depends on which alternatives that family permits. A privacy claim depends on which outputs reach the observer. A commercial conclusion depends on the operating conditions and the costs assigned to the outcomes.

These distinctions also identify the evidence needed to extend a result. A wider family requires a new comparison bound. A new observable output requires a privacy analysis of the combined information. A new population or workload requires evidence that the assumptions continue to hold. The [limits of certification](limitations.md) describe these conditions in more detail.

## Scientific citation

The mathematical results for prediction are due to Mohit Kumar and Somayeh Kargaran (2026).

- [*A Hierarchy of Risk Certificates for Representation-Based Prediction*](https://arxiv.org/abs/2611.33333), arXiv:2611.33333.
- [*Optimal Private Learning and Prediction from Representations*](https://arxiv.org/abs/2612.17990), arXiv:2612.17990.
- [*Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework*](https://arxiv.org/abs/2612.36569v1), arXiv:2612.36569v1.

The [reference implementation](https://github.com/MohitKumarRostock/certified-private-task-adaptation/tree/fe20e938ebb77215d01a4341c9e207f865d810cc) preserves the adaptation experiments. The [software citation](citation.md) identifies the version used in an application. For retrieval, the case, agreement and [evaluation materials](evaluate.md) identify the inputs needed to reproduce a decision.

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
[sample]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/sample.py#L23
[holdout]: https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/src/certhead/holdout.py#L55
