<a id="certhead-210-model-selection-and-verification-report"></a>

<a id="did-certhead-210-reproduce-the-five-model-choices"></a>

# Reproduction of model selection decisions in CertHead 2.1.0

<a id="certhead-210-wind-reproduction"></a>

This worksheet documents one attempt to reproduce five model selections from a simulation using historical wind measurements. It covers installation, model selection and detection of altered evidence. The published results suffice for all three checks without access to the original turbine measurements. Each attempt requires a separate local copy.

<a id="before-running"></a>

<a id="what-did-you-plan-to-test"></a>

## Test plan

- Date and kit identifier — [fill in]
- Number of planned attempts and current attempt number — [fill in]
- Operating system and Python version — [fill in]
- Planned installation method — [fill in]
- Relationship to the project, prior involvement and conflicts of interest — [fill in]
- Expected assistance from people or software tools — [fill in]
- Planned procedure and any deviations from the published checks — [fill in]

<a id="observations"></a>

<a id="what-happened-on-this-attempt"></a>

## Results for this attempt

The local JSON file records the program’s results. The report explains any differences between these results and the evaluator’s observations. The JSON file remains private.

Each test has its own outcome.

- **Pass** means that all stated conditions held.
- **Fail** means that an observation contradicted a stated condition.
- **Inconclusive** means that the available evidence could not resolve the question.
- **Blocked** means that a missing prerequisite prevented the test.
- **Not run** means that you did not attempt the test.

| Check | What counts as a Pass? | Outcome | What did you observe? |
|---|---|---|---|
| V1 · Installation | The checksum of the Python package file (wheel) matches the published value. Installation in a clean environment and the dependency check both succeed. The program reports CertHead 2.1.0. | Not run | |
| V2 · Model selection | The verifier accepts the original export with the published evidence identifier. The [expected results](https://mohitkumarrostock.github.io/CertHead/validation.html#v2-reproduce-model-selection-decisions) match, including all five decisions. Verification uses no further privacy budget and grants no permission to deploy. | Not run | |
| V4 · Changed evidence | The original export passes verification. Increasing the report count by one in a copy causes rejection with a nonzero exit status because the evidence differs. An unrelated error leaves the result inconclusive. | Not run | |

<a id="what-evidence-explains-the-results"></a>

### Supporting evidence and interpretation

- Did the wheel come from PyPI or a saved file? What was the script checksum? How did the attempt differ from the plan? — [fill in]
- For V2, which evidence identifier, sequence of selected models (heads) and decisions did the verifier report? — [fill in]
- How many records, model reports, log entries, issued predictions and matched outcomes were there? How many requests arrived after permission expired? — [fill in]
- For V4, what were the original and changed counts? What exit status and reason for rejection did you see? — [fill in]
- What did the separate Python program report? How many days elapsed between expiry and the next decision? Did its results agree with the command-line verifier? — [fill in separately]
- Why did the service withhold predictions after the model had met all nine requirements? — [fill in]
- If the attempt stopped, which step did it reach? — [fill in]
- Describe unexpected results, limits of the test, time spent and assistance received. — [fill in]

<a id="optional-submission"></a>

<a id="which-details-may-be-shared"></a>

## Consent to publication

The [reporting options](https://mohitkumarrostock.github.io/CertHead/evaluation.html) cover V1, V2 and V4 together in a single approved summary. A GitHub issue immediately makes both the report and the posting account public. Dashboard listing requires separate consent.

Personal details, raw records, checksums of private files, credentials, logs and privacy databases must remain private. The [confidential reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy) covers suspected incorrect certificates, privacy breaches and unauthorized predictions.
