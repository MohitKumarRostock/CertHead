# Register an external application

**CertHead 2.1.0 · V8 · Application evaluation**

One plan covers one prediction task and one fixed encoder. Save a local copy outside the repository. Complete it with the site or data owner **before accessing protected measurements**. Keep the dated plan and approvals at the site.

## Choose a question

The following examples illustrate possible study designs. Neither example reports an evaluation result.

| Decision | Target and positive class | Fixed encoder and selected feature |
|---|---|---|
| Which parts warrant visual inspection? | An independent inspection assigns label 1 to a defective part and 0 to an acceptable part. | A local ONNX image classifier returns two probabilities in the order acceptable, defective. Specify image resizing, normalization and class order in advance. Select the defect probability with `score_index=1`. |
| Which production batches warrant a check for high energy use? | The target is energy per batch in kWh, clipped to a specified range. A batch counts as positive if its measured energy reaches or exceeds the midpoint of that range. | A fitted tabular transformer uses only measurements available at the start of the batch. Set `SklearnEncoder` to `method="transform"`. Place the standardized load feature first and select it with `score_index=0`. |

Verify feature order using public examples. If you choose another design, describe the task and encoder below. To count as two distinct applications, two studies must use different prediction tasks and different encoders. Changing an interval boundary or renaming the same encoder is insufficient.

## Complete the registration

| Field | Local record |
|---|---|
| Provenance | [Record the date, site or data owner, evaluator and reviewer. State each person’s relationship to the project. Describe assistance, approvals and the computing environment. Identify the protocol by its commit.] |
| Claim | [Describe the current decision process and the task being evaluated. Specify the primary comparison, acceptance criterion, number of planned attempts and stopping rule.] |
| Setting | [Identify historical observations, simulations and prospective measurements. For timing, costs and outcomes, state which values the site measures and which it assumes.] |
| Encoder | [Identify the local model and its version. Describe how to verify its weights, preprocessing and feature order. Explain how the site fixed these choices independently of the protected values.] |
| Task | [Choose binary classification or bounded regression. Define the target, its range and units, the source of labels and the procedure for missing labels.] |
| Design | [Describe the public reference data and model. List the features available to the reference model and their count, `ambient`. Specify the candidate feature, its zero-based index, one to three ordered thresholds chosen from public information, and the family of rules used for excess risk.] |
| Schedule | [Define the protected unit and the number of records in each dataset. Specify one to five evaluation windows, label deadlines, authorization lifetime and the minimum expected cost saving required to switch models.] |
| Decision costs | [Choose a common unit and specify the cost of a missed positive case, a false alarm and each review. For each period, state the maximum expected fraction of cases the team can review.] |
| Fallback | [Name the responsible person. Describe the existing human procedure, who handles exceptions, when to stop predictions and what permits them to resume.] |

Keep the [nine requirements](../docs/certificates.md) fixed throughout the study. Central differential privacy covers replacement of one record at a fixed position in disjoint datasets (ε ≤ 1, δ = 0). Local differential privacy covers one authorized randomized message per input under a fixed model (ε ≤ 2, δ = 0).

Check that the privacy unit matches the study claim. A guarantee for one measurement does not automatically apply to all measurements from one machine or person.

## Before starting

- [ ] Install `certhead-ai==2.1.0` using the [V1 installation procedure](https://mohitkumarrostock.github.io/CertHead/validation.html#v1-install-from-a-clean-environment). Test the [encoder and study design](../docs/own-data.md) locally with public data. Fix the reference model, preprocessing and evaluation criteria before accessing protected values.
- [ ] Check for overlap among the public reference, screening, training, evaluation and inference records. Include records from other studies and check for multiple identifiers referring to the same record. Define membership independently of measured values and use one [persistent privacy ledger](../docs/privacy.md).
- [ ] Save the plan and the file specifying expected label deliveries. Retain their identifiers independently of the files. Review the [API requirements](../docs/api.md) and [shadow evaluation procedure](SHADOW_TRIAL.md) with the owner.

If screening stops the study, leave the training records unread. Complete the [V8 report](REPORT_TEMPLATE.md) even if no candidate qualifies. Keep site records local. Only an approved summary may be published. Listing that summary on the dashboard requires separate consent.
