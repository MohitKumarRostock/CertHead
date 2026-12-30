<a id="independent-review-of-a-private-intervention"></a>

<a id="what-can-a-request-for-help-reveal"></a>

# Independent assessment of privacy, risk and cost

A service normally obtains answers from a primary source. For each batch of five requests, it may consult a second source for at most one request. This **intervention** can change both the probability of failure and what an observer learns about the availability of the primary answer. Each consultation of the second source is called a **call**.

The exercise examines the decision rule in CertHead v2.2.0 under synthetic assumptions. All calculations can use exact fractions and require no software installation.

<a id="record-before-comparison"></a>

<a id="what-should-an-independent-reviewer-record-first"></a>

## Independence of the assessment

Before starting, the reviewer records the date, method, any connection to the project and which results are already known for each question. The reviewer retains a dated local copy of the reasoning, decisions and uncertainties before consulting the solution, checking program or software output. A separate note records any subsequent disagreements.

<a id="population-and-rule"></a>

<a id="how-does-the-service-choose-among-five-requests"></a>

## Request population and selection rule

The five requests are independent. Each **position** in the batch represents one request. The two sources are called the primary and the alternative. An available answer is always correct. Let *S* equal 1 if the primary answer is absent and 0 otherwise. Let *T* equal 1 if the alternative answer is absent and 0 otherwise.

Each request belongs to one of two groups. Within each group, the probability that a given source lacks the answer is *m* = 1/8 for either source. The probability that both sources lack the answer in group *i* is *gᵢ*, with 0 ≤ *gᵢ* ≤ *G*. The upper limit *G* applies to both groups. The joint distribution of *S* and *T* within each group remains fixed while the proportion of requests from group 2 varies over [1/4, 3/4]. All five requests use the same mixture.

Each position sends a randomized report. It gives the true value of *S* with probability 4/5 and the opposite value otherwise. The random draws are independent of the requests and of one another. A report of 1 is positive and a report of 0 is negative.

The instruction identifies one position for a call or specifies that no call is made. For a positive report, the probability of selection depends on how many of the other four reports are positive, as shown in the table. A negative report has one quarter of the corresponding selection probability. The five possible selections are mutually exclusive. The remaining probability corresponds to no call.

| Other positive reports | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Selection probability | 781/2560 | 499/2560 | 376/2560 | 304/2560 | 256/2560 |

All calls arrive on time. If the selected position has a positive report, the service uses the alternative source even if its answer is absent. For a selected position with a negative report and for all unselected positions, the service uses the primary source. A missing answer from the source used counts as one failure.

<a id="disclosure-and-performance"></a>

<a id="what-must-the-rule-achieve"></a>

## Privacy, performance and cost requirements

**Privacy.** Two possible lists of five primary absence indicators differ at exactly one position. For any event the recipient can observe, compare its probability given one list with its probability given the other. The **privacy factor** is the smallest upper bound on these ratios over all such pairs, events and directions of comparison. An event impossible under both lists imposes no restriction. The permitted factor for one decision is at most 17/8.

**Performance.** For a position chosen uniformly among the five, let *c* be the probability that it receives a call and *F* the probability that the chosen source fails to supply an answer. The service predicts primary failure with a score of 1/4 for a negative report and 1/2 for a positive report. The mean squared difference between that score and *S* must be at most 1/5. Both *F* and the failure probability conditional on no call at that position must be strictly below 1/5.

**Cost.** The table gives expected costs per request in units of the cost assigned to one failure. The price multiplier *λ* ranges over [0, 1]. The additional fee *d* per call is initially zero.

| Procedure | Expected cost |
|---|---|
| Primary alone | *m* + *λ*/100 |
| Alternative alone | *m* + *λ*/50 |
| Intervention | *F* + *λ*/100 + *λc*/50 + 1/250 + 1/2000 + (1/200 + *d*)*c* |

The intervention must cost strictly less than each source used alone for every price multiplier. A pair of group distributions qualifies if all performance and cost requirements hold for every allowed group share.

Failure of the privacy requirement gives the decision **excluded**. When privacy holds, the decision depends on which permitted pairs of group distributions qualify. If all pairs qualify, the decision is **supported**. This is called uniform support. If some but not all qualify, the decision is **unresolved**. If none qualify, the decision is **excluded**.

<a id="questions"></a>

<a id="questions-for-the-reviewer"></a>

## Questions for independent assessment

1. What is the smallest possible privacy factor when the recipient sees only the instruction? How does the factor change if the recipient also learns which source was used at the called position, even if that source had no answer? A skip reveals nothing further. For each observation, give an upper bound and an event attaining it.
2. How do *c* and *F* depend on the two group distributions and their mixture? Do all three performance requirements hold for each upper limit below?
3. With only the instruction visible, what is the decision at *G* = 1/16 and at *G* = 3/40? What is the exact boundary for uniform support? Does equality qualify? Which compatible pairs of group distributions illustrate each outcome?
4. At *G* = 1/16, what additional fee *d* removes uniform support? What is the decision at that fee, at *d* = 1/100 and at zero additional fee with the supplying procedure visible?

The conclusions apply to these synthetic assumptions. The report should identify which claims would require additional evidence if an available answer could be incorrect or a call could arrive late.
