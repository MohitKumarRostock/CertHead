---
title: Model selection and authorization
description: A historical simulation illustrates how selection, renewal and replacement depend on risk, expected cost and the availability of labels.
---

<a id="industrial-case-study"></a>

<a id="estimating-wind-turbine-power-when-meter-readings-are-delayed"></a>

# Model selection and authorization

A candidate qualifies for model selection when it meets the [nine prediction requirements](certificates.md) in one evaluation. Issuing a prediction also requires current authorization for the selected model and an unused privacy allowance for the input. Delayed labels can interrupt service even when the model meets every requirement.

## Illustration with historical turbine measurements

The La Haute Borne study examined whether wind measurements could provide an estimate of active power while an operator awaited a meter reading. Both quantities refer to the same ten-minute interval. The study used historical measurements and simulated request times and delays in receiving measured power values. The predictions had no effect on turbine control.

<a id="how-the-records-were-used"></a>

## How are records assigned to training, evaluation and inference?

CertHead uses separate records for screening, training and evaluation. The simulation also reserves records for prediction requests.

The [OpenOA example](https://openoa.readthedocs.io/en/latest/examples/01_utils_examples.html) provides observations from four ENGIE turbines in France. The study identified each record by turbine and timestamp in Coordinated Universal Time (UTC). Of 420,480 source readings, 96 had ambiguous duplicate identifiers and 2,569 had missing inputs. The study excluded these readings and 17,732 others outside the sampling plan. The [source and attribution notice](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/THIRD_PARTY.md) identifies the archive and the transformations applied to the observations.

| Use of the records | Period | Records |
|---|---|---:|
| Fit the public reference model | January–April 2014 | 69,054 |
| Screen for potential improvement | May–June 2014 | 34,994 |
| Train the candidate models | July–August 2014 | 35,712 |
| Evaluate the candidates in five periods | September 2014–November 2015 | 258,392 |
| Simulate requests for predictions | September 2014–December 2015 | 1,931 |

The fixed encoder represents wind direction by its sine and cosine. Its third feature is wind speed. The public reference model uses direction alone and predicts either 400 or 560 kW. The 12 task-specific candidate models, called prediction heads, use wind speed alone. Thresholds at 5 and 7.7 m/s divide wind speed into three intervals.

Screening, training and evaluation use disjoint sets of records and differentially private summary statistics. The reference model and the candidates use different features. A comparison of their prediction errors therefore cannot isolate the effect of privacy-preserving training.

<a id="what-changed-the-decision"></a>

## When does the service renew authorization or replace a model?

In each period, the selected model met all nine requirements. The final column gives bounds on the percentage reduction in expected squared error relative to the public reference model. CertHead evaluated both models on the same records within each period. The performance bounds hold simultaneously with probability at least 96% over the noise added to the screening and evaluation statistics, with the records fixed.

| Evaluation period | Labeled records | Selected head | Decision | Reduction in expected squared error |
|---|---:|---:|---|---:|
| Sep–Nov 2014 | 51,754 | 6 | Authorize head 6 | 40.30–46.32% |
| Dec 2014–Feb 2015 | 50,960 | 6 | Renew authorization | 28.57–31.57% |
| Mar–May 2015 | 51,865 | 0 | Replace head 6 with head 0 | 28.88–33.18% |
| Jun–Aug 2015 | 51,791 | 0 | Renew authorization | 28.51–33.53% |
| Sep–Nov 2015 | 52,022 | 0 | Renew authorization | 32.61–36.20% |

Head 6 qualified in every period. Replacement required a qualifying candidate whose lower bound on expected savings relative to head 6 exceeded 1 cost unit per 1,000 records in two consecutive periods. For head 0, the lower bounds, rounded down, were 104.37 in period 2 and 46.26 in period 3. One favorable comparison in period 2 was insufficient. The service renewed authorization for head 6, then selected head 0 after the second comparison. Neither model required retraining.

**Cost assumptions.** The study clipped measured power to the range from 0 to 1,600 kW. A measured value of at least 800 kW defined a positive case. A predicted value of at least 800 kW triggered review. Both possible outputs of the reference model were below that threshold.

The study assigned 5 cost units to a missed positive case, 1 unit to a false alarm and 0.1 units to each review. These weights define the modeled savings. The study measured no financial savings at the site.

<a id="what-happened-during-the-delay"></a>

## How can delayed labels interrupt predictions?

If authorization expires before the next evaluation, the service withholds predictions until a model receives authorization.

The simulation scheduled one request at 00:10, 06:10, 12:10 and 18:10 UTC each day. It rotated among the four turbines and used a request only when the designated turbine had data. These records were excluded from the evaluation sets.

The service withheld predictions for 370 requests before initial authorization. The authorization issued on 3 March 2015 lasted 95 days and expired on 6 June. The labels for the third evaluation arrived on 15 June after a simulated 14-day delay. The service withheld 36 predictions during the nine days between expiry and the next decision.

The simulated service issued **1,525 predictions for 1,931 requests (78.97%)**. Among the 1,561 requests after initial authorization, the same 1,525 predictions represent 97.69%. The service flagged 377 cases for review.

For each served request, the measured power value became available after a separate simulated delay of 48 hours. The event log pairs each randomized message with the measurement and records their order. A timing check alone gives no estimate of prediction accuracy.

The model selected in each of the first four periods also met all nine requirements on the following evaluation set. Some measurements in those sets preceded authorization. No complete evaluation set followed the final 116 requests. These [limitations](limitations.md) preclude a prospective claim about performance after authorization.

<a id="inspect-the-replacement-decision"></a>

## How do the nine certificates support model selection?

Heads 0, 6 and 8 met all nine requirements in the third evaluation. The table reports results for head 0 on 51,865 records. Prediction risk is the expected squared error after scaling power to the interval [0, 1]. Excess risk compares the model with the best rule in the specified family. For the two privacy mechanisms, ε is the privacy budget and δ is zero. The [privacy analysis](privacy.md) specifies each protected change.

The displayed intervals round lower bounds down and upper bounds up. CertHead uses exact values for decisions.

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

The savings interval in the table compares head 0 with the **public reference model**. The lower bound of 46.26 units per 1,000 records compares head 0 with **head 6, the model in use**. The replacement decision uses the latter comparison.

<a id="would-a-stricter-operating-policy-have-changed-the-decision"></a>

## How do subgroup and review capacity requirements affect eligibility?

A [retrospective analysis](evidence.md#five-completed-industrial-cohorts) applied additional requirements to each wind speed interval. It also examined whether the probability of more than 45 review requests could be bounded by 5% for every possible mix of 100 inputs. Under these criteria, the service would have withheld predictions in all five periods. The analysis used only released statistics. The study collected no data on staffing or actual queues.

<a id="reproduce-the-evidence"></a>

## How can an independent team reproduce the decisions?

The [interactive model selection report](https://mohitkumarrostock.github.io/CertHead/explorer.html) displays the recorded results. The commands `python -m certhead verify` and `python -m certhead report --out wind.html` verify the evidence and generate a local report. The [verification guide](verification.md) explains how to compare the evidence identifier with the published value and reproduce the decisions offline. Both v2.1.0 and v2.2.0 verify the original v2.0 study without releasing further statistics from protected records.
