# Joint assessment under uncertain dependence

## Evidence and terms

The two JSON files follow the examples exactly. All numerical inputs except score ticks and the original census counts are reduced, nonnegative rational strings, such as `"0"`, `"1/20"` or `"3"`. Unrecognized, duplicate or missing keys are rejected. Files are UTF-8, at most 1 MiB. The ordinary rational input limit is 120 characters. The bounds in `ws` and `wt`, `max_factor`, `fidelity`, the bridge cap, pooled delay and both charges permit 4,096 characters for reuse of exact boundaries. Proof entries also have a 4,096 character limit. Intermediate values can grow. Use trusted, modest inputs within available resources.

In group i let W denote error in a common underlying answer, S primary absence and T alternative absence. Both absences have probability m. A failed response is either wrong or absent. Positions are independent conditional on the groups. The share of the second group may range from 1/4 through 3/4. One completion fixes both conditional tables across this range.

- `groups` contains two objects. `error` is the fixed probability e of W. The closed intervals `ws`, `wt`, `st` bound the probabilities x, y, g that both named indicators equal one. `ratio` contains multipliers r and u for the triple intersection t, with r e g ≤ t ≤ u e g. The lower multiplier lies in [0,1]. A null upper multiplier omits that restriction. Nonnegative cell masses apply throughout. Empty evidence sets are rejected.
- `miss` is m. `ticks` gives two increasing integers from zero to four. Division by four yields the scores on a negative and positive report. Each position independently reports S truthfully with probability 4/5.
- `schedule` is `expected` for a five-position decision with possible skip or `blocks` for a ten-position decision with one call. The [decision rule](https://mohitkumarrostock.github.io/CertHead/joint.html#decision-rule-for-consulting-a-second-source) gives both schedules and their selection probabilities. The original derivation appears in [Section 2 of the Phase 12.25 report](https://github.com/MohitKumarRostock/CertHead/blob/c5c9cbdd162869eca9fb6e0b385e0c1605e429a7/research/12.26/CertHead-Phase-12.25.pdf#page=3). Only a timely call with a positive report substitutes the alternative.
- `timing` is either `{"kind":"pooled","delay":"1/20"}` for an upper fraction of late calls in aggregate, or for example `{"kind":"pointwise","low":"19/20","high":"1"}` for bounds on timeliness conditional on every complete state of a positive call. These are different evidence requirements.
- In the separate terms, `per_request` and `per_call` give charges h and v. `max_factor` is a likelihood ratio ceiling B ≥ 1, corresponding to a pure privacy parameter log B.
- `observer` is one of `instruction_only`, `instruction_and_selected_report`, `instruction_and_score`, `all_reports_and_instruction`, `instruction_and_supplier` or `instruction_and_audit`. The last alone requires `fidelity` in [1/2,1]. Its bit independently reports the supplying procedure correctly with that probability. True supplier identity must remain hidden through other channels.

The protected change is one primary absence indicator before reporting. The observation is confined to one decision and the declared channel. There is no guarantee for text, training, public inputs, timing traces, repeated releases or other recipients.

## Decisions and witnesses

Let P and Q be the primary and alternative failure probabilities, F the largest intervention failure under the timing contract, and c the call probability per request. For every price multiplier λ in [0,1] the respective costs are

- P + λ/100,
- Q + λ/50,
- F + λ/100 + λc/50 + 1/250 + h + vc.

The squared loss for predicting primary failure must be at most 1/5. Intervention failure and the conditional primary failure among uncalled positions must each be strictly below 1/5. Both cost savings must be strictly positive. The uncalled margin is multiplied by 1−c. Gross improvement is reported separately.

`qualifying` describes how many compatible completions pass the risk and cost requirements at all permitted shares. With privacy satisfied, `all` gives `supported`, `some` gives `unresolved` and `none` gives `excluded`. A failed uniform privacy test gives `excluded`. Only `supported` has `robust_supported` true. All permissions for operations, release and commercial use remain false. Here the joint absence rate belongs to the uncertain distribution. Phase 12.38 treated its range as an operating requirement within a fixed census. The weaker labels can therefore differ even when universal support agrees.

The [joint feasibility argument](https://mohitkumarrostock.github.io/CertHead/joint.html#joint-feasibility-under-incomplete-evidence) distinguishes separate extrema from the existence of a single qualifying pair of tables. The [release implementation](https://github.com/MohitKumarRostock/CertHead/tree/v2.2.0/src/certhead/joint) fixes the optimization and verification procedures for this version.

Each `minima` entry contains its own attaining second-group `share`, two conditional `tables` in binary W,S,T order from 000 to 111, and exact primal and dual witnesses. The first eight primal entries are x,y,g,t for each group multiplied by its share. The ninth is the second share. A tenth, when present, represents the nonnegative useful mass left after delay. In `best_loss` and `joint_slack` the intersections are unweighted and the ninth entry is the common slack shifted up by 4+h+v. Dual multipliers refer to named constraints. A null `joint_slack` indicates infeasible simultaneous loss constraints. Its sign otherwise decides existence. Its affine value need not be the physical worst saving. `verify` checks feasibility and equality of objective values and reconstructs the observation limits without rerunning the optimizer.

`radius` intersects the existing evidence with absolute bounds d on x−em and y−em in both groups. The centered set must be feasible. For a sensitivity study that relaxes separate independence, start with `marginal.json`. States are `no_support`, `entire_domain` or `bounded`. Check `inclusive` at a boundary. This diagnostic is recomputed separately. A decision at a proposed cap requires issuing and verifying a record for that cap.

