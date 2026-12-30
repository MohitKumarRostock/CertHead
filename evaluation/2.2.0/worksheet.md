# Independent review of a private intervention

This synthetic exercise uses the five-position rule in CertHead v2.2.0. It asks when a request for assistance improves performance and what a recipient can infer from the decision. A reviewer can derive the results with rational arithmetic, without installing the software.

## Record before comparison

The reviewer records the date, any prior access to results, the intended calculation method and any connection to the project. A dated local copy of the derivation, decisions and uncertainties should precede consultation of the solution, checking program or software output. A separate note can document later disagreements. Prior access to an answer should be disclosed for that question.

## Population and rule

A decision concerns five independent requests. For each request, let *S* and *T* indicate absence of the primary and alternative answers, respectively. An available answer is always correct. In each of two groups, both absence probabilities equal *m* = 1/8. The probability of simultaneous absence in group *i* is *gᵢ*, anywhere in [0, *G*]. The group laws remain fixed as the share of group 2 varies over [1/4, 3/4]. All requests use the same mixture.

Each position reports its own *S* truthfully with probability 4/5 and otherwise reports the opposite bit. The random draws are independent of one another and of the cases. A positive report means the reported bit is one.

The instruction selects a single position for a call or skips the call. For a position with a positive report, the following table gives its selection probability according to the number of positive reports at the other four positions. For a position with a negative report, the probability is one quarter of the table entry. These are mutually exclusive choices. The remaining probability belongs to skipping.

| Other positive reports | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Selection probability | 781/2560 | 499/2560 | 376/2560 | 304/2560 | 256/2560 |

All calls are timely. A selected position with a positive report uses the alternative even if it is absent. Every other position uses the primary procedure. Each absence of the chosen answer counts as one failure.

## Disclosure and performance

The privacy comparison conditions on two vectors of primary absences that differ at one position. The privacy factor is the smallest number bounding the probability of every observable event under either vector divided by its probability under the other. An event impossible under both vectors imposes no restriction. The ceiling is 17/8 for one decision.

For a uniformly chosen position, let *c* denote the probability of a call and *F* the probability of failure after intervention. A prediction of primary failure equals 1/4 for a negative report and 1/2 for a positive report. Its mean squared error must be at most 1/5. Both *F* and the probability of failure conditional on no call at that position must be strictly below 1/5.

Costs are per request, with one failure as the unit. The price multiplier *λ* ranges over [0, 1]. An additional fee *d* per call is initially zero.

| Procedure | Expected cost |
|---|---|
| Primary alone | *m* + *λ*/100 |
| Alternative alone | *m* + *λ*/50 |
| Intervention | *F* + *λ*/100 + *λc*/50 + 1/250 + 1/2000 + (1/200 + *d*)*c* |

Intervention must cost strictly less than each procedure alone for every price multiplier. A pair of group laws qualifies if the performance and cost requirements hold for every allowed share. With privacy satisfied, the decision is **supported** if all pairs qualify, **unresolved** if some but not all qualify and **excluded** if none qualify. A privacy violation also implies exclusion.

## Questions

1. What is the sharp privacy factor when the recipient sees only the instruction? How does it change if the recipient also learns which procedure was used at the called position, including when the chosen procedure had no answer? A skip reveals no additional information. Give a bound and an attaining event for each observation.
2. How do *c* and *F* depend on the group laws and their mixture? Do all three performance requirements hold for each cap considered below?
3. For the instruction alone, what is the decision at *G* = 1/16 and at *G* = 3/40? Where is the exact boundary for uniform support? Does equality qualify? Give a compatible pair of laws for each different outcome.
4. At *G* = 1/16, what additional fee *d* removes uniform support? What is the decision at that fee, at *d* = 1/100 and at zero additional fee with the supplying procedure visible?

The review concerns these synthetic assumptions. A report should identify which conclusions would require new evidence if an available answer could be wrong or a call could be delayed.
