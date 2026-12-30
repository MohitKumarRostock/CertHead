---
title: Why a qualifying model sometimes has to stop predicting
description: A simulation with historical wind measurements shows why a service changed models and withheld predictions when measured outcomes arrived late.
---

<a id="industrial-case-study"></a>

<a id="estimating-wind-turbine-power-when-meter-readings-are-delayed"></a>

<a id="model-selection-and-authorization"></a>

# Why a qualifying model sometimes has to stop predicting

A model passed all nine checks in every evaluation. Why did the service still withhold predictions for nine days? The answer depends on when measured outcomes became available.

The [nine prediction requirements](certificates.md) determine which models qualify on a set of records. To issue a prediction, the selected model must also have current authorization and an unused privacy allowance for that input. If the next evaluation comes too late, earlier permission can expire.

## Illustration with historical turbine measurements

The La Haute Borne study asked whether wind measurements could help estimate electrical power while an operator waited for a meter reading. Both describe the same ten-minute interval. The recorded measurements are historical. The timing of requests and delays in receiving the measured power are simulated. No prediction affected turbine control.

<a id="how-the-records-were-used"></a>

<a id="how-are-records-assigned-to-training-evaluation-and-inference"></a>

## Which readings went into each test?

A model that has seen the answers during training may look better than it is. The study therefore used separate records for screening, training, evaluation and simulated prediction requests. Screening asked whether a new model offered enough potential improvement over the reference model to justify training.

The [OpenOA example](https://openoa.readthedocs.io/en/latest/examples/01_utils_examples.html) provides measurements from four ENGIE turbines in France. The turbine and its timestamp in Coordinated Universal Time (UTC) identify each reading. Of 420,480 readings, 96 had ambiguous duplicate identifiers and 2,569 lacked inputs. The study excluded these readings and another 17,732 outside the sampling plan. The [source and attribution notice](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/THIRD_PARTY.md) describes the archive and how the study processed it.

| Use of the records | Period | Records |
|---|---|---:|
| Fit the public reference model | January–April 2014 | 69,054 |
| Screen for potential improvement | May–June 2014 | 34,994 |
| Train the candidate models | July–August 2014 | 35,712 |
| Evaluate the candidates in five periods | September 2014–November 2015 | 258,392 |
| Simulate requests for predictions | September 2014–December 2015 | 1,931 |

A fixed encoder converted each observation into three numbers, the sine and cosine of wind direction and the wind speed. The reference model used only direction and predicted either 400 or 560 kW. Twelve candidate models, called **prediction heads**, used only wind speed. Thresholds at 5 and 7.7 m/s divided wind speed into three intervals.

The study added random noise to summary statistics to provide differential privacy during screening, training and evaluation. Because the reference and the candidates used different features, their errors cannot show how much of the difference was due to the training method alone.

<a id="what-changed-the-decision"></a>

<a id="when-does-the-service-renew-authorization-or-replace-a-model"></a>

## Why did the service switch models in the third period?

A head number identifies a model. It gives no indication of quality. Head 6 qualified in every period, yet head 0 replaced it after the third evaluation. The switch depended on the cost of errors and reviews.

The last column answers a different question. How much lower was the selected model’s expected squared error than the reference model’s on the same records? Squaring each error gives greater weight to larger mistakes. Here the expectation includes randomness in the predictions.

| Evaluation period | Labeled records | Selected head | Decision | Reduction in expected squared error |
|---|---:|---:|---|---:|
| Sep–Nov 2014 | 51,754 | 6 | Authorize head 6 | 40.30–46.32% |
| Dec 2014–Feb 2015 | 50,960 | 6 | Renew authorization | 28.57–31.57% |
| Mar–May 2015 | 51,865 | 0 | Replace head 6 with head 0 | 28.88–33.18% |
| Jun–Aug 2015 | 51,791 | 0 | Renew authorization | 28.51–33.53% |
| Sep–Nov 2015 | 52,022 | 0 | Renew authorization | 32.61–36.20% |

The selected model met all nine requirements in each period. With the records fixed, the performance bounds hold together with probability at least 96% over the noise added to screening and evaluation statistics. This probability concerns the calculation on these records. It gives no coverage guarantee for subsequent periods.

### The cost of changing models

To replace head 6, a qualifying candidate had to show an expected saving whose lower bound exceeded 1 cost unit per 1,000 records in two consecutive periods. For head 0, that lower bound was 104.37 in period 2 and 46.26 in period 3, rounded down. The first comparison led to renewal for head 6. The second allowed the switch to head 0. Neither model needed retraining.

**How the simulation assigned costs.** The study limited measured power to the range from 0 to 1,600 kW. A measurement of at least 800 kW counted as positive. A prediction of at least 800 kW triggered review. The reference model always predicted less than 800 kW.

The study charged 5 units for missing a positive case, 1 unit for a false alarm and 0.1 units for each review. The savings follow from these assumed costs. The study measured no financial return at the site.

<a id="what-happened-during-the-delay"></a>

<a id="how-can-delayed-labels-interrupt-predictions"></a>

## Why were 406 predictions withheld?

An evaluation needs the measured outcomes, also called labels. If permission expires before the measurements arrive, the service must wait for a new qualifying decision.

The simulation scheduled requests daily at 00:10, 06:10, 12:10 and 18:10 UTC. It rotated among the four turbines and kept a request only when the designated turbine had data. The study set those records aside for predictions and excluded them from evaluations.

- **Before the first decision**, the service withheld 370 predictions because it had no authorization.

- **After expiry**, the service withheld 36 more. Permission issued on 3 March 2015 lasted 95 days and expired on 6 June. The measured outcomes for the third evaluation arrived on 15 June after a simulated 14-day delay. This left nine days without permission.

The service issued **1,525 predictions for 1,931 requests (78.97%)**. Counting only the 1,561 requests after initial authorization raises the fraction to 97.69%. The number of predictions is the same. The service flagged 377 cases for review.

A separate simulated delay of 48 hours applied to the meter reading for each issued prediction. The log pairs each randomized message with its measurement and shows which came first. A timing check alone cannot establish accuracy.

Each model selected in the first four periods also met the nine requirements on the next evaluation set. But some measurements in those sets preceded authorization. No complete evaluation set followed the final 116 requests. These [limitations](limitations.md) prevent a conclusion about performance on new requests after authorization.

<a id="inspect-the-replacement-decision"></a>

<a id="how-do-the-nine-certificates-support-model-selection"></a>

## What do the nine checks say about the replacement?

Heads 0, 6 and 8 all qualified in the third evaluation. The table gives results for head 0 on 51,865 records.

- **Prediction risk** is the expected squared error after scaling power to the interval [0, 1]. **Excess risk** measures how much this risk exceeds the best value in the specified family of rules.

- **Recall** is the fraction of positive cases flagged. The **false positive rate** is the fraction of negative cases flagged.

- For the two privacy checks, ε limits the change in the probability of an observation through the factor exp(ε). The additive allowance δ is zero. The [privacy analysis](privacy.md) defines the protected change in each case.

The table rounds lower bounds down and upper bounds up. CertHead uses the exact values for its decisions.

| Certificate | Head 0 in March–May 2015 | Requirement |
|---|---|---|
| Prediction risk | 0.048616–0.051105 | Upper bound ≤ 0.10 |
| Excess risk | 0.001870–0.002417 | Upper bound ≤ 0.01 |
| Central differential privacy | ε ≤ 1, δ = 0 | Replacement of one record at a fixed position, with ε ≤ 1 and δ = 0 |
| Local differential privacy | ε ≤ 2, δ = 0 | One authorized message for one input, with ε ≤ 2 and δ = 0 |
| Recall | 82.17–83.73% | Lower bound ≥ 70% |
| False positive rate | 12.92–13.10% | Upper bound ≤ 20% |
| Reduction in prediction risk | 28.88–33.18% | At least 5% in a paired comparison with the public reference model |
| Expected savings per 1,000 records | 433.95–445.81 units | Lower bound > 0 |
| Expected reviews per 1,000 records | 225.60–228.43 | Upper bound ≤ 450 |

Two savings figures appear because the comparison changes. Head 0 saved an estimated 433.95–445.81 units per 1,000 records relative to the **public reference model**. The lower bound of 46.26 units compares it with **head 6, the model in use**. That second comparison determines whether to switch.

<a id="would-a-stricter-operating-policy-have-changed-the-decision"></a>

<a id="how-do-subgroup-and-review-capacity-requirements-affect-eligibility"></a>

## Could a stricter review policy change the outcome?

Yes. A [later analysis of the same results](evidence.md#five-completed-industrial-cohorts) added requirements for each wind speed interval. It also asked whether the chance of more than 45 reviews could be kept at or below 5% for every possible mix of 100 inputs. Under these combined criteria, the service would have withheld predictions in all five periods. The analysis used only released statistics. The study collected no evidence about actual queues or staffing.

<a id="reproduce-the-evidence"></a>

<a id="how-can-an-independent-team-reproduce-the-decisions"></a>

## How can another team check the five decisions?

The [interactive model selection report](https://mohitkumarrostock.github.io/CertHead/explorer.html) displays the recorded results. The command `python -m certhead verify` checks the evidence. The command `python -m certhead report --out wind.html` creates a local report. The [verification guide](verification.md) explains how to check the evidence identifier and repeat the calculations offline. Versions 2.1.0 and 2.2.0 can both verify the original v2.0 study without releasing further statistics from protected records.
