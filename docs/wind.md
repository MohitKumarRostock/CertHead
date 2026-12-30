---
title: Model selection and expiry of authorization in a wind power simulation
description: A simulation with historical wind measurements shows why a service changed models and withheld predictions when measured outcomes arrived late.
---

<a id="industrial-case-study"></a>

<a id="estimating-wind-turbine-power-when-meter-readings-are-delayed"></a>

<a id="model-selection-and-authorization"></a>

<a id="why-a-qualifying-model-sometimes-has-to-stop-predicting"></a>

# Model choice and the limits of permission to predict

A model met all nine requirements in every evaluation. Another model replaced it because it offered greater expected savings. For nine days the service could use neither model because it was waiting for the measured outcomes needed to renew its permission.

These results illustrate three decisions. The [nine prediction requirements](certificates.md) determine which models qualify. A comparison of expected costs helps the service choose between them. Each new request also requires current authorization and an unused privacy allowance for that input.

## Illustration with historical turbine measurements

The La Haute Borne study asked whether an operator could estimate electrical power from wind measurements while waiting for a meter reading. Wind and power measurements describe the same ten-minute interval. The study used historical readings and simulated the timing of requests and delays. No prediction affected turbine control.

<a id="how-the-records-were-used"></a>

<a id="how-are-records-assigned-to-training-evaluation-and-inference"></a>

<a id="which-readings-went-into-each-test"></a>

## Separate records for training, testing and prediction

The study reserved separate records for each decision. Screening assessed whether the potential improvement over the reference model justified training. A different set supplied the training examples. The evaluation used records whose outcomes the model had not seen during training. The simulated requests came from a fourth set.

The [OpenOA example](https://openoa.readthedocs.io/en/latest/examples/01_utils_examples.html) provides measurements from four ENGIE turbines in France. The turbine and its timestamp in Coordinated Universal Time (UTC) identify each reading. Of 420,480 readings, 96 had ambiguous duplicate identifiers and 2,569 lacked inputs. The study excluded these readings and another 17,732 outside the sampling plan. The [source and attribution notice](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/THIRD_PARTY.md) describes the archive and how the study processed it.

| Use of the records | Period | Records |
|---|---|---:|
| Fit the public reference model | January–April 2014 | 69,054 |
| Screen for potential improvement | May–June 2014 | 34,994 |
| Train the candidate models | July–August 2014 | 35,712 |
| Evaluate the candidates in five periods | September 2014–November 2015 | 258,392 |
| Simulate requests for predictions | September 2014–December 2015 | 1,931 |

A fixed encoder converted each observation into three numbers, the sine and cosine of wind direction and the wind speed. The reference model used only direction and predicted either 400 or 560 kW. Twelve candidate models, called **prediction heads**, used only wind speed. Boundaries at 5 and 7.7 m/s divided wind speed into three intervals.

The study added random noise to summary statistics to provide differential privacy during screening, training and evaluation. Because the reference and the candidates used different features, their errors cannot show how much of the difference was due to the training method alone.

<a id="what-changed-the-decision"></a>

<a id="when-does-the-service-renew-authorization-or-replace-a-model"></a>

<a id="why-did-the-service-switch-models-in-the-third-period"></a>

## Model selection over five periods

Head 6 qualified in every period, yet head 0 replaced it after the third evaluation. Head numbers identify the models and carry no ranking. The choice depended on the expected cost of mistakes and human review.

The last column compares each selected model with the public reference on the same records. It gives a range for the percentage reduction in expected squared error. Squaring an error gives greater weight to a larger mistake. The expectation accounts for the random choice of message used to protect the input.

| Evaluation period | Labeled records | Selected head | Decision | Reduction in expected squared error |
|---|---:|---:|---|---:|
| Sep–Nov 2014 | 51,754 | 6 | Authorize head 6 | 40.30–46.32% |
| Dec 2014–Feb 2015 | 50,960 | 6 | Renew authorization | 28.57–31.57% |
| Mar–May 2015 | 51,865 | 0 | Replace head 6 with head 0 | 28.88–33.18% |
| Jun–Aug 2015 | 51,791 | 0 | Renew authorization | 28.51–33.53% |
| Sep–Nov 2015 | 52,022 | 0 | Renew authorization | 32.61–36.20% |

The selected model met all nine requirements in each period. With the records fixed, the performance bounds hold together with probability at least 96% over the noise added to screening and evaluation statistics. This probability concerns the calculation on these records. It gives no coverage guarantee for subsequent periods.

<a id="the-cost-of-changing-models"></a>

### The evidence required to switch models

A switch required two consecutive evaluations with the same cost assumptions. In both, the alternative had to qualify and its lower bound on expected savings over head 6 had to exceed 1 cost unit per 1,000 records. Head 0 achieved lower bounds of 104.37 in period 2 and 46.26 in period 3, rounded down. The first comparison supported renewal for head 6. The second allowed the switch to head 0. Neither model needed retraining.

**How the simulation assigned costs.** The study limited measured power to the range from 0 to 1,600 kW. A measurement of at least 800 kW counted as positive. A prediction of at least 800 kW triggered review. The reference model always predicted less than 800 kW.

The study charged 5 units for missing a positive case, 1 unit for a false alarm and 0.1 units for each review. The savings follow from these assumed costs. The study measured no financial return at the site.

<a id="what-happened-during-the-delay"></a>

<a id="how-can-delayed-labels-interrupt-predictions"></a>

<a id="why-were-406-predictions-withheld"></a>

## Requests before authorization and after expiry

The service withheld 406 predictions in total. Most of these requests came before the first decision. The rest arrived during a gap between authorizations. Each evaluation needed the measured power values, also called labels, before it could support a new decision.

The simulation scheduled requests daily at 00:10, 06:10, 12:10 and 18:10 UTC. It rotated among the four turbines and kept a request only when the designated turbine had data. The study set those records aside for predictions and excluded them from evaluations.

- **Before the first decision**, the service withheld 370 predictions because it had no authorization.

- **After expiry**, the service withheld 36 more. Permission issued on 3 March 2015 lasted 95 days and expired on 6 June. The measured outcomes for the third evaluation arrived on 15 June after a simulated 14-day delay. This left nine days without permission.

The service issued **1,525 predictions for 1,931 requests (78.97%)** and flagged 377 cases for review. Among the 1,561 requests after initial authorization, the same 1,525 predictions represent 97.69%. The first percentage describes availability from the start of the study. The second describes availability once a model had been authorized.

A separate simulated delay of 48 hours applied to the meter reading for each issued prediction. The log pairs each randomized message with its measurement and shows which came first. A timing check alone cannot establish accuracy.

Each model selected in the first four periods also met the nine requirements on the next evaluation set. But some measurements in those sets preceded authorization. No complete evaluation set followed the final 116 requests. These [limitations](limitations.md) prevent a conclusion about performance on new requests after authorization.

<a id="inspect-the-replacement-decision"></a>

<a id="how-do-the-nine-certificates-support-model-selection"></a>

<a id="what-do-the-nine-checks-say-about-the-replacement"></a>

## Nine checks on the replacement model

Heads 0, 6 and 8 all qualified in the third evaluation. The table shows how head 0 met the requirements on 51,865 records. Its error, the share of cases sent for review and the expected cost of those decisions use the same possible randomized predictions.

- **Prediction risk** is the expected squared error after scaling power to the interval [0, 1]. **Excess risk** measures how much this risk exceeds the best value in the specified family of rules.

- **Recall** is the fraction of positive cases flagged. The **false positive rate** is the fraction of negative cases flagged. The table bounds their expected values over the randomized messages.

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

The cost comparison depends on the choice at hand. Qualification compares head 0 with the **public reference model**. Under the assumed costs the expected saving was 433.95–445.81 units per 1,000 records. Replacement compares head 0 with **head 6, the model in use**. The lower bound of 46.26 units applies to this second comparison.

<a id="would-a-stricter-operating-policy-have-changed-the-decision"></a>

<a id="how-do-subgroup-and-review-capacity-requirements-affect-eligibility"></a>

<a id="could-a-stricter-review-policy-change-the-outcome"></a>

## The effect of stricter review requirements

A [retrospective analysis of the same results](evidence.md#five-completed-industrial-cohorts) added requirements for each wind speed interval. It also asked whether the chance of more than 45 reviews could stay at or below 5% for every possible mix of 100 inputs. Under these combined criteria, the service would have withheld predictions in all five periods. The analysis used only released statistics. The study collected no evidence about actual queues or staffing.

<a id="reproduce-the-evidence"></a>

<a id="how-can-an-independent-team-reproduce-the-decisions"></a>

<a id="how-can-another-team-check-the-five-decisions"></a>

## Reproducing the decisions from public evidence

The [interactive model selection report](https://mohitkumarrostock.github.io/CertHead/explorer.html) displays the recorded results. The command `python -m certhead verify` checks the evidence. The command `python -m certhead report --out wind.html` creates a local report. The [verification guide](verification.md) explains how to check the evidence identifier and repeat the calculations offline. Versions 2.1.0 and 2.2.0 can both verify the original v2.0 study without releasing further statistics from protected records.
