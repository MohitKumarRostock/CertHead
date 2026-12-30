---
title: Independent evaluation and application studies
description: A practical route to reproduce CertHead 2.2.0 decisions, review the mathematics of private intervention and assess whether a proposed service comparison is feasible.
hide: [toc]
---

<div class="ch-hero" markdown="1">

<div class="ch-label">CertHead 2.2.0 &nbsp; / &nbsp; Research and industry</div>

# Independent evaluation of <span class="ch-name">private intervention</span>

When can a service ask for help without disclosing too much about a request? Researchers can test the decision rule. Service teams can assess whether its assumptions and costs fit a proposed application.

<div class="ch-links" markdown="1">

[Download the evaluation kit](intervention/CertHead-2.2.0-Evaluation.zip) [Explore cost sensitivity](intervention/cost.html)

</div>
</div>

**For an independent derivation**, the [worksheet without answers](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/worksheet.md) is the starting point. A dated record of the reasoning and conclusions should precede consultation of the worked examples, reference solution or programs.

## Three ways to contribute

| Question | Activity | Evidence |
| --- | --- | --- |
| Can another team reproduce the software results? | Issue and verify three decisions, then change a record and each of its inputs separately. | An installation check, three comparisons and three tests of rejection |
| Do the stated assumptions imply the claimed bounds? | Derive the disclosure and cost limits for a rule that can call one of five positions. | A derivation, examples attaining the limits and a comparison with exact enumeration |
| Could the intervention help a service? | Vary additional charges, identify what each recipient can observe and specify a prospective comparison. | A [local study plan](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/field-plan.md) describing the baseline, required observations, uncertainty and stopping criteria |

The mathematical exercise assumes timely calls and correct answers whenever available. The software examples allow delay and error. The privacy comparison concerns a single change in the availability of the primary answer. It does not cover request text, response text or repeated disclosures.

## Reproduction with the public software

The [kit checksum](intervention/CertHead-2.2.0-Evaluation.zip.sha256) identifies the archive. The [source files](https://github.com/MohitKumarRostock/CertHead/tree/main/evaluation/2.2.0) include the protocol, the code, a separate solution and a local report. A fresh Python 3.10 or later environment keeps the study separate from previous installations.

The commands below run from the extracted folder. The first installs the [public wheel](https://pypi.org/project/certhead-ai/2.2.0/) after checking its digest. The second prints the results locally. The kit also describes offline installation.

~~~sh
python -I -m pip install --only-binary=:all: --no-deps --require-hashes -r requirements.txt
python -I run_study.py
~~~

A passing check means that the observed result matches the prescribed one. A record can verify even when a proposed intervention fails a requirement. A discrepancy or a blocked attempt remains part of the evidence. The [joint assessment guide](joint.md) explains the three decisions.

## Commercial feasibility

A low rate of failed requests can still be too expensive to achieve. In the [interactive comparison](intervention/cost.html), the two examples start with a positive minimum saving under their respective assumptions. The same small additional charge per call removes that advantage in one example. Costs are measured in failure units. Financial interpretation requires locally justified prices and evidence about actual service conditions.

A suitable first study compares two procedures that can supply the same underlying answer. For example, two sites might have different access to a supporting record. An operator can use the [application guide](application.md) to specify which observations would distinguish a useful intervention from an unsupported one. A shadow evaluation leaves ordinary operations under the operator’s control.

## Reporting a result or proposing a study

The [public GitHub form](https://github.com/MohitKumarRostock/CertHead/issues/new?template=joint-evaluation.yml) accepts voluntary summaries and nonconfidential enquiries. For a proposed collaboration, a hypothetical decision, the existing procedure and the information visible to the recipient are sufficient for an initial discussion. A report should disclose prior knowledge, assistance and any connection to the project. The [local report](https://github.com/MohitKumarRostock/CertHead/blob/main/evaluation/2.2.0/report.md) can remain with the evaluator.

Public submissions must exclude private records, prompts, responses, logs, commercial terms and identifying details. Suspected incorrect certification, unauthorized predictions and security or privacy incidents require the [private reporting procedure](https://github.com/MohitKumarRostock/CertHead/security/policy).

These materials support evaluation. The [project’s software qualification](https://github.com/MohitKumarRostock/CertHead/actions/runs/52701237347) establishes results on tested configurations. Independent findings require evidence from external reviewers. Operational use requires separate authorization.

[Interactive demonstration](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Prediction study in v2.1.0](evaluation.md) · [Citation and reuse](citation.md)
