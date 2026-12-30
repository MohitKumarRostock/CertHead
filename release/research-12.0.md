<a id="privacy-of-review-instructions-and-risk-without-review"></a>

## What can a request for human review reveal?

A service can keep the input and its proposed answer on site. Yet the very act of asking for help might suggest a problem with the answer. This study examines how to limit what an outside coordinator learns, how often staff need to review cases and how often answers fail without review. It assumes a fixed service and a specified mix of requests. The [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) address a separate question.

[Research overview](https://mohitkumarrostock.github.io/CertHead/language-services/) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) · [Hugging Face](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Archived methods and evidence](https://github.com/MohitKumarRostock/CertHead/tree/research-12.0/research/language-services)

<a id="what-does-the-assessment-establish"></a>

### Which limits must the service meet?

At a scheduled time the coordinator receives one instruction to reserve a review or skip it. The service randomizes this choice. Changing the request, proposed answer and evidence check can make either instruction at most 7.38 times as likely in the same time slot. A separate privacy bound applies when one record in the assessment changes. It limits how much the probability of the published decision can change.

On average, the service may send at most 20% of requests for review. Among requests that receive no review, the chance of an incorrect, incomplete or withheld answer must be at most 5%. Observed rates below those limits may still leave too much uncertainty to approve a service.

### Laboratory illustrations with language-model services

A service that retrieved publication dates and citations received approval in a simulation with occasional retrieval faults. Direct extraction gave the same answers. A second service retrieved the sections of a manual required for a task. Both assessments of this service withheld approval. The second assessment also required lower costs than either alternative.

The second service used MiniLM to rank headings by their relevance to the task. When each of 1,733 task and manual pairs was equally likely, the expected review rate was 18.58%. When the simulation first chose one of 61 manuals with equal probability and then chose a task within it with equal probability, the rate rose to 20.29%. The same service then exceeded its workload limit.

The test measured whether the required sections were present. It could not establish the safety of advice generated from them or the savings in a working service. Approval in a simulation gives no permission to deploy.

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
