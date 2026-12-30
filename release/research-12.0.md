<a id="privacy-of-review-instructions-and-risk-without-review"></a>

<a id="what-can-a-request-for-human-review-reveal"></a>

## Privacy and performance of a human review policy

**CertHead · Joint privacy and risk certification for trustworthy AI**

An AI service may refer uncertain answers for human review. An external coordinator who schedules reviews can draw inferences from the referral decision even when the service keeps the request and proposed answer confidential. CertHead evaluates the information disclosed by this decision and the risk of failure among answers that receive no review.

The analysis concerns a fixed service and a specified distribution of requests. The [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) address a separate prediction task.

[Research overview](https://mohitkumarrostock.github.io/CertHead/language-services/) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) · [Hugging Face](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Archived methods and evidence](https://github.com/MohitKumarRostock/CertHead/tree/research-12.0/research/language-services)

<a id="what-does-the-assessment-establish"></a>

<a id="which-limits-must-the-service-meet"></a>

### Limits on disclosure, workload and failure

At each scheduled time the coordinator receives an instruction indicating whether to reserve a review. The service randomizes this choice to limit disclosure. For two possible requests in the same time slot, either instruction is at most 7.38 times as likely under one request as under the other. The proposed answer and the result of checking its supporting evidence may also differ.

A separate privacy guarantee covers publication of the decision to approve or withhold approval of the service. Replacing one assessment record can increase the probability of either outcome by at most a factor of 8/3. Neither guarantee covers disclosure of the answer text.

The expected proportion of requests sent for review must be at most 20%. Among requests without review, the probability of an incorrect, incomplete or withheld answer must be at most 5%. Observed rates below the limits can still leave too much statistical uncertainty to support approval.

The assessment also controls the probability of an incorrect approval. Under the sampling assumptions, if a service fails any required condition, the probability of approving it is at most 5%. This second limit concerns the assessment procedure.

### Laboratory illustrations with language-model services

The first service retrieved publication dates and citations. It qualified in a simulation with occasional retrieval faults. Direct extraction produced the same answers. The second service retrieved the sections of a manual needed to complete a task. Neither assessment of this service supported approval. One of the assessments also required a lower cost than each alternative.

The second service used MiniLM, a language model, to rank manual headings by relevance. When all 1,733 combinations of tasks and manuals were equally likely, the expected review rate was 18.58%. When the simulation assigned equal probability to each of 61 manuals and then selected a task uniformly within that manual, the rate reached 20.29%. This exceeded the workload limit.

The comparison shows how the mix of customer requests can affect staffing needs even when the model remains fixed. The experiment measured whether the response included the required sections. It provides no evidence of the safety of generated advice, actual staffing costs or financial savings. Authorization for operational use requires a separate decision.

<a id="reproducing-the-decisions"></a>

<a id="how-can-readers-check-the-three-decisions"></a>

### Reproduction of the three assessments

The [reading edition](https://mohitkumarrostock.github.io/CertHead/language-services/CertHead-Phase-12.0.pdf) accompanies the online guide. The research kit contains the report source, interactive demonstration, recorded assessments and procedures for repeating the calculations from public inputs. The offline demonstration opens in `index.html`.

The following commands use Python 3.12 in the extracted directory.

```sh
python3 -IB replay/replay.py
python3 -IB replay/test_replay.py
```

The commands reproduce the three decisions from the same simulated requests. The accompanying file lists checksums for both downloads. The project used AI assistance to conduct the study. The report has not undergone external peer review.

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
