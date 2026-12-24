# Register an external application

**CertHead 2.1.0 · Phase 2 · V8**

Save a copy outside the repository. Complete the plan with the site or data owner **before opening protected measurements**. Keep the dated original and any approval records locally. One plan covers one application and one fixed encoder.

## Choose a question

These are proposed designs. Neither has been evaluated here.

| Decision | Target and event | Fixed encoder and score |
|---|---|---|
| Which parts would warrant visual review? | Binary defect label from an independent inspection. A confirmed defect is 1. | A local ONNX image classifier returning two probabilities in the order acceptable, defective. Freeze resizing, normalization and class order. Use the defect probability at `score_index=1`. |
| Which production batches would warrant a check for high energy use? | Energy per batch, clipped to predeclared lower and upper bounds in kWh. The event starts at their midpoint. | A prefit tabular transformer using only measurements available at batch start. Use `SklearnEncoder` with `method="transform"` and a fixed standardized load feature at `score_index=0`. |

Verify the output order on public examples. Document any alternative design. Use different application tasks and different encoders for the two application contributions. Changing a cutpoint or renaming an encoder does not create a second application.

## Complete the registration

| Field | Local record |
|---|---|
| Provenance | [Date, owner, evaluator, reviewer, project relationship, assistance, approvals, environment and protocol revision] |
| Claim | [Task, current decision, primary comparison, acceptance rule, planned attempts and stopping rule] |
| Setting | [Historical, simulated or prospective. State which timing, costs and outcomes are observed.] |
| Encoder | [Local model version, integrity check, preprocessing, feature order and evidence of independence from protected values] |
| Task | [Binary or bounded regression, target definition, range and units where applicable, label source, missing-label rule] |
| Design | [Public reference, benchmark features and `ambient`, score index, 1–3 ordered cuts chosen on public information, comparison family] |
| Schedule | [Privacy unit, role sizes, 1–5 assessment windows, label deadlines, authorization lifetime and minimum switching gain] |
| Decision costs | [Units, miss, false alarm, review cost and expected review capacity for each period] |
| Fallback | [Responsible person, existing human process, escalation route, conditions for stopping and resuming] |

Use the [registered nine requirements](../docs/certificates.md) unchanged. Preserve central ε ≤ 1 per disjoint protected record and local ε ≤ 2 for one authorized symbol per fresh input, both with δ = 0. Confirm that the unit matches the intended claim. Repeated records do not establish a whole-machine or whole-person guarantee.

## Before starting

- [ ] Install `certhead-ai==2.1.0` using [V1](https://mohitkumarrostock.github.io/CertHead/validation.html#v1-install-from-a-clean-environment). Test the [encoder and public design](../docs/own-data.md) locally. Freeze the comparator and all choices before protected access.
- [ ] Verify disjoint reference, screening, training, assessment and service groups against prior studies. Check aliases. Use one [persistent trusted ledger](../docs/privacy.md) and fixed rosters independent of measured values.
- [ ] Save the plan and delivery manifest. Retain their IDs independently. Review the [API requirements](../docs/api.md) and [shadow procedure](SHADOW_TRIAL.md) with the owner.

Complete the [V8 report](REPORT_TEMPLATE.md) even if no head qualifies. A stopped screen leaves training closed. Keep site material private. Only an authorized summary may be posted publicly. Dashboard listing requires separate opt-in.
