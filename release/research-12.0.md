## Privacy of review instructions and risk without review

A service can keep requests and answers local while revealing information through its requests for human review. CertHead studies how to limit that disclosure, control expected review demand and bound the risk of failure among unreviewed cases. The assessment applies to a fixed service under a specified distribution of requests. The [v2.1.0 prediction tools](https://github.com/MohitKumarRostock/CertHead/releases/tag/v2.1.0) have a separate scope.

[Research overview](https://mohitkumarrostock.github.io/CertHead/language-services/) · [Interactive study](https://mohitkumarrostock.github.io/CertHead/language-services/demo/) · [Hugging Face](https://huggingface.co/spaces/MohitKumarRostock/CertHead) · [Archived methods and evidence](https://github.com/MohitKumarRostock/CertHead/tree/research-12.0/research/language-services)

### What does the assessment establish?

An external coordinator observes one randomized instruction at a scheduled time. The privacy guarantee limits how much the probability of an instruction can vary across local states. A separate privacy guarantee covers the published assessment decision when one assessment record changes.

The expected share of requests sent for review must be at most 20%. Among requests that receive no review, the probability of an incorrect, incomplete or withheld answer must be at most 5%. A statistical assessment can withhold approval even when the observed rates fall below these limits.

### Laboratory illustrations with language-model services

A service that retrieved publication dates and citations received approval under simulated retrieval faults. Direct extraction gave the same answers. Two assessments of a service that retrieved complete procedure sections withheld approval. The second also required lower costs than both alternatives.

The procedure retrieval service used the MiniLM sentence encoder to rank headings. When all 1,733 pairs of tasks and manuals had equal weight, the expected review rate was 18.58%. Choosing one of 61 manuals uniformly and then choosing a task uniformly within that manual raised the rate to 20.29%. The same service then exceeded the workload limit.

The comparison measured coverage of required source sections. It established neither the safety of generated advice nor industrial savings. No decision authorized deployment.

### Reproducing the decisions

The [reading edition](https://mohitkumarrostock.github.io/CertHead/language-services/CertHead-Phase-12.0.pdf) accompanies the online documentation. The attached report and kit correspond to this release. The kit contains the report source, a standalone demonstration, the recorded assessment and an optional reconstruction from public inputs. The file `index.html` opens the offline illustration.

The following commands use Python 3.12 in the extracted directory.

```sh
python3 -IB replay/replay.py
python3 -IB replay/test_replay.py
```

The commands reproduce the three decisions from the original draws. The attached checksum file identifies both downloads. The report describes research conducted by the project with AI assistance. It has not undergone external peer review.

[CertHead software and research releases](https://mohitkumarrostock.github.io/CertHead/releases.html)
