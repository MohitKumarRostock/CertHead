# Mathematical specification for finite decision review

## Observations and rates

For each case the two procedures give fixed answers in a common finite catalogue. Exactly one answer is correct. A signal $s$ is zero or one. A mask is the ordered pair of eligibility values for the two signals. Five independent uniform draws with replacement form a batch. A symmetric randomized instruction selects at most one position or skips. A call is timely. On an eligible call the alternative replaces the primary answer. An ineligible call incurs the charge and retains the primary answer.

With $k$ eligible positions, eligible and ineligible per-position call probabilities are $p_k$ and $q_k$. Eligible positions have at least as much probability whenever both types occur. Total call probability $C_k$ is nondecreasing in $k$ and is at most $3/4$. With the rule fixed and randomness hidden and fresh, each of the six outputs must have probability at most four times its probability under a change of one eligibility bit in either direction. The only observable covered is the position or skip. This bound does not cover fitting the rule, releasing counts, repeated users, scores, answers, timing or application logs.

For $0\le k\le4$, priority, monotonicity and privacy imply $q_k\le C_k/5\le C_{k+1}/5\le p_{k+1}\le4q_k$. Let $u$ be the eligible fraction. Averaging over four companions gives focal probabilities $a$ for eligible and $b$ for ineligible positions. The region $0\le b\le a\le4b$ with mean $c=ua+(1-u)b\le1/10$ has vertices $(0,0)$, $(1/10,1/10)$ and $(4v,v)$, where $v=1/[10(1+3u)]$.

The first vertex skips. The second assigns each position probability $1/10$. At the third, independent marks occur with probabilities $4/5$ for eligible and $1/5$ for ineligible positions. Select uniformly among marked positions if any and retain the call with probability $(1/2)/(1-[(4-3u)/5]^5)$. This factor is less than $3/4$. It makes the average batch call probability $1/2$. Conditional on a focal mark, selection averages over the same companions for either focal type, so the focal ratio is four. The change of one mark has probability ratio at most four for presence and absence. Random selection and retention preserve the bound at fixed parameters. Mixtures realize all points. The optimizer reconstructs and checks the law for the two reported rules at the requested allowance, including all 960 directed probability comparisons per rule.

## Requirements

For a proposed assignment, let $X_j$ be the sum of primary errors in eligibility group $j$, and let $G_j$ be primary errors minus alternative errors there. Let $n$ be the number of cases. Error costs one. Direct primary and alternative use cost $0.01\lambda$ and $0.02\lambda$, where $0\le\lambda\le1$. Intervention adds $f=0.004$ per request. The four slacks must be positive.

$$
\begin{aligned}
 S_1 &= 0.2-(X_0+X_1-aG_1)/n,\\
 S_2 &= 0.2(1-c)-[(1-b)X_0+(1-a)X_1]/n,\\
 S_3 &= aG_1/n-f-0.02c,\\
 S_4 &= [-G_0-(1-a)G_1]/n-f.
\end{aligned}
$$

The second is the slack for the conditional error without a call multiplied by the probability of no call. The last two are savings against each procedure used alone at its adverse price endpoint. The primary comparison is worst at one. The alternative comparison is worst at zero since its slope is $0.01-0.02c>0$.

## Why the counts suffice

A pair of errors has values in $\{0,1\}^2$. If predictions agree, the attainable pairs are $(0,0)$ and $(1,1)$. A disagreement permits $(0,1)$ and $(1,0)$, plus $(1,1)$ if a third answer exists. The five categories retain the observed pair and its attainable set. The original pair costs zero changes. Any different attainable pair costs one. Spending a change to leave the pair unchanged cannot improve an adversary with an upper budget. Within a signal and category, any reassignment of pairs to cases preserves the four slacks. Thus each register realizing the counts gives exactly the same attainable aggregate losses and change costs in the sense of minimum required changes. This argument may fail with class-specific losses, different case weights or linked changes.

## Calculation and thresholds

For each rule $t$ and allowance $r$ let $M_r(t)$ be the smallest slack over all four requirements and all reference assignments changing at most $r$ cases. Different requirements can have different adverse assignments. Let $L_r$ maximize this value over the four masks and their triangles. Let $T$ be all rules attaining $L_0$. The output columns are the minimum and maximum of $M_r$ over $T$, followed by $L_r$. A first failure is the least integer at which the corresponding value is nonpositive. All three functions decrease weakly because the assignments are nested. With all primary responses wrong, calls can correct at most a tenth on average. Hence the three failures occur by $n$.

The optimizer groups the cases by their decrease in each slack. For the overall error it visits correct agreements and ineligible harms first. Eligible harms follow, then eligible corrections when a third answer exists. For the uncalled error, the primary successes are visited in order of increasing call rate. For the comparison with the primary procedure, eligible corrections precede eligible disagreements with both answers wrong. For the comparison with the alternative, ineligible harms precede eligible harms, followed by the two groups of disagreements with both answers wrong in the same eligibility order. The ordering holds over the entire triangle since $a$ is at most $2/5$. Each list stops after the allowed changes or after all positive reductions have been used. The four lists can describe different adverse assignments.

Each worst slack is a minimum of affine functions of the rates, hence concave. The [separate checker](../checker/README.md) compares the slack at a strict interior point with the affine interpolation through its three vertex values. Equality implies the interpolation is exact everywhere. Indeed any strict excess could be combined with another point to represent that interior point, contradicting equality by concavity. The calculation stops on failure of this check.

The assessment uses linear inequalities in triangle mixture coordinates. Eliminating the two coordinates gives the highest common margin. Imposing each recorded slack at least $L_0$ gives the entire maximizing polygon for each attaining mask. It may be a segment or a point. The lowest robust margin over that set occurs at some vertex by concavity. The highest follows by a second elimination with the additional recorded constraints. The rule chosen among tied solutions need not be unique. The reported mixture is one witness. Failing cases report a diagnostic optimum only.

## An exact negative control

In the tie illustration the favorable eligibility choice is signal one. Multiplying slacks by 850, the recorded second and third slacks are $8-9a+b$ and $72a-8b-17/5$. The weighted mean with weights $8/9,1/9$ is $101/15$. Both attain this upper bound along the feasible segment $9a-b=19/15$ between $(76/525,19/525)$ and $(71/486,13/270)$. The other two slacks are larger. Other masks have no positive eligible gain.

With seven changes the worst uncalled slack times 850 on this segment is $101/15-7(1-b)$. The two endpoints give opposite signs. At eight changes the same slack for any rate with signal one eligible is $9(b-a)\le0$. Rates $a=b=17/240$ attain minimum zero. The strict criterion excludes the family. These values are exact arithmetic checks for an implementation.
