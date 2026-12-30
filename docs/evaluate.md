---
title: Evaluating a decision to seek assistance in CertHead 2.2.0
description: Review the mathematics, reproduce three software decisions or plan a study of when an AI service should ask for help.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.2.0 &nbsp; / &nbsp; Research and industry</div>

<a id="independent-evaluation-of-private-intervention"></a>

<a id="how-can-you-test-the-decision"></a>

# Evaluating a <span class="ch-name">request for help</span>

Asking a second source for help can prevent a failure. The call also costs resources and may reveal that the first source lacks evidence. CertHead 2.2.0 tests whether one rule for making calls meets the stated privacy, risk and cost requirements together.

<div class="ch-links" markdown="1">

[Download the evaluation kit](intervention/CertHead-2.2.0-Evaluation.zip) [Compare the costs](intervention/cost.html)

</div>
</div>

**For an independent mathematical review**, start with the [worksheet without answers](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/worksheet.md). A dated record of the reasoning and results should come before reading any solution, example or program output.

<a id="three-ways-to-contribute"></a>

<a id="which-question-would-you-like-to-answer"></a>

## Three questions about the same decision

| Question | How to investigate | What to record |
| --- | --- | --- |
| Can you reproduce the decisions? | Use the software to check three cases. Then change a result, the evidence and the rules for what a recipient can see, one at a time. | Whether installation worked, which results matched and whether the software detected each change. |
| Does the mathematics support the claim? | Consider a rule that can request help for one of five requests. Calculate how much the call can reveal and at what price a call stops saving cost. | The assumptions, the reasoning, examples that attain the limits and a comparison with all possible cases in the exercise. |
| Could a service benefit? | Compare the proposed rule with the current process. Consider what each person or system can see and what each option costs. | A [local study plan](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/field-plan.md) covering outcomes, missing evidence, uncertainty and reasons to stop. |

The mathematical exercise assumes timely calls and correct answers whenever available. The software examples allow delays and errors. Both protect one fact, whether the first source has the answer to one request. The privacy comparison excludes the text of a request or answer and repeated disclosures.

<a id="reproduction-with-the-public-software"></a>

<a id="what-does-the-software-check"></a>

## Reproducing the software decisions

The [checksum](intervention/CertHead-2.2.0-Evaluation.zip.sha256) identifies the tested archive of 30 December 2026. The [source files](https://github.com/MohitKumarRostock/CertHead/tree/main/evaluation/2.2.0) include the worksheet, a separate solution, the programs and a report template.

The commands below run in the extracted folder with Python 3.10 or later in a new virtual environment. The first installs the [Python package](https://pypi.org/project/certhead-ai/2.2.0/) after checking its file identifier. The second displays the results locally. The kit also describes offline installation.

~~~sh
python -I -m pip install --only-binary=:all: --no-deps --require-hashes -r requirements.txt
python -I run_study.py
~~~

The seven checks cover installation, three decisions and three deliberate changes. A check passes when the observed result agrees with the expected one. For example, a verifier should reject a changed record. A discrepancy and a blocked attempt are different outcomes. Both belong in the report. The [worked example](joint.md) explains the decisions.

The [project tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52714939453) reproduced the kit on macOS with both Apple silicon and Intel processors, on Windows and on Linux. The [release tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) cover the software itself. Independent findings require separate evidence from reviewers outside the project.

<a id="commercial-feasibility"></a>

<a id="would-the-same-result-hold-in-a-service"></a>

## Costs and evidence in a proposed service

Preventing a failure can cost more than accepting it. In the [interactive comparison](intervention/cost.html), both examples initially cost less than either source used alone under every allowed condition. Adding the same fee per call removes this advantage in one example. A unit represents the assigned cost of one failure. Estimating a financial return requires prices and evidence from the intended service.

The [language-model illustration](language-models.md) shows how to reproduce the price comparison. The [application guide](application.md) explains how to compare two sources that can supply the same underlying answer. A first study can run alongside ordinary operations without affecting them. The operator retains control. A verified calculation cannot grant permission to operate.

<a id="reporting-a-result-or-proposing-a-study"></a>

<a id="how-can-i-report-a-result-or-propose-a-study"></a>

## Evaluation reports and proposals for service studies

The [public GitHub form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) accepts voluntary summaries and nonconfidential enquiries. A hypothetical example can describe the present procedure, the proposed change and who would see a request for help. An evaluation report should disclose prior knowledge, assistance and any connection to the project. The [local report](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/report.md) can stay with the evaluator.

Public submissions must exclude private records, prompts, responses, logs, commercial terms and identifying details. Suspected incorrect certification, unauthorized predictions and security or privacy incidents require the [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy).

[Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Prediction study in v2.1.0](evaluation.md) · [Citation and reuse](citation.md)
