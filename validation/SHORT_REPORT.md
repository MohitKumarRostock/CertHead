# CertHead 2.1.0 model selection and verification report

<a id="certhead-210-wind-reproduction"></a>

For each attempt, record the outcome of the installation, model selection and evidence integrity checks in a separate local report. The test uses published results from a simulation with historical wind turbine measurements. It requires no raw turbine measurements.

## Before running

- Date and kit identifier — [fill in]
- Number of planned attempts and current attempt number — [fill in]
- Operating system and Python version — [fill in]
- Planned installation method — [fill in]
- Relationship to the project, prior involvement and conflicts of interest — [fill in]
- Expected assistance from people or software tools — [fill in]
- Planned procedure and any deviations from the published checks — [fill in]

## Observations

Use the local JSON file to check your notes. Describe what you observed in your own words. Explain any disagreement with the automated result. Keep the JSON file out of the public report.

Choose an outcome for each experiment.

- **Pass** means that all stated conditions held.
- **Fail** means that an observation contradicted a stated condition.
- **Inconclusive** means that the available evidence could not resolve the question.
- **Blocked** means that a missing prerequisite prevented the test.
- **Not run** means that you did not attempt the test.

| Check | Conditions for a Pass | Outcome | What did you observe? |
|---|---|---|---|
| V1 · Installation | The wheel hash matches the published value. The package installs in a clean environment, the dependency check succeeds and the program reports CertHead 2.1.0. | Not run | |
| V2 · Model selection | The verifier accepts the original export with the published evidence identifier. All [V2 results](https://mohitkumarrostock.github.io/CertHead/validation.html#v2-reproduce-model-selection-decisions) match, including all five decisions. Verification consumes no additional privacy budget and grants no permission to deploy. | Not run | |
| V4 · Altered evidence | The original export passes verification. Increasing the number of reports by one in a copy causes the verifier to exit with a nonzero status specifically because the evidence differs. An unrelated error leaves the result inconclusive. | Not run | |

Record the details below for each attempt.

- Did you install the wheel from PyPI or from a saved file? Give the script hash and describe any departures from the plan. — [fill in]
- For V2, what evidence identifier, sequence of prediction heads and sequence of decisions did the verifier report? — [fill in]
- How many records, candidate reports, event log entries, issued predictions, matched labels and requests after expiry did you observe? — [fill in]
- For V4, give the report counts before and after the change, exit status and reason for rejection. — [fill in]
- What result did the separate Python program report? How many days elapsed between expiry and the next decision? Did either result differ from the command-line verifier’s output? — [fill in separately]
- Why did the service withhold predictions after the model had met all nine requirements? — [fill in]
- If the attempt stopped, which step did it reach? — [fill in]
- Describe unexpected results, limits of the test, time spent and assistance received. — [fill in]

## Optional submission

Review the [reporting options](https://mohitkumarrostock.github.io/CertHead/evaluation.html). Summarize your observations for V1, V2 and V4 in one report. Share only information approved for release. Dashboard listing requires separate consent. A public GitHub issue identifies the posting account.

Exclude personal details, raw records, hashes of private files, credentials, logs and privacy ledgers. [Use private reporting](https://github.com/MohitKumarRostock/CertHead/security/policy) for suspected incorrect certificates, privacy breaches or unauthorized predictions.
