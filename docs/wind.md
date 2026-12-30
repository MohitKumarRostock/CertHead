---
title: Model selection and authorization in a wind power simulation
description: A simulation with historical turbine measurements illustrates how performance, expected costs and delays in obtaining measured outcomes affect the use of a prediction model.
---

<a id="industrial-case-study"></a>

<a id="estimating-wind-turbine-power-when-meter-readings-are-delayed"></a>

<a id="model-selection-and-authorization"></a>

<a id="why-a-qualifying-model-sometimes-has-to-stop-predicting"></a>

<a id="model-choice-and-the-limits-of-permission-to-predict"></a>

# Model selection and authorization in a wind power simulation

In a simulation using data from the La Haute Borne wind farm, a prediction service estimated electrical power from wind measurements while the operator awaited meter readings. The study examined which models met the requirements for use, when a change of model was justified and how long the service could continue to issue predictions without new evidence.

In each evaluation, at least one model met all [nine requirements for prediction](certificates.md). The service switched to another qualifying model when two consecutive evaluations indicated lower expected costs. Even a qualifying model required current authorization and sufficient privacy budget for each input. When measured outcomes arrived too late to renew authorization, the service withheld predictions for nine days.

A [retrospective analysis](evidence.md#retrospective-assessment-of-model-selection) of the same 258,392 evaluation records considered additional requirements for specific wind speed ranges and for the probability of exceeding review capacity. Under those requirements, a separate prototype would have withheld predictions in every period. This comparison illustrates why an operator needs to specify the groups and workload limits relevant to the proposed use before assessing the model.

<a id="illustration-with-historical-turbine-measurements"></a>

## Historical measurements and simulated service conditions

The wind measurements and the power reading for each prediction describe the same ten-minute interval. The study used historical measurements and simulated the timing of requests and delays in receiving meter readings. The predictions had no effect on turbine control.

<a id="how-the-records-were-used"></a>

<a id="how-are-records-assigned-to-training-evaluation-and-inference"></a>

<a id="which-readings-went-into-each-test"></a>

<a id="separate-records-for-training-testing-and-prediction"></a>

## Allocation of records to each stage of the study

The study used separate records to fit a public reference model, assess the potential improvement over that reference, train candidate models, evaluate their performance and simulate requests. The training procedure had no access to the outcomes used for evaluation.

The [OpenOA example dataset](https://openoa.readthedocs.io/en/latest/examples/01_utils_examples.html) contains readings from four ENGIE turbines in France. Each record has a turbine identifier and a timestamp in Coordinated Universal Time (UTC). Of 420,480 readings, 96 had ambiguous duplicate identifiers and 2,569 lacked inputs. The study excluded these readings and 17,732 others outside the sampling plan. The [source and attribution notice](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/THIRD_PARTY.md) describes the archive and the processing of the measurements.

| Use of the records | Period | Records |
|---|---|---:|
| Fit the public reference model | January–April 2014 | 69,054 |
| Screen for potential improvement | May–June 2014 | 34,994 |
| Train the candidate models | July–August 2014 | 35,712 |
| Evaluate the candidates in five periods | September 2014–November 2015 | 258,392 |
| Simulate requests for predictions | September 2014–December 2015 | 1,931 |

A fixed transformation, called an encoder, represented each observation by the sine and cosine of wind direction and the wind speed. The reference model used only wind direction and predicted either 400 or 560 kW. Twelve candidate models, called **prediction heads**, used only wind speed. Thresholds at 5 and 7.7 m/s divided wind speed into three intervals.

The study added random noise to summary statistics to provide differential privacy during screening, training and evaluation. Since the reference and candidate models used different inputs, a comparison of their errors cannot isolate the effect of the training method.

<a id="what-changed-the-decision"></a>

<a id="when-does-the-service-renew-authorization-or-replace-a-model"></a>

<a id="why-did-the-service-switch-models-in-the-third-period"></a>

## Model selection over five periods

Each head has a numerical identifier that carries no information about its performance. Head 6 qualified in all five periods. The service selected head 0 after the third evaluation on the basis of the expected costs of errors and human review.

The last column gives bounds on the percentage reduction in expected squared error relative to the public reference model on the same records. Squaring the difference between predicted and measured power gives larger errors greater weight. The expectation averages over the messages that the service can generate at random to protect the input.

| Evaluation period | Labeled records | Selected head | Decision | Reduction in expected squared error |
|---|---:|---:|---|---:|
| Sep–Nov 2014 | 51,754 | 6 | Authorize head 6 | 40.30–46.32% |
| Dec 2014–Feb 2015 | 50,960 | 6 | Renew authorization | 28.57–31.57% |
| Mar–May 2015 | 51,865 | 0 | Replace head 6 with head 0 | 28.88–33.18% |
| Jun–Aug 2015 | 51,791 | 0 | Renew authorization | 28.51–33.53% |
| Sep–Nov 2015 | 52,022 | 0 | Renew authorization | 32.61–36.20% |

The selected head met all nine requirements in each period. For these fixed records, the performance bounds hold simultaneously with probability at least 96% over the noise added during screening and evaluation. This probability provides no coverage guarantee for subsequent periods.

<a id="the-cost-of-changing-models"></a>

<a id="the-evidence-required-to-switch-models"></a>

### Expected savings required for a change of model

A change required two consecutive evaluations under the same cost assumptions. In each evaluation, the alternative had to qualify and the lower bound on its expected savings relative to head 6 had to exceed 1 cost unit per 1,000 records. For head 0, the lower bounds were 104.37 units in period 2 and 46.26 units in period 3, both rounded down. After period 2, only one comparison supported a change, so the service renewed authorization for head 6. The second comparison justified the switch to head 0 without retraining either model.

**Cost assumptions.** The study restricted measured power to the range from 0 to 1,600 kW. A measured value of at least 800 kW defined a positive case. A prediction of at least 800 kW prompted human review. The reference model always predicted less than 800 kW.

The analysis assigned 5 units to each missed positive case, 1 unit to each false alarm and 0.1 units to each review. The estimated savings depend on those assumptions. The study did not measure financial returns at the site.

<a id="what-happened-during-the-delay"></a>

<a id="how-can-delayed-labels-interrupt-predictions"></a>

<a id="why-were-406-predictions-withheld"></a>

<a id="requests-before-authorization-and-after-expiry"></a>

## Availability of predictions during the study

Authorization depended on periodic evaluations against measured power values, also called labels. A delay in receiving these measurements could leave the service without current authorization, even if the same model ultimately qualified again.

The simulation scheduled requests at 00:10, 06:10, 12:10 and 18:10 UTC each day. It rotated among the four turbines and retained each request only if measurements were available for the designated turbine. The study excluded these records from model evaluation.

- **Before initial authorization**, the service withheld 370 predictions.

- **After authorization expired**, the service withheld another 36 predictions. The authorization issued on 3 March 2015 lasted 95 days and expired on 6 June. The measured outcomes for the third evaluation became available on 15 June after a simulated delay of 14 days. The service therefore lacked authorization for nine days.

The service issued **1,525 predictions for 1,931 requests (78.97%)** and referred 377 cases for review. The remaining 406 requests occurred during the two intervals without authorization. Restricting the calculation to the 1,561 requests after initial authorization gives an availability of 97.69%.

The simulation introduced a separate delay of 48 hours between each prediction and receipt of the corresponding meter reading. The event log pairs each randomized message with its measurement and records their order. Verifying this sequence establishes when the measurement arrived. Estimating accuracy also requires comparing the prediction with the measurement.

Each model selected in the first four periods met all nine requirements on the next evaluation set. However, some measurements in those sets preceded authorization, and no complete evaluation set followed the final 116 requests. These [limitations](limitations.md) preclude a conclusion about performance on new requests after authorization.

<a id="inspect-the-replacement-decision"></a>

<a id="how-do-the-nine-certificates-support-model-selection"></a>

<a id="what-do-the-nine-checks-say-about-the-replacement"></a>

<a id="nine-checks-on-the-replacement-model"></a>

## Qualification of the replacement model

Heads 0, 6 and 8 qualified in the third evaluation. The table presents the evidence for head 0 on 51,865 records. The estimates of prediction error, review demand and cost all use the same distribution of randomized predictions.

- **Prediction risk** is the expected squared error after scaling power to the interval [0, 1]. **Excess risk** is the difference between this risk and the minimum risk among the specified prediction rules.

- **Recall** is the proportion of positive cases referred for review. The **false positive rate** is the corresponding proportion among negative cases. The bounds account for the random choice of message.

- **Differential privacy** limits how much a protected change can alter the probability of any observable event. For both checks here, the probability can increase by at most a factor of exp(ε), with additive allowance δ equal to zero. The [privacy analysis](privacy.md) specifies the protected change for each check.

The table rounds lower bounds down and upper bounds up. CertHead compares the exact values with the requirements.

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

The two cost comparisons use different reference models. To qualify, head 0 had to reduce expected costs relative to the **public reference model**. Its estimated savings were 433.95–445.81 units per 1,000 records. To replace **head 6**, head 0 also had to reduce costs relative to that model. The lower bound of 46.26 units per 1,000 records applies to the latter comparison.

<a id="would-a-stricter-operating-policy-have-changed-the-decision"></a>

<a id="how-do-subgroup-and-review-capacity-requirements-affect-eligibility"></a>

<a id="could-a-stricter-review-policy-change-the-outcome"></a>

<a id="the-effect-of-stricter-review-requirements"></a>

## Performance by wind speed and limits on review demand

A [retrospective analysis](evidence.md#five-completed-industrial-cohorts) imposed performance requirements within each wind speed interval. It also required that, for every possible mix of 100 inputs, the probability of more than 45 reviews be at most 5%. Under the combined requirements, the service would have withheld predictions in all five periods. This analysis used only released statistics. The study did not measure queue lengths or staffing at the site.

<a id="reproduce-the-evidence"></a>

<a id="how-can-an-independent-team-reproduce-the-decisions"></a>

<a id="how-can-another-team-check-the-five-decisions"></a>

<a id="reproducing-the-decisions-from-public-evidence"></a>

## Reproduction of the recorded decisions

The [interactive report](https://mohitkumarrostock.github.io/CertHead/explorer.html) presents the model comparisons and decisions. The command `python -m certhead verify` verifies the evidence, and `python -m certhead report --out wind.html` generates a local report. The [verification guide](verification.md) explains how to confirm the identity of the evidence and repeat the calculations offline. Versions 2.1.0 and 2.2.0 can both verify the original v2.0 study without releasing additional statistics from protected records.
