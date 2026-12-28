---
title: CertHead — Risk and Privacy Certificates for Trustworthy AI
emoji: 🛡️
colorFrom: green
colorTo: blue
sdk: static
app_file: index.html
pinned: false
short_description: Explore prediction risk, differential privacy and workload
tags:
  - arxiv:2612.36569
  - trustworthy-ai
  - differential-privacy
  - industrial-ai
  - model-evaluation
  - local-differential-privacy
  - reproducibility
  - binary-classification
  - regression
---

# CertHead — Risk and Privacy Certificates for Trustworthy AI

CertHead trains a task-specific model on features from a fixed encoder. The encoder converts each input into numerical features. The encoder’s parameters remain unchanged during training. **CertHead v2.1.0** supports binary classification and bounded regression.

For a fixed set of labeled records, CertHead computes an upper confidence bound on the model’s prediction risk. This risk is the average expected squared error over the labeled records. Central differential privacy protects individual records during model development and evaluation. For each authorized prediction, the device sends one randomized message. Local differential privacy limits what the recipient can learn about the input from that message.

**For independent reviewers.** The [independent review worksheet](https://github.com/MohitKumarRostock/CertHead/blob/main/validation/INDEPENDENT_REVIEW.md) contains two mathematical exercises and a separate privacy review. The first exercise asks you to find the minimum prediction risk. The second asks you to calculate the probabilities of the possible messages for each input index and compare them across indices. Record both results before consulting the examples, source code or reference answers.

<a id="explore-the-six-examples"></a>

<a id="three-interactive-experiments"></a>

## When can a language service rely on private review?

The [Phase 12.0 research report and replay](https://github.com/MohitKumarRostock/CertHead/tree/main/research/language-services) examine three laboratory decisions. A verified publication-date service received approval under simulated retrieval faults. Two assessments of a procedure retrieval service withheld approval. The [interactive study](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) shows how the mix of requests changes review demand. The [standalone demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead/resolve/main/language-services.html?download=true) also runs offline. These experiments are separate from the nine requirements in v2.1.0.

## Prediction error, review capacity and delayed labels

The first two experiments use synthetic examples. The third uses a simulation based on historical measurements. Each experiment asks a question before showing the calculation. The examples run in the browser. The Space accepts no data uploads, sends no answers to a server and cannot authorize predictions.

### 1. Prediction error

For one input, different randomized messages can produce different scores. Is the expected squared error the same as the squared error of the mean score? The experiment shows both calculations for a fixed input and a binary label.

<a id="what-can-nine-passes-leave-unresolved"></a>

### 2. Human review capacity

A bound on expected workload does not specify how often review requests exceed capacity. In this example, a team has 33 review slots for a batch of 100 inputs. Each slot allows the team to review one case. Would one additional slot reduce the probability of exceeding capacity to 5% or less?

The model divides the range of one feature into two intervals. The probability of a review request depends on which interval contains the input’s feature value. The experiment and the **Review demand** view both start with 22 inputs in the upper interval, 78 in the lower interval and 33 review slots.

The **Workload limit** view shows how Certificate 9 limits the expected fraction of records flagged for review. The staffing target limits the probability that demand exceeds a given number of slots.

### 3. Delayed labels

If authorization expires before the next evaluation, the service must withhold predictions until it can authorize a model. In this example, a model uses wind speed to estimate a turbine’s active power. The label is the power measured for the same turbine during the same ten-minute interval. How many predictions must the service withhold if authorization expires before the labels arrive?

The wind study simulated a 14-day delay for the third evaluation. All other delays in this experiment are hypothetical. The exercise assumes four requests per day. It also assumes that the service authorizes a qualifying model before the first request on the day the labels arrive.

## What does CertHead certify?

To qualify, the same model must meet all nine requirements in a single evaluation. Seven certificates give confidence bounds on expected performance. Two establish differential privacy under the assumptions below.

| Certificate | Qualification requirement |
|---|---|
| 1. Prediction risk | The upper bound on average expected squared error is at most 0.10. |
| 2. Excess risk | The upper bound on excess risk is at most 0.01. |
| 3. Central differential privacy | ε ≤ 1 and δ = 0 for replacement of one record at a fixed position. |
| 4. Local differential privacy | ε ≤ 2 and δ = 0 for one authorized randomized message per input under a fixed model. |
| 5. Recall | The lower bound on the expected fraction of positive cases flagged for review is at least 70%. |
| 6. False positive rate | The upper bound on the expected fraction of negative cases flagged for review is at most 20%. |
| 7. Relative reduction in prediction risk | A paired comparison establishes a reduction of at least 5% relative to the public reference model. |
| 8. Expected cost savings | The lower bound on average expected savings relative to the public reference model is greater than zero. |
| 9. Expected human review workload | The upper bound on the expected fraction of cases flagged for review must not exceed the limit in the evaluation plan. |

For each record, the expected squared error is the weighted average of the squared errors of all possible scores. Each weight is the probability of that score for the input. CertHead averages these expectations over all evaluation records to obtain prediction risk. Excess risk is the candidate’s risk minus the lowest risk among all prediction rules in a prespecified family. This family includes the candidate.

## How do the certificates guide model selection?

The **Model selection** view shows the results for 12 models in five evaluation periods. The evaluation plan for this example limited the expected fraction of cases flagged for human review to 45%.

The [wind study](https://mohitkumarrostock.github.io/CertHead/wind.html) used historical measurements from four ENGIE turbines at La Haute Borne, available through OpenOA. The study team clipped measured power to the range from 0 to 1,600 kW and divided the result by 1,600 kW. A measured value of at least 800 kW defined a positive case. A prediction score of at least 0.5 triggered a review request.

Certificates 7 and 8 compare the candidate and the public reference model on the same records. The wind study candidates used wind speed. The public reference model used wind direction. The comparison therefore includes the effect of using different features.

For the 5% requirement, the lower bound on reference risk must be positive. For each record, CertHead subtracts the candidate’s expected squared error from 95% of the reference model’s expected squared error. The lower confidence bound on the average of these paired differences must be at least zero.

The study assigned 5 cost units to each missed positive case and 0.1 units to each review. A false alarm incurred an additional cost of 1 unit. Expected savings equal the reference model’s expected cost minus the candidate’s expected cost. The study did not measure financial savings at the site.

In 12 of the 60 reports, the candidate met all nine requirements. The service selected one qualifying model in each period.

### When does the service replace an authorized model?

The service replaced a model only when the same alternative qualified in two consecutive periods under the same cost assumptions. In both periods, the lower bound on additional expected savings relative to the model in use had to exceed 1 cost unit per 1,000 records. The **Authorization expiry** view shows the simulated requests immediately before, during and after the interruption in June 2015. The 14-day delay concerns the evaluation labels. A separate 48-hour delay applies to the measured outcome of each prediction the service issued.

<a id="which-assumptions-matter"></a>

## Under what assumptions do the guarantees hold?

**Study design.** The team chooses the encoder, preprocessing steps, features, interval boundaries, public reference model and study plan independently of the protected records. Each candidate uses one feature whose range the team divides into two, three or four intervals.

**Record privacy.** A trusted process adds independent Laplace noise to the summary statistics it releases. The team assigns records to screening, training and each scheduled evaluation independently of the protected values. These datasets share no records. The joint guarantee covers one record. Protecting a person’s or machine’s entire history requires a separate analysis.

**Input privacy.** The input and its features remain on the trusted device. The decision to send a message must be independent of the protected input. The device uses randomized response to select the message it sends. The recipient uses the same randomized message to compute the score and decide whether to request human review. Generating a second randomized response for the same input requires additional privacy budget. Decoding the same message again consumes no additional budget. If the same record also serves as an inference input, the study team must assess the combined privacy loss.

**Statistical coverage.** For fixed screening and evaluation records, all seven performance bounds hold simultaneously with probability at least 96%. This probability refers to the noise added to the screening and evaluation statistics. The guarantee covers all candidates fixed before evaluation and up to five scheduled evaluations. The two privacy guarantees follow separately from the properties of their mechanisms.

**Inconclusive results.** A candidate cannot qualify if any requirement remains inconclusive. For example, CertHead cannot certify recall if the noisy statistics cannot establish that the evaluation set contains a positive case.

**Authorization.** Before each prediction, the service checks whether the selected model still has valid authorization. Authorization permits evaluation under human supervision.

**Limitations.** The certificates give no guarantee of future accuracy, fairness across subgroups, regulatory compliance or the security of the entire system.

[Scientific foundations](https://mohitkumarrostock.github.io/CertHead/foundations.html) · [Certificate definitions and calculations](https://mohitkumarrostock.github.io/CertHead/certificates.html) · [Subgroup performance and review capacity](https://mohitkumarrostock.github.io/CertHead/assurance.html) · [Limitations](https://mohitkumarrostock.github.io/CertHead/limitations.html)

## How can an independent evaluator check the results?

The [reproduction guide](https://mohitkumarrostock.github.io/CertHead/reproduce.html) explains how to verify the installation, reconstruct five model decisions and test whether the verifier detects a change to a copy of the evidence. The [evaluation kit](https://mohitkumarrostock.github.io/CertHead/evaluation.html) requires Python 3.10 or later. The [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) accepts successful, unsuccessful and incomplete attempts.

These commands install CertHead v2.1.0 and check the evidence included in the package.

```sh
python -m pip install certhead-ai==2.1.0
python -I -m certhead verify
```

The expected evidence identifier is `3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29`. The [verification procedure](https://mohitkumarrostock.github.io/CertHead/validation.html) lists the expected results. Reproducing the recorded decisions cannot establish whether the original measurements were accurate or whether the privacy proofs are correct.

[Independent evaluation opportunities](https://mohitkumarrostock.github.io/CertHead/participate.html) · [Evaluation results](https://mohitkumarrostock.github.io/CertHead/dashboard.html) · [Guide to the evidence](https://mohitkumarrostock.github.io/CertHead/evidence.html)

## Discussion and confidential reporting

The [Space discussion](https://huggingface.co/spaces/MohitKumarRostock/CertHead/discussions/1) welcomes questions about the examples. The [Community Calls invitation](https://discuss.huggingface.co/t/when-should-a-trustworthy-ai-system-withhold-a-prediction/194550) asks reviewers to explain a gap in authorization. Public comments should exclude records, credentials, logs and personal details. The [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy) covers suspected privacy violations, incorrect certificates and unauthorized predictions.

## Attribution

- **Research** by Mohit Kumar and Somayeh Kargaran (2026). [Certified Private Task Adaptation for Trustworthy AI: A Model-Agnostic Framework](https://arxiv.org/abs/2612.36569). [Version 1](https://arxiv.org/abs/2612.36569v1).
- **Software** by Mohit Kumar (2026). [CertHead 2.1.0](https://doi.org/10.5281/zenodo.25585259).
- Copyright 2026 Mohit Kumar. Original code [Apache 2.0](https://github.com/MohitKumarRostock/CertHead/blob/main/LICENSE), original documentation [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Third-party material](https://github.com/MohitKumarRostock/CertHead/blob/main/THIRD_PARTY.md).
