<a id="privacy-of-review-instructions-and-risk-without-review"></a>

## What can a request for human review reveal?

**CertHead · Joint privacy and risk certification for trustworthy AI**

A service can keep a request and its proposed answer on site. Asking an outside coordinator to reserve time for human review can still suggest that the answer has a problem. CertHead examines what the coordinator can infer and how often a service fails when nobody reviews the answer. The assessment applies to a specified service and mix of requests. The [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) assess a separate prediction task.

[Research overview](https://mohitkumarrostock.github.io/CertHead/language-services/) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) · [Hugging Face](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Archived methods and evidence](https://github.com/MohitKumarRostock/CertHead/tree/research-12.0/research/language-services)

<a id="what-does-the-assessment-establish"></a>

### Which limits must the service meet?

At a scheduled time the coordinator receives one instruction to reserve a review or skip it. The service randomizes this choice. For any two requests in the same time slot, either instruction can be at most 7.38 times as likely for one request as for the other. This comparison permits the proposed answer and the evidence check to change as well.

The assessor publishes a separate decision about the service. Replacing one assessment record can make either outcome at most 8/3 times as likely. These limits do not cover a transmitted answer.

On average, the service may send at most 20% of requests for review. Among requests that receive no review, the chance of an incorrect, incomplete or withheld answer must be at most 5%. Observed rates below those limits may still leave too much uncertainty to approve a service.

A second 5% limit concerns the assessment itself. Under the sampling assumptions, if a service fails any required condition, the probability that the assessment approves it is at most 5%.

### Laboratory illustrations with language-model services

A service that retrieved publication dates and citations received approval in a simulation with occasional retrieval faults. Direct extraction gave the same answers. A second service retrieved the sections of a manual required for a task. Both assessments of this service withheld approval. The second assessment also required lower costs than either alternative.

The second service used MiniLM to rank manual headings by relevance. When all 1,733 combinations of a task and a manual were equally likely, the service sent 18.58% of requests for review on average. Giving each of 61 manuals equal weight, then drawing a task uniformly within that manual, raised the rate to 20.29%. The same service exceeded the workload limit.

For a service operator, a change in customer demand can therefore affect the staffing decision even when the model stays fixed. This simulation measured whether required sections were present. It cannot establish the safety of generated advice, actual staffing costs or financial savings. Approval in a simulation gives no permission to deploy.

<a id="reproducing-the-decisions"></a>

### How can readers check the three decisions?

The [reading edition](https://mohitkumarrostock.github.io/CertHead/language-services/CertHead-Phase-12.0.pdf) accompanies the online guide. This release includes the report and the kit used for the calculations. The kit contains the report source, a demonstration, the recorded assessment and a way to repeat the study from public inputs. Opening `index.html` starts the offline demonstration.

The following commands use Python 3.12 in the extracted directory.

```sh
python3 -IB replay/replay.py
python3 -IB replay/test_replay.py
```

The commands repeat the three decisions using the same simulated requests. The accompanying file lists checksums for both downloads. The project used AI assistance to conduct the study. The report has not undergone external peer review.

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
