<a id="independent-review-of-a-private-intervention"></a>

# What can a request for help reveal?

A service receives five requests. It can ask a second source for help with at most one. Which signals does the decision reveal, and when does the benefit justify the cost? This synthetic exercise uses the rule in CertHead v2.2.0. The calculations need only exact fractions. No software installation is required.

<a id="record-before-comparison"></a>

## What should an independent reviewer record first?

Before starting, the reviewer records the date, method, any connection to the project and any results already known for each question. A dated local copy of the reasoning, decisions and uncertainties should precede any consultation of the solution, checking program or software output. Later disagreements belong in a separate note.

<a id="population-and-rule"></a>

## How does the service choose among five requests?

The five requests are independent. A **position** identifies one request in the batch. Each request has a primary source and an alternative source. An answer is always correct when available. Let *S* equal 1 if the primary answer is absent and 0 otherwise. Let *T* indicate absence of the alternative answer in the same way.

Each request comes from one of two groups. Within each group the probability of absence at either individual source is *m* = 1/8. Let *G* be the upper limit on the probability of both answers being absent. In group *i*, that probability is *gᵢ* in [0, *G*]. The joint distribution of *S* and *T* within each group stays fixed as the share of group 2 varies over [1/4, 3/4]. All five requests use the same mixture.

Each position sends a randomized report. It gives the true value of *S* with probability 4/5 and the opposite value otherwise. The random draws are independent of the requests and of one another. A report of 1 is positive and a report of 0 is negative.

The instruction names one position for a call or skips the call. For a position with a positive report, the table gives the probability of selection according to how many other positions report 1. For a negative report, the probability is one quarter of the corresponding entry. Selecting different positions and skipping are mutually exclusive outcomes. The remaining probability goes to skipping.

| Other positive reports | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Selection probability | 781/2560 | 499/2560 | 376/2560 | 304/2560 | 256/2560 |

All calls arrive on time. A selected position with a positive report uses the alternative, even if its answer is absent. A selected position with a negative report still uses the primary source. Every other position also uses the primary source. An absent answer from the source used counts as one failure.

<a id="disclosure-and-performance"></a>

## What must the rule achieve?

**Privacy.** Two possible lists of five primary absence indicators differ at exactly one position. For any event the recipient can observe, compare its probability given one list with its probability given the other. The **privacy factor** is the smallest upper bound on these ratios over all such pairs, events and directions of comparison. An event impossible under both lists imposes no restriction. The permitted factor for one decision is at most 17/8.

**Performance.** For a position chosen uniformly among the five, let *c* be the probability that it receives a call and *F* the probability that the chosen source fails to supply an answer. The service predicts primary failure with a score of 1/4 for a negative report and 1/2 for a positive report. The mean squared difference between that score and *S* must be at most 1/5. Both *F* and the failure probability conditional on no call at that position must be strictly below 1/5.

**Cost.** All costs are per request. One unit is the assigned cost of one failure. The price multiplier *λ* ranges over [0, 1]. The extra fee *d* per call is initially zero. The table calls the rule for requesting help the intervention.

| Procedure | Expected cost |
|---|---|
| Primary alone | *m* + *λ*/100 |
| Alternative alone | *m* + *λ*/50 |
| Intervention | *F* + *λ*/100 + *λc*/50 + 1/250 + 1/2000 + (1/200 + *d*)*c* |

The intervention must cost strictly less than each source used alone for every price multiplier. A pair of group distributions qualifies if all performance and cost requirements hold for every allowed group share.

If the privacy requirement fails, the decision is **excluded**. If privacy holds, the decision is **supported** when all pairs qualify, **unresolved** when some but not all qualify, and **excluded** when none qualify. Support for every allowed pair is called uniform support.

<a id="questions"></a>

## Questions for the reviewer

1. What is the smallest possible privacy factor when the recipient sees only the instruction? How does the factor change if the recipient also learns which source was used at the called position, even if that source had no answer? A skip reveals nothing further. For each observation, give an upper bound and an event attaining it.
2. How do *c* and *F* depend on the two group distributions and their mixture? Do all three performance requirements hold for each upper limit below?
3. With only the instruction visible, what is the decision at *G* = 1/16 and at *G* = 3/40? What is the exact boundary for uniform support? Does equality qualify? Which compatible pairs of group distributions illustrate each outcome?
4. At *G* = 1/16, what additional fee *d* removes uniform support? What is the decision at that fee, at *d* = 1/100 and at zero additional fee with the supplying procedure visible?

The review concerns these synthetic assumptions. A report should identify which conclusions would require new evidence if an available answer could be wrong or a call could be delayed.
