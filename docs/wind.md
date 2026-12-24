# Industrial case study

**Can an operator estimate current power when a turbine meter reading is delayed?** The La Haute Borne study uses wind speed and direction to estimate active power in the same ten-minute interval. The service clock and label delays are simulated. It does not forecast wind or control a turbine.

## How the records were used

The [OpenOA example](https://openoa.readthedocs.io/en/latest/examples/01_utils_examples.html) supplies historical records from four ENGIE turbines in France. CertHead converted timestamps to UTC and defined a record by its turbine and timestamp. Of 420,480 source readings, 96 ambiguous duplicates and 2,569 readings with missing inputs were excluded. A further 17,732 observations were outside the assigned roles.

| Role | Period | Records |
|---|---|---:|
| Public reference | January–April 2014 | 69,054 |
| Privacy-preserving screening | May–June 2014 | 34,994 |
| Privacy-preserving training | July–August 2014 | 35,712 |
| Five privacy-preserving assessments | September 2014–November 2015 | 258,392 |
| Separate service requests | September 2014–December 2015 | 1,931 |

The encoder outputs sine and cosine of wind direction and the observed speed. The comparator uses direction and outputs 400 or 560 kW. The 12 candidates use speed intervals separated at 5 and 7.7 m/s. The difference between methods includes a change of inputs. It cannot isolate the benefit of privacy-preserving training alone.

## What changed the decision?

| Assessment | Labeled rows | Head | Result | Reduction in expected squared error |
|---|---:|---:|---|---:|
| Sep–Nov 2014 | 51,754 | 6 | Certify | 40.30–46.32% |
| Dec 2014–Feb 2015 | 50,960 | 6 | Renew | 28.57–31.57% |
| Mar–May 2015 | 51,865 | 0 | Replace | 28.88–33.18% |
| Jun–Aug 2015 | 51,791 | 0 | Renew | 28.51–33.53% |
| Sep–Nov 2015 | 52,022 | 0 | Renew | 32.61–36.20% |

The selected head passed all nine checks in each period. Head 6 also qualified on every later cohort. Head 0 saved at least 104.37 and 46.26 additional expected cost units per 1,000 records relative to head 6 in periods 2 and 3. Both exceeded the switching threshold of 1. The service changed heads without retraining.

**Why this cost comparison matters.** The study clips power to 0–1,600 kW. The illustrative review threshold is 800 kW, so the comparator never requests review. A miss costs 5 units, a false alarm costs 1 and each review costs 0.1. These values reflect a scenario. No site supplied those costs or confirmed actual savings.

## What happened during the delay?

The service sampled one rotating turbine at four fixed UTC times per day when available. These identities were excluded from central assessment. Before certification, 370 requests were withheld. A 95-day authorization expired on 6 June 2015. The third batch arrived on 15 June after a planned 14-day delay, leaving 36 further requests unanswered.

The replay issued 1,525 messages, or 97.69% of the 1,561 requests after initial approval and 78.97% overall. Each symbol was recorded before its outcome arrived 48 simulated hours later. There were 377 review flags. Matching all outcomes establishes ordering. It does not measure the accuracy of the individual service predictions.

The head selected in each of the first four periods also passed all nine checks on the immediately following cohort. Some early readings in each batch predate the previous authorization. There is no subsequent full cohort for the final 116 service requests. Read [the limits](limitations.md) before using these figures.

## Inspect the replacement decision

In the third assessment, heads 0, 6 and 8 qualified. The table shows the results for head 0 on those 51,865 records. The display rounds each interval outwards. The software compares exact endpoints.

| Certificate | Head 0 in March–May 2015 | Requirement |
|---|---|---|
| Prediction risk | 0.048616–0.051105 | At most 0.10 |
| Excess risk | 0.001870–0.002417 | At most 0.01 |
| Central privacy | ε ≤ 1, δ = 0 | ε at most 1 |
| Input privacy | ε ≤ 2, δ = 0 | ε at most 2 |
| Recall | 82.17–83.73% | At least 70% |
| False positive rate | 12.92–13.10% | At most 20% |
| Risk reduction | 28.88–33.18% | At least 5% by paired margin |
| Expected savings per 1,000 | 433.95–445.81 units | Strictly positive |
| Expected reviews per 1,000 | 225.60–228.43 | At most 450 |

The savings interval here compares head 0 with the **public benchmark**. The lower bound of 46.26 above compares the same head with the **incumbent**. Only the second comparison contributes to the two-period switching rule.

## Would a stricter operating policy have changed the decision?

An [internal retrospective study](evidence.md#five-completed-industrial-cohorts) tested each score interval and a separate 100-input review window. All five periods would have stayed on hold under those added conditions. The screen used previously released statistics and left every original decision intact. The low-route test was deliberately demanding. No site staffing outcome was measured.

## Reproduce the evidence

Open the [interactive wind study](https://mohitkumarrostock.github.io/CertHead/explorer.html) or run `python -m certhead verify`, then `python -m certhead report --out wind.html`. The [verification guide](verification.md) explains the original experiment, identifiers and offline checks. CertHead 2.1.0 reuses the recorded numerical evidence from version 2.0 without repeating the privacy-preserving releases.
