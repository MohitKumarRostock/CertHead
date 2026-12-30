---
title: How to evaluate CertHead 2.2.0
description: Review the mathematics, reproduce three software decisions or plan a study of when an AI service should ask for help.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.2.0 &nbsp; / &nbsp; Research and industry</div>

<a id="independent-evaluation-of-private-intervention"></a>

# How can you <span class="ch-name">test the decision?</span>

When a service asks for help, the call itself can reveal that information is missing. Researchers can check how much a call reveals. Service teams can test whether its benefit justifies its cost.

<div class="ch-links" markdown="1">

[Download the evaluation kit](intervention/CertHead-2.2.0-Evaluation.zip) [Compare the costs](intervention/cost.html)

</div>
</div>

**For an independent mathematical review**, start with the [worksheet without answers](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/worksheet.md). A dated record of the reasoning and results should come before reading any solution, example or program output.

<a id="three-ways-to-contribute"></a>

## Which question would you like to answer?

| Question | How to investigate | What to record |
| --- | --- | --- |
| Can you reproduce the decisions? | Use the software to check three cases. Then change a result, the evidence and the rules for what a recipient can see, one at a time. | Whether installation worked, which results matched and whether the software detected each change. |
| Does the mathematics support the claim? | Consider a rule that can request help for one of five requests. Calculate how much the call can reveal and at what price a call stops saving cost. | The assumptions, the reasoning, examples that attain the limits and a comparison with all possible cases in the exercise. |
| Could a service benefit? | Compare the proposed rule with the current process. Consider what each person or system can see and what each option costs. | A [local study plan](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/field-plan.md) covering outcomes, missing evidence, uncertainty and reasons to stop. |

The mathematical exercise assumes that calls arrive on time and that available answers are correct. The software examples allow late calls and incorrect answers. In both cases, the protected fact is whether the first source has the answer to one request. The comparison does not cover text or repeated disclosures.

<a id="reproduction-with-the-public-software"></a>

## What does the software check?

The [checksum](intervention/CertHead-2.2.0-Evaluation.zip.sha256) lets you check that the downloaded archive matches the published file. The [source files](https://github.com/MohitKumarRostock/CertHead/tree/main/evaluation/2.2.0) include a worksheet, a separate solution, the programs and a report template.

The commands below run in the extracted folder with Python 3.10 or later in a new virtual environment. The first installs the [Python package](https://pypi.org/project/certhead-ai/2.2.0/) after checking its file identifier. The second displays the results locally. The kit also describes offline installation.

~~~sh
python -I -m pip install --only-binary=:all: --no-deps --require-hashes -r requirements.txt
python -I run_study.py
~~~

A passing check means that the observed result matches the expected one. The [worked example](joint.md) explains the three decisions. For instance, correctly detecting a change to a record counts as a pass. A failed attempt and a check that could not run are different outcomes. Both are worth recording.

The [project tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52714939453) reproduced the kit on macOS with both Apple silicon and Intel processors, on Windows and on Linux. The [release tests](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) cover the software itself. Independent findings require separate evidence from reviewers outside the project.

<a id="commercial-feasibility"></a>

## Would the same result hold in a service?

A rule may reduce failures yet cost more than the failures it prevents. In the [interactive comparison](intervention/cost.html), both examples begin with a saving under every allowed condition. The same extra fee per call removes this advantage in one example. The unit is the assigned cost of one failure. A financial estimate requires local prices and evidence from the service.

The [application guide](application.md) explains how to compare two sources that can supply the same underlying answer. A first study can run alongside ordinary operations without affecting them. The operator retains control. A verified calculation cannot grant permission to operate.

<a id="reporting-a-result-or-proposing-a-study"></a>

## How can I report a result or propose a study?

The [public GitHub form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) accepts voluntary summaries and nonconfidential enquiries. For a proposed collaboration, a hypothetical example is enough. What happens today? Who would see the request for help? A report should disclose prior knowledge, assistance and any connection to the project. The [local report](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/report.md) can remain with the evaluator.

Public submissions must exclude private records, prompts, responses, logs, commercial terms and identifying details. Suspected incorrect certification, unauthorized predictions and security or privacy incidents require the [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy).

[Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Prediction study in v2.1.0](evaluation.md) · [Citation and reuse](citation.md)
