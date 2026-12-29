# Necessary conditions for a private intervention

The [screen](../source/src/certhead_unified/screen.py) can establish exclusion on a finite register without optimizing an instruction. A result of `unresolved` leaves open whether any rule succeeds. The screen provides no positive certificate, prediction, privacy budget or operating permission.

The following commands start at the root of the software archive. The first compares a case against the necessary conditions. The second gives the full decision and supporting evidence. The third independently checks the sharp global limit using integer and rational arithmetic.

```sh
python -ISB run.py screen counts/tie.json
python -ISB run.py assess counts/tie.json
python -ISB proof/short.py
```

The Python call `certhead_unified.screen(data)` accepts a bare `certhead.counts.review/1` object. The result identifies that input by its digest and reports derived counts. Those summaries can themselves disclose information. Only artificial public registers should be used. The privacy statement covers a fixed instruction law under replacement of one eligibility bit. It excludes the fitting procedure and review files.

## Assumptions

A register contains $n$ equally weighted cases with two answers per case. Exactly one catalogue entry is correct. Each of two signals maps to an eligibility bit. The four maps are denoted by their two bits in signal order. Each invocation uses five independent draws with replacement. A symmetric instruction selects at most one position or skips. The probability of any call is at most $3/4$ on each batch, and the mean rate per position is at most $1/10$. The total probability of a call increases weakly with the number eligible. In a batch containing both groups, eligible positions have at least the priority of ineligible positions. Each instruction, including skip, has likelihood ratio at most four in either direction under a single change of eligibility.

An eligible call is timely and replaces the primary answer. An ineligible call retains the primary answer but incurs its charge. Error must be strictly below $1/5$ overall and among uncalled positions. Each error costs one. A primary evaluation costs $0.01\lambda$ and an alternative evaluation costs $0.02\lambda$ for $0\le\lambda\le1$. The intervention uses the primary, adds $0.004$ per case and pays for every call. It must strictly improve on each procedure alone at all prices.

## Call rates and saving

Let $j$ denote the number eligible under a particular map, $u=j/n$, and $a,b$ the call probabilities conditional on eligible and ineligible status. For an absent group, the rate is the hypothetical rate under the same distribution of companions. Write $c=ua+(1-u)b$. With $k$ eligible positions let $p_k,q_k$ denote the selection probabilities per eligible and per ineligible position and $C_k$ total use. Priority, monotonicity and privacy give

$$
q_k\le C_k/5\le C_{k+1}/5\le p_{k+1}\le4q_k,\qquad 0\le k\le4 .
$$

Averaging over the same four companions gives $b\le a\le4b$. Hence $b\ge c/(1+3u)$ and $a\le4c/(1+3u)$. At $c=1/10$, the latter gives the greatest possible eligible rate $A=2n/[5(n+3j)]$.

A correction has a wrong primary and a correct alternative. A harm has a correct primary and a wrong alternative. Let $G_1$ count eligible corrections minus eligible harms. Saving against the primary at the most adverse price requires $aG_1/n>0.004+0.02c$. This implies $c>0$ and

$$
G_1/n>(0.004/c+0.02)(1+3u)/4\ge0.015(1+3u).
$$

Define $w=n+3j$ and $m=\lfloor3w/200\rfloor+1$. Every allowed reference assignment must have $G_1\ge m$, and thus at least $m$ eligible corrections. This integer condition explains the `minimum_gain` field. Equality with the original saving threshold fails.

## Shared errors

Let $D$ be the number of cases with two wrong answers, identical or different. The primary must err on at least $D+m$ cases. If there are $h$ eligible corrections, the final error fraction is at least $[D+(1-a)h]/n$. Consequently $D<n/5-(1-A)m$.

The uncalled primary error mass is at least $(1-b)(D+m)/n-(a-b)u$ because no more than $j$ primary errors can be eligible. The uncalled error limit therefore requires

$$
(D+m)/n<0.2+0.8(c-b)/(1-b)\le0.2+0.8u/(3+10u).
$$

The last inequality follows by minimizing $b$ at fixed $c$ and then maximizing $c$. In integer form the two necessary tests are

$$
5wD<nw-(3n+15j)m,\qquad 5(3n+10j)(D+m)<(3n+14j)n.
$$

For integers $P,Q$ with $Q>0$, the greatest integer satisfying $QD<P$ is $\lfloor(P-1)/Q\rfloor$. The smaller upper limit from these tests is `shared_ceiling`. A value of $-1$ means that even zero shared errors cannot satisfy the tests or that $m>j$. The `size_ceiling` maximizes these upper limits over $0\le j\le n$, including counts that the given signals cannot realize. It is a necessary upper bound for that size, without an assertion of attainability for every size. A scan uses $n+1$ integer calculations and a fixed amount of working storage.

Over sizes 1 through 5,000, `finite_ceiling` is the sharp fraction $342/1801$ with recorded references fixed. To reproduce the [short proof](short.py), first substitute the strict lower bound on corrections into both error tests. Then $D/n$ lies strictly below both $f(u)=0.191-0.045u$ and $g(u)=0.185+0.8u/(3+10u)-0.045u$. Their smaller value is maximized at $U=9/370$ with value $M=14053/74000$. The tangent of the concave function $g$ at $U$ and the line $f$ constrain any putative fraction of at least $342/1801$ to a narrow interval of eligible fractions. Exact enumeration leaves 138 triples to test. The [record](short.json) supplies both attaining witnesses and their positive slacks. [Earlier controls](results.json) include the additional-error example and the 5,000-case boundary. The bound remains necessary at positive allowances by nesting, without the same assertion of sharpness.

## Adverse reference assignments

At most $r$ reference answers may change independently, keeping all proposed answers and signals fixed. Each correct agreement can become a shared error. If there are at least three catalogue entries, an unequal pair with one correct answer can also become a shared error. In the binary case such a pair must retain one correct answer. With $B$ correct agreements, `worst_shared` is therefore $D+\min(r,B)$ for a binary catalogue and $D+\min(r,n-D)$ otherwise.

Let $h$ be the eligible corrections, $H$ the eligible harms, and $L$ the eligible cases where two different answers are both wrong. Changing a correction to a harm reduces gain by two. Changing a shared error with distinct answers to a harm reduces it by one. All remaining cases have no possible reduction. With $t=\min(h,r)$, the exact `worst_gain` is $h-H-2t-\min(r-t,L)$. The two worst assignments need not coincide. The requirements must hold under both.

Two additional tests use only the original references, which remain allowed at every $r$. Let $X$ be total primary errors and $G$ total corrections minus harms. If $G_1>0$, the overall error slack and the saving against the alternative increase with $a$. They therefore require $n/5-X+AG_1>0$ and $AG_1-G-n/250>0$, respectively. Both are checked using integer arithmetic. If $G_1\le0$, the primary saving already fails.

## Interpreting the reasons

| Reason | Failed necessary condition |
|---|---|
| `no_possible_shared_count` | Too few eligible cases or no nonnegative shared count meets both bounds |
| `shared_errors` | Some allowed reference assignment exceeds the map's integer limit |
| `primary_saving` | Worst eligible gain is below the minimum |
| `overall_error` | Even the greatest eligible rate cannot give nominal overall error strictly below the threshold |
| `alternative_saving` | Even the greatest eligible rate cannot yield positive nominal saving against the alternative |

A single failure excludes a map. Only failure for all four maps yields `family_excluded`. Otherwise the result is `unresolved`. In particular, meeting separate necessary inequalities does not exhibit one set of rates that meets all four requirements on all allowed assignments.

The [tests](../source/tests/test_screen.py) enumerate all 449 count tables of one to three binary or ternary cases, at every allowance. Across 1,669 table and allowance pairs, explicit reassignment checks the worst shared count and all four worst gains. A separate seeded set contains 84 artificial tables. The full finite optimizer confirmed all 55 exclusions. Of the 29 unresolved cases, 23 were feasible and six infeasible. These observations check the implementation on chosen tables and give no estimate of operational prevalence.
