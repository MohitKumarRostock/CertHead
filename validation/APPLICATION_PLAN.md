<a id="register-an-external-application"></a>

<a id="how-to-plan-a-study-with-your-own-data"></a>

# Study design for a new prediction task

**CertHead 2.1.0 · V8 · Application evaluation**

The study examines how a prediction could inform a specific decision. The plan identifies one task and one fixed **encoder**, a function that converts a record into numerical features. The evaluator and the site or data owner must agree on the plan **before accessing protected measurements**. The site retains the dated plan and approvals outside the repository.

<a id="choose-a-question"></a>

<a id="which-decision-will-the-study-examine"></a>

## Decision, outcome and available information

The examples link each proposed decision to a measurable outcome and a feature available at the time of the decision. Neither proposal has been evaluated.

| Decision | Which outcome counts as positive? | What information can the model use? |
|---|---|---|
| Which parts warrant visual inspection? | An independent inspection assigns label 1 to a defective part and 0 to an acceptable part. | A local ONNX image classifier returns the probabilities of an acceptable and a defective part in that order. The study specifies image resizing, normalization and class order in advance. The second feature, `score_index=1`, gives the defect probability. |
| Which production batches warrant a check for high energy use? | The outcome is energy per batch in kWh, limited to a specified range. A value at or above the midpoint counts as positive. | A fitted model transforms a table of measurements available at the start of the batch. The adapter `SklearnEncoder` uses `method="transform"`. The first feature is the standardized load, selected by `score_index=0`. |

Public examples must confirm the feature order. Studies of other tasks can use the same form. Two external applications count separately only when both the task and the encoder differ. Changing a file name or a single interval boundary is insufficient.

<a id="complete-the-registration"></a>

<a id="what-must-the-site-record-before-the-study"></a>

## Information required before data collection

| Field | Local record |
|---|---|
| Responsibility and approval | [Date, site or data owner, evaluator, reviewer and their relationships to the project. Include assistance, approvals, computing environment and the Git commit identifying the protocol.] |
| Decision and test | [How is the decision made today? What is the primary comparison? What counts as success? How many attempts are planned and when does testing stop?] |
| Evidence | [Which observations are historical, simulated or collected during the study? For timing, costs and outcomes, which quantities are measured and which are assumed?] |
| Encoder | [Which local model and version will extract features? How will the site verify its weights, preprocessing and feature order? How were these choices made independently of the protected values?] |
| Prediction | [Will the model predict one of two classes or a number within a range? What are the outcome, units and range? Who supplies the labels and how are missing ones handled?] |
| Models compared | [Which public records and features define the reference model? How many features does it use (`ambient`)? Which feature does the candidate use, counting from zero? Give one to three ordered thresholds from public information. Which family of rules defines the best risk used to calculate excess risk?] |
| Timing and sample size | [What does one protected record represent? How many records are in each set? Give one to five evaluation windows, label deadlines, duration of permission to predict and minimum expected saving needed to switch models.] |
| Costs and workload | [What do a missed positive case, a false alarm and a review cost in the same unit? What fraction may be referred on average in each period? Record actual staffing limits separately.] |
| Human review | [Who remains responsible? How do people handle decisions and exceptions today? When must predictions stop and when may they resume?] |

The [nine requirements](../docs/certificates.md) apply throughout the study. The plan specifies the costs and review limit for each period in advance.

Two requirements concern privacy. For each protected change, the probability of any observable event can increase by at most a factor exp(ε). The additive allowance δ is zero. Central privacy covers replacing one record at a fixed position in datasets with no overlap (ε ≤ 1). Local privacy covers one authorized randomized message for an input under a fixed model (ε ≤ 2).

The protected unit determines the scope of the claim. A guarantee for one measurement does not establish privacy for the entire history of a person or machine.

<a id="before-starting"></a>

<a id="is-the-study-ready-to-start"></a>

## Conditions for starting the study

- [ ] Install `certhead-ai==2.1.0` using the [V1 installation procedure](https://mohitkumarrostock.github.io/CertHead/validation.html#v1-install-from-a-clean-environment). Test the [encoder and study design](../docs/own-data.md) locally with public data. Fix the reference model, preprocessing and evaluation criteria before accessing protected values.
- [ ] Check for overlap among the public reference, screening, training, evaluation and inference records. Include records from other studies and check for multiple identifiers referring to the same record. Define membership independently of measured values and use one [persistent privacy ledger](../docs/privacy.md).
- [ ] Save the plan and the file specifying expected label deliveries. Retain their identifiers independently of the files. Review the [API requirements](../docs/api.md) and [shadow evaluation procedure](SHADOW_TRIAL.md) with the owner.

If screening rules out training, the training records remain unread. The [V8 report](REPORT_TEMPLATE.md) is required even when no candidate qualifies. The site retains its records locally. Publication requires an approved summary, and dashboard listing requires separate consent.
