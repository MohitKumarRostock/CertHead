# System architecture

The application owns the encoder, the data and the release policy. CertHead supplies the training, assessment, privacy-preserving inference and verification logic. Separate the decisions that require access to raw records from those that can be reconstructed from released evidence.

## Follow one prediction

The application chooses a [fixed encoder](own-data.md#choose-an-encoder) and a public design. It fits the prediction head using statistics released with differential privacy, then evaluates the locked candidates on a separate labeled cohort. At inference, the sender encodes one new input locally. The receiver can turn the released symbol into both a prediction and a review flag without asking for a second draw.

The [privacy argument](privacy.md) covers the specified releases. The [nine requirements](certificates.md) determine whether a head qualifies. A separate [live authority](operations.md) checks whether a request is still permitted.

## Inside the trusted environment

| Stage | Reads | Produces | What can stop the run |
|---|---|---|---|
| Design | Public records, fixed encoder, range, costs and review capacity | Plan, comparator and expected identifier | Incompatible dimensions, invalid ranges or missing public event classes |
| Screen | One protected cohort | A table released with differential privacy and a decision about fitting | Insufficient evidence of an opportunity |
| Fit | Another protected cohort, after the screen | Locked candidate list derived from privacy-preserving summary statistics and the public reference | Reused identities or an incomplete release |
| Assess | The next declared labeled cohort | Simultaneous intervals and a decision for each head | Missing support, failed requirement, uncertainty or process interruption |
| Serve | An authorized new input and the live ledger | A randomized symbol | Repeated identity, obsolete authorization, expiry or unavailable authority |

**The ledger and the evidence have different jobs.** The ledger remembers privacy charges, claimed records, clock observations and current permission. The evidence describes what the released statistics imply. Copying a verified export cannot restore a model's live permission.

## At the prediction boundary

1. A trusted caller presents one new input, a stable opaque identity and the expected decision ID.
2. The sender checks that the grant is current and reserves the one permitted draw. It runs the local encoder and routes the feature vector through the locked rule.
3. Randomized response produces a symbol. The sender rechecks authority before returning it.
4. The receiver uses the authorized decoder to map the symbol to a score. The same score determines whether to review.

The raw vector, route, identifiers, ledger and labels stay local. A detached decoder can continue to map old symbols. A remote integration must manage decoder versions and revocation. The supplied loopback service is for trusted processes on one host.

## Keep the evidence reproducible

The plan fixes the role sizes, cutpoints, time limits and review policies. An assessment event records which earlier event it extends, the candidate reports and the selected head. A decision ID depends on this content. Retain the expected IDs outside the evidence directory.

For the wind demonstration, the verifier also checks delivery times and the sequence of messages and label joins. The replay reads previously released statistics. It cannot establish the integrity of the original instruments, clock or sampling process.

## Which information crosses each boundary?

![The local sender checks the live grant and sends one symbol to the decoder. A separate verifier reads released evidence and a retained ID.](flow.svg)

A reviewer can reproduce a decision without the live authority. A sender needs the authority even when the evidence is unchanged. In the wind study, the reviewer could still confirm the earlier nine passes throughout the nine days when the sender withheld requests.

## Package map

| Purpose | Module or interface |
|---|---|
| Public encoder contracts | `certhead.adapters` |
| Design, training and inference | `certhead.Task`, `certhead.Inference` |
| Persistent authority | `certhead.PrivacyLedger`, `certhead.Renewal` |
| Scheduled assessments | `certhead.monitor20`, `certhead.live20` |
| Current arithmetic and second calculation | `certhead.monitor_math19`, `certhead.audit19` |
| Trial replay and chronology | `certhead.review20`, `certhead.audit20` |

Numbered modules retain the implementation associated with each release. Prefer the [public Python interface](api.md) for new integrations.
