# CertHead · Public evidence replay

This module reproduces **three recorded laboratory decisions** and descriptive results from a separate retrieval study. It uses fixed public outcomes, the original referral draws and the original approval draws. Reproduction leaves the recorded decisions unchanged. It contains no model weights, document text, customer data or external service calls.

## Offline reproduction

From this directory, run the following commands with Python 3.12 and the standard library. No installation is required.

```sh
python3 -IB replay.py
python3 -IB replay.py --json
python3 -IB test_replay.py
```

The first command prints a short report. The second includes every comparison, both weighting schemes and the intermediate probabilities for these **public simulations**. The third runs ten tests. All inputs are read relative to the script. The programs leave the records unchanged. Exit status zero means that the replay checks succeeded, regardless of whether an assessment approved a service.

## What the results mean

The laboratory model retains the answer locally. An external coordinator would observe only a binary review instruction in a fixed anonymous slot. No live coordinator was tested. An incorrect or unresolved answer without review counts as a failure. Workload is the fraction reviewed. Risk is the fraction of unreviewed requests that fail. The design limits are 20% workload and 5% risk. The experiments do not measure eventual correctness after human review.

| Experiment | Requests | Reviews | Failures without review | Recorded result |
| --- | ---: | ---: | ---: | --- |
| 11.8 · Verified RFC date with local citation | 1,000 | 160 | 17 | Approved under the specified simulation |
| 11.10 A · MiniLM, workload and risk | 2,000 | 387 | 37 | No approval |
| 11.10 B · MiniLM, workload, risk and savings against both alternatives | 2,000 | 358 | 38 | No approval |

**Phase 11.10.** MiniLM is a sentence encoder. Term frequency–inverse document frequency (TF–IDF) weights matching words and character sequences. The 1,733 requests specify the manual revision, product scope and exact task in 61 public Toro manuals. The reference requires all matching summary positions, consistent intervals and the complete matching procedure sections. The verifier already has the exact structural index. Restricting the candidate to its five highest ranked sections can lose answers. It cannot improve on that direct index under this rule.

| Fixed procedure | Correct admissions | Expected review | Failure given no review | Illustrative cost |
| --- | ---: | ---: | ---: | ---: |
| MiniLM | 1,539 | 18.58% | 2.75% | 0.6336 |
| TF–IDF | 1,556 | 17.90% | 2.49% | 0.5876 |
| Direct index | 1,620 | 15.35% | 1.54% | 0.4143 |

The table gives equal weight to each task. Giving equal weight to each of the 61 manuals raises MiniLM workload to 20.29%. The two assessments used independent simulated draws with replacement with equal probability for each task and manual pair. Assessment A did not provide sufficient statistical evidence at its realized workload. In B, the two cost comparisons favored the alternatives. The exact register and the statistical decisions answer different questions. The 4,000 draws can repeat the same tasks.

**Phase 11.9.** A separate study removed structural links in 35 held-out Toro manuals and asked for all matching schedule entries. The conventional matcher recovered 467 of 577 exact sets. Adding MiniLM recovered 462. On the AskUbuntu question retrieval benchmark, MiniLM found a related first citation on 137 of 200 questions, compared with 104 for TF–IDF. These results concern table recovery and question similarity. They do not establish safe maintenance advice or issue resolution. No approval was drawn.

The **minimum attainable risk** is the lowest failure probability among unreviewed requests when the review rule knows which proposals are wrong. The proposals remain fixed. The rule must meet the stated privacy condition and send at most 20% of requests for review in expectation. For an error fraction $q$ strictly between zero and one, set $W=0.20$ and $R=7.38$. The maximum referral probability on errors at full workload is

$$
u=\min\left(\frac{WR}{1+(R-1)q},\frac{W+(1-q)(R-1)}{q+R(1-q)}\right).
$$

The minimum risk is $q(1-u)/(1-W)$. This comparison assumes deterministic error groups on the protected register. If a generator is stochastic, privacy for the input alone need not impose the same bound on its realized error groups.

**Phase 11.8.** The approved laboratory service retrieved a publication month and year from a fixed RFC Editor index. Issued numbers were equally likely and one of four specified retrieval faults occurred with total probability 8%. The verifier repaired the generated proposal or withheld it. Direct extraction gave the same outcomes. The reference was another representation from the same publisher. The approval applies only to this restricted endpoint and fault model.

## What is reproduced

The replay starts from the archived numeric outcomes. It does not repeat retrieval, model inference, source parsing or independent adjudication. Digests protect against accidental changes. They cannot establish a timestamp or the validity of a reference. The data come from the CertHead laboratory records of 28 December 2026.

| Directory under `data` | Contents and provenance |
| --- | --- |
| `11.10` | Byte copies of `evidence/cases.csv`, `tape.json` and `decision.json` from the Phase 11.10 study. The program checks task uniqueness, five-section cutoffs, direct eligibility and recorded integrity challenges. It reconstructs the two decisions before comparing them with the archived results. |
| `11.9` | Aligned hit and withholding indicators derived from the test rows of `evidence/predictions.csv` and `support/ranks.csv`. The fixed private cutoffs are from `evidence/metrics.csv` and `support/results.csv`. The JSON includes all four original digests. Each position identifies the same request across methods within a task. |
| `11.8` | Byte copies of `study/draws.json`, `evidence/lab.csv` and `evidence/public_draw.json`. A lossless representation of `evidence/census.csv` lists the omitted numbers from 1000–8999 and the five outcome rows common to each issued number. The reconstructed 39,400 rows are checked against the original digest. |

In 11.10, `doc` and `q` identify a manual and one-based task position. `depth_m` and `depth_l` give the last required section rank for MiniLM and TF–IDF. Zero denotes an ineligible task. G and R denote correct admission and rejection. The tape gives a zero-based row index and a referral integer from 0 to 1,844. A prefix of 256 random bits determines each approval because its entire interval lies on one side of the exact threshold. Ambiguity stops the replay.

In 11.9, a hit precedes withholding. The schedule indicators compare the selected and required sets of row positions. The support indicators use the recorded top-one relevance mark. Each withheld indicator records a confidence strictly below the fixed cutoff. Invalid generated selections are always withheld. The schedule keys `tfidf`, `lexical`, `dense`, `augmented` and `flan` identify TF–IDF, a supervised conventional matcher, the encoder alone, the matcher with MiniLM and a FLAN-T5-small selector. The support keys identify TF–IDF (`lexical`), MiniLM, BM25 and a score average (`hybrid`).

In 11.8, each draw contains an issued-number index, a roll in 0–99, a fault type in 0–3 and a referral integer. A roll below eight triggers the fault. The final approval uses the original integer sampled uniformly below the denominator of the exact approval probability. No new integer is drawn.

## Calculations and privacy boundary

The referral probability is $4/5$ after rejection and $40/369$ after admission. For either output, the likelihood ratio across states is at most 7.38. For population rejection mass $z$ and incorrect admission mass $b$, let $t=4/5$ and $f=40/369$. Then workload is $w=tz+f(1-z)$ and unreviewed failure mass is $m=(1-t)z+(1-f)b$. The program computes risk $m/(1-w)$ and cost $w+20m$. The cost model assigns one unit per review and twenty per unreviewed failure. It excludes extra computation, review quality, latency and editorial work.

The offline assessment uses a separate binary decision. Each workload and risk component is an interpolated geometric binomial test of size .05. Risk uses the realized unreviewed count as its denominator and assumes an exact structural reference. For B, the paired score is comparator cost minus candidate cost, averaging over the known referral probabilities. The product test retains the original three-state cost range, including incorrect admissions even though the recorded service had none. The decision uses the minimum of the component probabilities. Integer and rational operations determine every bit. JSON represents rates and mean differences as fraction strings and displays conditional probabilities as rounded numbers. These conditional probabilities describe individual samples and are distinct from prospective power.

The offline guarantee covers **one** bit under replacement of one complete assessment row, with likelihood ratio at most $8/3$. The false approval bound of .05 applies to one fixed assessment under the specified independent sampling law. It supplies no simultaneous error guarantee over the separate studies. The online bit and offline bit have different protected units. Timing, identity, queue activity, answer text, source changes and repeated disclosures require their own analysis.

The public records include internal counts, intermediate probabilities and random draws solely to permit reproducibility. Publishing these details in a confidential assessment would exceed the stated privacy boundary. This module cannot authorize a deployment or establish a buyer's savings.
