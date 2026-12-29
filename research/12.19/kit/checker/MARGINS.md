# Checking finite decision margins

This program checks a mathematical claim about an externally specified table of counts. It uses only the Python standard library. The checker was implemented separately from the program that produces the proof. The two programs share a mathematical specification. The comparison is internal to the project.

## Use

From the directory containing `verify.py`, the following command checks two UTF-8 JSON files. Each file may contain at most 1 MiB.

```sh
python -ISB verify.py INPUT.json PROOF.json
```

The program uses no network operations and writes no files. Successful verification prints a JSON receipt and exits with status zero. A negative mathematical conclusion can be verified successfully. An inconsistent claim or malformed document yields a nonzero exit status without a receipt.

The input should come from a trusted source independent of the proof. The receipt identifies both parsed records by the SHA-256 digest of compact JSON with sorted keys, ASCII escapes and no whitespace between tokens. This identifies content relative to a known reference. It establishes neither authorship nor the validity of the underlying observations. A different ordering of JSON object keys produces the same identity.

## Scope of the claim

The register contains equally weighted pairs of primary and alternative predictions, each with a binary signal available before a call and one recorded correct response. The response catalogue has size $q$. For each signal, the five counts describe both predictions correct, the same wrong prediction, correction by the alternative, harm from substitution, and two different wrong predictions. The final count vanishes when $q=2$. At most $r$ recorded references may change to any other response. Predictions and signals remain fixed.

A mask maps the two signals to eligibility bits. Let $u$ be the fraction eligible. Write $a$ and $b$ for the call probabilities of an eligible and an ineligible position. The permissible rates satisfy $b \le a \le 4b$ and $c=ua+(1-u)b \le 1/10$. The first two inequalities imply $b\ge 0$. The specification adopts this triangle for the symmetric private instruction with five independent uniform draws with replacement. The program checks margins conditional on that region. It does not inspect a realized instruction table, a random number generator, model outputs, observer access or a service implementation.

Let $n$ be the number of cases. For eligibility group $j$, $X_j$ counts primary errors and $G_j$ is the number of primary errors minus alternative errors. The smallest slack over four criteria and all permitted assignments is $M_r$. The four slacks are

$$
\begin{aligned}
S_1&=1/5-(X_0+X_1-aG_1)/n,\\
S_2&=(1-c)/5-[(1-b)X_0+(1-a)X_1]/n,\\
S_3&=aG_1/n-1/250-c/50,\\
S_4&=[-G_0-(1-a)G_1]/n-1/250.
\end{aligned}
$$

Let $L_r$ be the maximum of $M_r$ over all masks and rates. Let $T$ contain all choices attaining $L_0$. Over $T$, let $A_r$ be the minimum and $B_r$ the maximum of $M_r$. The receipt lists the three exact margins at the requested allowance in the order $A_r,B_r,L_r$ and their first nonpositive allowances in the same order. A zero margin fails a strict requirement. The receipt supplies no estimate of future risk, external attestation or operating permission.

## Mathematical checks

### Damage from changing a reference

The two losses are binary. Equal predictions permit loss pairs $(0,0)$ and $(1,1)$. Different predictions permit $(1,0)$ and $(0,1)$, and also $(1,1)$ when $q\ge3$. For each of the four criteria separately the checker evaluates the greatest possible decrease from one change in each count category. Each decrease is nonnegative because leaving the reference unchanged is allowed. The largest $r$ decreases, counted with multiplicity, give the exact total damage. Each case requires at most one change and changes can be made independently. Sorting at most ten groups suffices regardless of $n$.

### Affine description

For one mask, criterion and allowance the worst slack is a minimum of affine functions of $(a,b)$, hence concave. The checker computes its values at the three triangle vertices and their centroid. Writing $v=1/[10(1+3u)]$, the vertices are $(0,0)$, $(1/10,1/10)$ and $(4v,v)$. If the centroid value differs from the average vertex value the checker stops. Otherwise the affine interpolant is exact throughout the triangle. Indeed the concave function dominates its interpolant. Any strict excess could be combined with a point on the opposite boundary to give a strict excess at the centroid.

### Upper and lower bounds

For each relevant mask, the checker expresses each worst slack as $d+p a+h b$. An inequality on $(a,b,t)$ is stored conceptually as a row $(x,y,z,w)$ with $x a+y b+z t\le w$. The objective is to maximize $t$. The rows occur in this order.

| Rows | Coefficients |
|---|---|
| First three for every maximum | $(-1,1,0,0)$, $(1,-4,0,0)$, $(u,1-u,0,1/10)$ |
| Next four for $B_r$ only | $(-p,-h,0,d-L_0)$ from the four nominal slacks |
| Last four for every maximum | $(-p,-h,1,d)$ from the four slacks at $r$ |

For an upper bound, positive multipliers combine at most three rows to give coefficients $(0,0,1)$ and a right side no greater than the claimed maximum. Adding valid inequalities with these weights proves the bound for all feasible points. A feasible witness with exactly the claimed minimum slack gives the reverse inequality. Its slacks are checked by sorting the individual decreases directly.

Three rows suffice for a bounded optimum of this linear program. The objective vector belongs to the cone of active constraint normals. Otherwise separation gives a direction that respects all active inequalities and increases the objective, and a sufficiently small step respects the remaining strict inequalities. In three dimensions any conic combination with more than three nonzero terms has a linear dependence. Subtracting a suitable multiple of this dependence preserves nonnegativity and removes at least one term. All retained rows are still tight at the optimum.

### All original maximizers and first failures

The checker establishes $L_0$ first. It then intersects the triangle for each mask with the four nominal inequalities at level $L_0$. All pairwise boundary intersections that satisfy every inequality are retained. A bounded nonempty polygon has an extreme point, including when it is a point or a line segment. Thus masks with no feasible intersection can be excluded from the computation of $B_r$. The minimum of the concave function $M_r$ over each such polygon occurs at some vertex. Direct evaluation on these vertices establishes $A_r$ without a supplied minimizing witness.

All three margins decrease weakly with the allowance because reference sets are nested. The checker verifies each proposed first failure and its predecessor whenever one exists. It also checks allowance zero and the requested allowance. Thus the receipt certifies the transitions without computing every intermediate value.

## Record formats

The input has exactly the fields `format` equal to `certhead.counts.review/1`, `name`, `responses`, `counts` and `allowance`. The name begins with a lowercase ASCII letter and has at most 47 further lowercase letters, digits, underscores or hyphens. The integer response count is between 2 and 32. The two rows of five nonnegative integers give counts for signals zero and one. The total is between 1 and 5,000 and the allowance is an integer from zero through the total.

The proof has exactly the following fields.

| Field | Interpretation |
|---|---|
| `format` | `certhead.margin.proof/1` |
| `input_sha256` | Lowercase hexadecimal identity of the parsed input |
| `first_failure` | Three integer thresholds |
| `checks` | Object keyed by the required decimal allowances without leading zeros |
| `operating_permission` | Boolean false |

Each allowance has fields `A`, `B` and `L`. The first is a rational string. Each maximum has fields `value`, `mask`, `a`, `b` and `dual`. Values and rates use rational strings. The two digits of the mask specify eligibility for the two signals. The dual is keyed by all four masks for the family and exactly the nominal maximizing masks for the restricted maximum. Each entry is a list of one to three pairs of a zero-based integer row index and a strictly positive rational multiplier. Indices increase strictly.

All rational strings have at most 120 characters and must agree with Python's reduced fraction representation. For example, `"0"`, `"1"` and `"-1/250"` are valid. The checker rejects repeated object keys, unexpected fields, decimal numbers and booleans used as integers.
