<a id="evaluating-joint-privacy-and-risk-certification"></a>

<a id="how-to-check-a-rule-for-requesting-help"></a>

<a id="independent-assessment-of-a-rule-for-requesting-help"></a>

# Independent assessment of a rule for obtaining missing evidence

**Review protocol for research software `certhead-unified 0.1.0rc3`**

Suppose two sites can supply the same answer, but either may lack the supporting record. A request to the second site may prevent a failure if the record is available and arrives in time. The proposed rule must also limit what that request reveals and reduce expected cost relative to each site used alone.

The [RC3 study](research-integrated.md) provides eight artificial cases for assessing a specified rule. A reviewer derives the expected decisions, compares them with the software results and checks selected calculations independently. The [v2.2.0 assessment](joint.md) uses different assumptions.

<a id="participation"></a>

<a id="how-can-a-reviewer-take-part"></a>

## Arranging an independent review

Prospective reviewers can register interest in the RC3 study through [GitHub Discussions](https://github.com/MohitKumarRostock/CertHead/discussions/categories/q-a). Before the assessment, the reviewer and coordinator agree privately on how to return findings. Public discussions must exclude predicted outcomes, confirmation records, results, contact details and service data.

<a id="before-inspecting-the-answers"></a>

<a id="how-are-predictions-recorded-before-the-answers-are-known"></a>

<a id="recording-expectations-before-examining-the-results"></a>

## Expected outcomes before access to the results

The [review package](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Review.zip) contains the test cases, mathematical rules, a prediction form and instructions for preparing a report locally. The reviewer discloses any prior knowledge of the results, describes the calculation and records the expected outcome for each case.

A separate person receives these predictions before the reviewer examines the software or worked examples. The submission excludes personal and operational information. A checksum can reveal subsequent changes to the file. It cannot establish when the reviewer recorded a prediction.

<a id="technical-assessment"></a>

<a id="what-does-agreement-with-the-software-mean"></a>

## Agreement between predicted and recorded decisions

The [software kit](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.25-RC3.zip) runs offline with Python 3.12 or 3.13. Each assessment has three possible outcomes. The evidence may support the rule, exclude it or leave the decision unresolved. The reviewer compares the predicted and recorded outcomes for every case and reports all disagreements.

<a id="independent-calculation"></a>

<a id="how-can-the-reviewer-check-the-calculation-independently"></a>

## Independent checks of disclosure and cost

For at least one case in each of the three categories, the reviewer identifies the protected input and the information visible to the recipient. The calculation determines how much an allowed change to the input can affect the probability of observing the same outcome. The reviewer also compares the expected cost of the rule with that of each site used alone.

Separate calculations for individual requirements may rely on incompatible assumptions about which events occur together. The [methods archive](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26-Methods.zip) provides a second program for a restricted model of the sample. It determines exactly whether a single distribution of cases can fit the evidence and satisfy all five performance requirements simultaneously.

<a id="evidence-for-subsequent-claims"></a>

<a id="which-claims-can-a-reviewer-make"></a>

## Scope of the evidence

The report distinguishes the reviewer’s reasoning, comparisons and disagreements from the program output and discloses any conflicts of interest. The [qualification study](https://mohitkumarrostock.github.io/CertHead/research/12.26/CertHead-Phase-12.26.pdf) reports checks performed by the project team. Independent replication requires separate records from an external assessment. Deployment requires evidence from the intended setting and authorization from the responsible operator.
