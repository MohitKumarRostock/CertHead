<a id="evaluating-joint-privacy-and-risk-certification"></a>

# How to check a rule for requesting help

**Review protocol for research software `certhead-unified 0.1.0rc3`**

A service may call a second source when evidence is missing. Can it do so at an acceptable cost, with few enough failures and limited disclosure? The [RC3 study](research-integrated.md) gives reviewers eight artificial cases. They can predict the outcomes, compare them with the software and check selected calculations by hand. The [v2.2.0 assessment](joint.md) has different assumptions.

<a id="participation"></a>

## How can a reviewer take part?

A short message in [GitHub Discussions](https://github.com/MohitKumarRostock/CertHead/discussions/categories/q-a) can identify the RC3 study and express interest. The reviewer and coordinator agree privately on how to return the results before the assessment. Predictions, confirmation records, results, contact details and service data stay out of public discussions.

<a id="before-inspecting-the-answers"></a>

## How are predictions recorded before the answers are known?

The [review package](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Review.zip) contains the cases, the mathematical rules, a prediction form and instructions for preparing a report locally. The reviewer identifies any answers already seen, describes the calculation and predicts an outcome for each case.

Another person receives the predictions for safekeeping before the reviewer opens the software or the worked examples. The submission excludes personal and operational information. A checksum helps detect later changes to a file. It cannot prove when someone made the prediction.

<a id="technical-assessment"></a>

## What does agreement with the software mean?

The [software kit](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-RC3.zip) runs offline with Python 3.12 or 3.13. A reviewer compares each prediction with the recorded decision. The two can agree that the evidence supports the rule, that the rule fails a requirement or that the question remains open. The report retains every disagreement.

<a id="independent-calculation"></a>

## How can the reviewer check the calculation independently?

For at least one case in each of the three categories, the reviewer calculates how much a change in the input can affect the probability of an observation. They also check a cost comparison directly. The [methods archive](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Methods.zip) provides a second program. For a restricted model of the sample, it can also answer a further question exactly. Is there a single distribution of cases that fits the evidence and satisfies all five performance requirements at once?

<a id="evidence-for-subsequent-claims"></a>

## Which claims can a reviewer make?

The reviewer describes the comparisons, disagreements and any conflicts of interest separately from the program output. The [qualification study](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26.pdf) reports the project’s own checks. Independent replication needs an external assessment with its own records. An operating service needs evidence from its intended setting and separate permission to deploy.
