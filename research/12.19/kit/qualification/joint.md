# Independent calculation of the joint observation

From the kit directory, run `python -ISB qualification/joint.py`. The script uses only the standard library. It reads both exported requests and reports from `examples`, checks their digests and verifies that only the limit and decision vary in the experiment. It writes its results to standard output. The two reports use the same two rules, so each rule is checked once. This is a second calculation within the project. External replication and field validation remain open.

## Observation and population

The four leaves have assigned indices $(0,0,1,1)$ and alternative decisions $(1,0,1,1)$. Independently at each position, the channel reports the assigned index with probability $4/5$ and its complement otherwise. The score decoder is $(1/4,3/4)$. The program recomputes squared score loss for the fixed fitted head. The intervention instead uses binary error. It substitutes the alternative only on a call to a position whose reported and assigned indices disagree.

For each disagreement pattern, the program reconstructs the priority instruction by summing over all nonempty sets of marks. A position is marked with probability $4/5$ on disagreement and $1/5$ otherwise. Selection is uniform among marks, followed by retention with probability $1/[2(1-(17/25)^5)]$. The linear rule calls position $i$ with probability $(24+9e_i-\sum_{j\ne i}e_j)/250$, where $e_i$ is its disagreement indicator. Unused mass gives the skip probability.

For every assigned vector $g$, message vector $z$ and instruction $o$, the script multiplies the five message probabilities by the instruction probability at $g\oplus z$. It compares both joint masses for each directed change of one assigned bit. This gives $32\times5\times32\times6=30{,}720$ comparisons per rule. A change within a leaf group preserves these masses. The program also checks that the reported witness attains the maximum. Final answers and logs lie outside this observation.

## Risk and the strict lower bound

Risk averages five independent draws with replacement from the 200 artificial cases. The two assigned indices have equal mass. Let $a,b$ be focal call probabilities conditional on disagreement and agreement, respectively. The script obtains both by pooling full transcript probabilities. Let $c$ be the mean call probability and $X$ the primary binary loss. The population gives

$$
\mathbb E[(X-1/5)\mathbf 1_{\{e=0\}}]=-152/1000,\qquad
\mathbb E[(X-1/5)\mathbf 1_{\{e=1\}}]=158/1000.
$$

For instructions depending only on disagreement, strict uncalled error below $1/5$ requires $152(1-b)>158(1-a)$. Capacity $c=(a+4b)/5\le1/10$ ensures $a<1$. The event that the focal message equals a specified bit and that position is uncalled has likelihood ratio $4(1-b)/(1-a)$ between the corresponding assigned bit and its complement, after averaging the other positions. A pointwise ratio bound also holds after averaging. Hence any successful ratio must exceed $79/19$. The linear rule attains $21/5$. The smallest feasible ratio remains open.

For the instruction alone, three of the four eligibility maps give nonpositive gain. With disagreements eligible, $a\le4b$ and capacity imply $a\le1/4$. The uncalled slack $[152(1-b)-158(1-a)]/1000$ is at most $3/125$, attained by the priority rule with all other slacks at least as large. This proves nominal optimality for that instruction problem. Head fitting, reference perturbations and software provenance have separate checks.
