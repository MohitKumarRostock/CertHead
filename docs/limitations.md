# Scope and limitations

**Trustworthy AI has a specific scope here.** CertHead provides evidence about a particular prediction head, privacy mechanism and decision policy. The certificates do not establish fairness across groups, robustness to distribution shift, the safety of an autonomous system or compliance with a regulatory regime. Each needs its own evidence.

The guarantees apply to the specified task adaptation and inference protocol. They do not certify how a pretrained encoder was originally trained. A privacy review must identify the protected record, the released information and the trusted environment.

A site pilot starts with a decision that a person can review. Define the action to take when evidence is missing before requesting any predictions. The software can withhold a symbol, but it cannot arrange a human handoff, verify a replacement measurement or operate equipment.

## What does an unresolved result mean?

A requirement may be unresolved because there are too few positives, an interval crosses a threshold or the released table lacks the requested group. Withhold the affected decision and document the reason. A missing group cannot be recovered by relabeling a score interval. See the [experimental safeguards](assurance.md) and the [retrospective results](evidence.md#five-completed-industrial-cohorts).

## Questions to settle before a pilot

| Question | Consequence |
|---|---|
| What is the unit of privacy? | Protecting a single item or timestamp does not protect all items belonging to a person or every reading of a machine. Repeated or linked identities require new accounting. |
| Is the encoder genuinely fixed? | Training a representation on the protected cohort or tuning its cutpoints after inspection can invalidate the stated analysis. Bind preprocessing and weights to a controlled identity. |
| Can the site justify the benchmark? | A gain over a weaker comparator may reflect its available inputs. Evaluate against the actual incumbent and document the differences. |
| Are labels available for every planned record? | Missingness can change the target population and the privacy assumptions. Reject incomplete batches under this profile and preserve the ledger. |
| How are rare events handled? | Too little support can leave recall or the false alarm rate inconclusive. Register an adequate sample and a human fallback in advance. |
| What happens when permission ends? | Stop new predictions. Do not extend the window, restore an old database or reinterpret a prior pass as current permission. |

## Interpretation of risk

The nine-check profile covers fixed cohorts. It averages over the randomized response mechanism. It does not certify future months, unseen sites, individual predictions, subgroups, peak queue sizes or a hard service-level limit. A change in a model’s relative benefit can come from the benchmark improving.

The mathematical core also includes methods for independent population samples and fixed binary pools. Those claims need their own assumptions. They do not automatically apply to a chronological industrial replay.

## Integration boundaries

Use the supplied local HTTP sender only inside a trusted process boundary. Network deployment, trusted time, anti-rollback storage, sensor provenance, access control and operator training are site responsibilities. The included code has no independent security review or regulatory approval. The simulation used no hardware intervention.

The release supports a single fixed score feature divided into two to four intervals for the pilot candidates, a midpoint threshold and at most five assessment periods. Changing these features requires checking the comparison family and the simultaneous coverage calculation. A sixth batch is outside this profile.
