# CertHead 2.1.0 external evaluation report

Keep a local copy and complete the sections relevant to your evaluation. Record the planned checks before running them. Mark skipped experiments **Not run**. Replace bracketed prompts with your responses before sharing a summary.

**For an independent calculation, begin with the [worksheet for V3 and V5](INDEPENDENT_REVIEW.md).** Complete the V3 calculation before reading the [protocol](https://mohitkumarrostock.github.io/CertHead/validation.html), which contains reference answers.

For the [independent evaluation program](https://mohitkumarrostock.github.io/CertHead/participate.html), report V1, V2 and V4 together when reproducing the published decisions. For V8, keep the [application plan](APPLICATION_PLAN.md) and any [site evaluation record](SHADOW_TRIAL.md) at the site.

**Public submissions are visible to everyone.** Share only approved summaries and synthetic or public examples. Exclude raw inputs, labels, identifying details, membership lists, confidential checksums, ledger files, live service URLs, logs, tokens and credentials. Use [private reporting](https://github.com/MohitKumarRostock/CertHead/security/policy) for suspected breaches, incorrect certificates or unauthorized predictions.

## Scope and provenance

| Field | Response |
|---|---|
| Short report title and date (UTC) | [Give a short title and the date in YYYY-MM-DD format.] |
| Evaluator credit | [Give a name, team or alias approved for public display.] |
| Relationship to the project | [Choose maintainer, collaborator, independent or undisclosed.] |
| Assistance and conflicts | [Describe project involvement, funding and implementation help. State whether any conflicts of interest apply.] |
| Scope and claim | [Identify the experiments, expected outcomes, limits of the claim and planned number of repetitions.] |
| Software | [Confirm the certhead-ai version. State whether you used a wheel or source checkout. Give the verified public file hash or Git commit.] |
| Protocol and notebook versions | [Give the Git commit, retrieval date and any changes to the procedure or notebooks.] |
| Environment | [Record the operating system, Python version, relevant dependencies, hardware and runtime.] |
| Data setting | [Identify the public or synthetic data used. For an authorized shadow evaluation, describe the setting without identifying the site.] |
| Prior report | [Give a public reference if this submission follows an earlier report. Otherwise write “None”.] |

## Outcomes

Choose **Pass**, **Fail**, **Inconclusive**, **Blocked** or **Not run** according to the protocol. Report the software’s decision separately from the experiment’s outcome. For example, if the expected behavior is to withhold a prediction, observing that refusal can constitute a pass. Include every attempt and give the denominator for each rate. Use a separate row for each condition tested.

| ID | Experiment | Outcome | Expected and observed result | Safe evidence reference |
|---|---|---|---|---|
| V1 | Installation | Not run | [Compare the installed version and package hash with the release record.] | [Cite the public release record.] |
| V2 | Model selection | Not run | [Compare the five recorded decisions in the wind power simulation with the verifier’s output.] | [Give the public evidence identifier.] |
| V3 | Independent calculation | Not run | [Compare your saved calculation with the reference results.] | [Identify the worksheet and any public calculation.] |
| V4 | Altered evidence | Not run | [State which value you changed in a copy and why the verifier accepted or rejected it.] | [Identify the public test or procedure.] |
| V5 | Privacy accounting | Not run | [Summarize the derivation and the ledger test results.] | [Cite the relevant source files and tests.] |
| V6 | Insufficient evidence | Not run | [State the condition that should prevent a prediction and what the software did.] | [Identify the public example or protocol.] |
| V7 | Expiry, suspension and recertification | Not run | [Compare the expected and observed changes in authorization.] | [Identify the source tests.] |
| V8 | External application | Not run | [State whether the integration met the protocol and whether any model qualified.] | [Cite an approved public source or state that evidence is retained locally.] |

## Reproduction notes

- **Steps.** [Give exact commands, source commit, permitted input descriptions and configuration. Describe any assistance needed.]
- **V2 and V4.** [Record the trusted public evidence identifier, sequence of selected models, counts of reports and journal entries, deployment flag and privacy expenditure during verification. Describe the deliberate change to the evidence and the reason for rejection.]
- **V3.** [Describe your independent method and the source of the inputs. Give the exact minimum risk, row sums of the probability matrices and maximum probability ratios. Identify any checks that used supplied code.]
- **V5.** [Define the protected unit. State how records are kept disjoint. Provide the sensitivity, noise parameters, local probability ratio, behavior on retries and assumptions that remain unverified.]
- **V6 and V7.** [Describe the triggering condition, whether training records were read, changes in authorization, withheld predictions and conditions for resuming. Identify any simulated time or fixed noise.]
- **Discrepancies.** [List departures from the plan, unresolved questions, inconclusive results, limitations and follow-up actions.]

<a id="new-application-supplement-for-v8"></a>

## Application supplement for V8

- **Decision registered before data access.** [Give the date, protected unit, task, fixed encoder, preprocessing, selected feature, clipping range and reference model. Specify costs, the review limit, primary outcome, stopping rule and alternative human procedure.]
- **Study design.** [Identify the public plan or state where the site retains it. Describe disjointness checks, dataset sizes, label schedule, observed or simulated timing, repetitions and privacy budgets. Keep site identifiers private.]
- **Operational result.** [Give approved aggregate results and counts of all refusals. Report whether the verifier reproduced the decisions, whether any model qualified and when predictions were authorized. State expected savings against the reference model and expected review workload with units. Include elapsed time and peak memory if measured.]

Use one row for each planned evaluation period, including periods without an evaluation. Record all nine outcomes in the order of the [published certificates](https://mohitkumarrostock.github.io/CertHead/certificates.html), including any inconclusive result. Keep confidential details at the site.

| Cohort and size | Candidates evaluated and qualifying | Selected head or none | Status of checks 1–9 | Decision and reason |
|---|---|---|---|---|
| [Identify the period and record count.] | [Give both counts.] | [Give the prediction head index or “None”.] | [Give nine results for each evaluated candidate or write “No evaluation”.] | [Record the decision and explain why it followed.] |

**Conclusion.** [What does the evidence establish? Which claims remain untested?]

## Sharing and review

Keep the full worksheet locally. If you choose to submit a summary, use one route only. The [report form](https://certhead-evaluation.coyswordfish5.chatgpt.site/) works without GitHub. It first requests consent for maintainer review. It then offers separate choices for a public listing and the additional V8 details.

A [GitHub issue](https://github.com/MohitKumarRostock/CertHead/issues/new?template=validation.yml) is public immediately, even if you decline dashboard listing. Use the following consent record for public sharing.

- [ ] I have reviewed this summary for sensitive data and have permission to publish the included material.
- [ ] I consent to the date, project relationship, scope, outcome, review status and links to the public issue and review appearing on the [validation dashboard](https://mohitkumarrostock.github.io/CertHead/dashboard.html). The issue provides attribution.
- [ ] For V8, this choice applies only if I consent to dashboard listing. I consent to publication of the application and encoder registration numbers and whether the trial observed a real industrial process. The reviewer assigns the two numbers independently of any site identifiers.

If the first box is unchecked, keep the report private. Consent to publish the summary does not imply consent to a dashboard listing.

**For the reviewer.** [Record the review date, reviewer credit, independence assessment, evidence checked and limits on reproducibility. Choose Submitted, Verified, Disputed or Withdrawn and explain the decision. Link any corrections and exclude withdrawn reports from active counts.]
