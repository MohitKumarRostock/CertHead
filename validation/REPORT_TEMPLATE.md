<a id="certhead-210-external-evaluation-report"></a>

# How to report an external evaluation of CertHead 2.1.0

This worksheet records what a team planned, what it observed and what another reviewer could check. A local copy covers one evaluation, including every attempt. The plan identifies the tests before they begin. Omitted experiments remain **Not run**. Bracketed prompts indicate where to enter results.

**Independent mathematical review.** The [worksheet for V3 and V5](INDEPENDENT_REVIEW.md) is the starting point. The [protocol](https://mohitkumarrostock.github.io/CertHead/validation.html) contains reference answers, so both V3 calculations must be recorded before reading it.

The [independent evaluation program](https://mohitkumarrostock.github.io/CertHead/participate.html) groups installation, model selection and the test of altered evidence (V1, V2 and V4) in one report. A study of a new application (V8) keeps the [application plan](APPLICATION_PLAN.md) and any [site evaluation record](SHADOW_TRIAL.md) at the site.

**Public submissions are visible to everyone.** Only approved summaries and public or synthetic examples may be shared. Raw inputs, labels, identifying details, membership lists, confidential checksums, databases of privacy charges, live service URLs, logs, tokens and credentials must stay private. Suspected breaches, incorrect certificates and unauthorized predictions require [private reporting](https://github.com/MohitKumarRostock/CertHead/security/policy).

<a id="scope-and-provenance"></a>

## Who evaluated which claim?

| Field | Response |
|---|---|
| Short report title and date (UTC) | [Give a short title and the date in YYYY-MM-DD format.] |
| Evaluator credit | [Give a name, team or alias approved for public display.] |
| Relationship to the project | [Choose maintainer, collaborator, independent or undisclosed.] |
| Assistance and conflicts | [Describe project involvement, funding and implementation help. State whether any conflicts of interest apply.] |
| Scope and claim | [Which tests did the team plan? What outcomes did it expect? What are the limits of the claim and how many attempts were planned?] |
| Software | [Which version of certhead-ai did the team install? Was it a Python package file (wheel) or a source checkout? Give the verified public checksum or Git commit.] |
| Protocol and notebook versions | [Give the Git commit, retrieval date and any changes to the procedure or notebooks.] |
| Environment | [Record the operating system, Python version, relevant dependencies, hardware and runtime.] |
| Data setting | [Which public or synthetic data were used? If the model ran alongside an operating process without affecting decisions, describe this authorized shadow evaluation without identifying the site.] |
| Prior report | [Give a public reference if this submission follows an earlier report. Otherwise write “None”.] |

<a id="outcomes"></a>

## Which checks passed, failed or remained open?

A check can pass when the software refuses to predict. For example, a test of expiry succeeds if the service withholds a prediction once permission expires. The protocol defines **Pass**, **Fail**, **Inconclusive**, **Blocked** and **Not run**. Each condition needs a separate row. The results should include every attempt and the total number of observations behind each rate.

| ID | Experiment | Outcome | Expected and observed result | Evidence safe to share |
|---|---|---|---|---|
| V1 | Installation | Not run | [Compare the installed version and package hash with the release record.] | [Cite the public release record.] |
| V2 | Model selection | Not run | [Compare the five recorded decisions in the wind power simulation with the verifier’s output.] | [Give the public evidence identifier.] |
| V3 | Independent calculation | Not run | [Compare your saved calculation with the reference results.] | [Identify the worksheet and any public calculation.] |
| V4 | Altered evidence | Not run | [State which value you changed in a copy and why the verifier accepted or rejected it.] | [Identify the public test or procedure.] |
| V5 | Privacy accounting | Not run | [How was privacy loss bounded? What did the tests of the privacy database show?] | [Identify the relevant source files and tests.] |
| V6 | Insufficient evidence | Not run | [State the condition that should prevent a prediction and what the software did.] | [Identify the public example or protocol.] |
| V7 | Loss and renewal of permission | Not run | [Compare expected and observed changes after expiry, suspension and recertification.] | [Identify the source tests.] |
| V8 | External application | Not run | [State whether the integration met the protocol and whether any model qualified.] | [Cite an approved public source or state that evidence is retained locally.] |

<a id="reproduction-notes"></a>

## What would another team need to repeat the checks?

- **Steps.** [Give exact commands, source commit, permitted input descriptions and configuration. Describe any assistance needed.]
- **V2 and V4.** [Give the trusted evidence identifier, model sequence, report and log counts, deployment flag and privacy budget used in verification. What changed in the copy? Why was it rejected?]
- **V3.** [Describe your independent method and the source of the inputs. Give the exact minimum risk, row sums of the probability matrices and maximum probability ratios. Identify any checks that used supplied code.]
- **V5.** [What does one protected record represent? How are overlaps between datasets prevented? Give the maximum change in released statistics, noise parameters and largest probability ratio for one message. What happens on a retry? Which assumptions remain unverified?]
- **V6 and V7.** [What triggered each test? Were training records opened? When did permission change? Which predictions were withheld and when could they resume? Identify simulated clocks and fixed noise.]
- **Discrepancies.** [List departures from the plan, unresolved questions, inconclusive results, limitations and follow-up actions.]

<a id="new-application-supplement-for-v8"></a>

<a id="application-supplement-for-v8"></a>

## What happened in the new application (V8)?

- **Plan before data access.** [Give the date, protected unit, task, feature extraction function (encoder), preprocessing, selected feature, target limits and reference model. What costs, review limit, primary outcome, stopping rule and human alternative did the site specify?]
- **Study design.** [Where is the public or locally retained plan? How did the site rule out overlapping records? Give dataset sizes, the schedule for receiving outcomes, observed or simulated times, repetitions and privacy budgets. Keep site identifiers private.]
- **Operational result.** [Give approved totals, including all refusals. Did verification reproduce the decisions? Which models qualified and when could they predict? Report expected savings against the reference model and expected review workload in defined units. Include elapsed time and peak memory if measured.]

Each planned period needs a row even when no evaluation took place. The [published certificates](https://mohitkumarrostock.github.io/CertHead/certificates.html) define the order of all nine results. Include inconclusive results. Confidential details stay at the site.

| Period and record count | Models tested and qualifying | Selected model or none | Results of checks 1–9 | Decision and reason |
|---|---|---|---|---|
| [Identify the period and record count.] | [Give both counts.] | [Give the model index or “None”.] | [Give all nine results for each model tested or write “No evaluation”.] | [Explain the decision.] |

**Conclusion.** [What does the evidence establish? Which claims remain untested?]

<a id="sharing-and-review"></a>

## Who may see the summary?

The full worksheet stays at the site. Sharing a summary is optional. The [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) accepts a report without GitHub. It asks for consent to maintainer review. Public listing and the additional V8 details each have a separate consent choice.

A [GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) is public immediately, even if the contributor declines dashboard listing. The following record documents consent to public sharing.

- [ ] I have reviewed this summary for sensitive data and have permission to publish the included material.
- [ ] I consent to the date, project relationship, scope, outcome, review status and links to the public issue and review appearing on the [validation dashboard](https://mohitkumarrostock.github.io/CertHead/dashboard.html). The issue provides attribution.
- [ ] For V8, this choice applies only if I consent to dashboard listing. I consent to publication of the application and encoder registration numbers and whether the trial observed a real industrial process. The reviewer assigns the two numbers independently of any site identifiers.

If the first box is unchecked, keep the report private. Consent to publish the summary does not imply consent to a dashboard listing.

**Review record.** [Give the review date, reviewer credit, independence assessment, evidence checked and limits on reproducibility. Record Submitted, Verified, Disputed or Withdrawn and explain the decision. Link any corrections. Withdrawn reports leave the active totals.]
