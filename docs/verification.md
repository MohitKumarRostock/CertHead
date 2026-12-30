---
title: Verification of a recorded prediction decision
description: How to reproduce model selection, check when a service had permission to answer and distinguish a verified result from permission to operate.
---

<a id="verify-an-outcome-independently"></a>

<a id="verification-of-model-selection-and-authorization"></a>

<a id="how-to-check-why-a-service-issued-or-withheld-a-prediction"></a>

# Verification of a recorded prediction decision

A model can meet its performance requirements and still lack permission to answer a new request. A reviewer therefore needs two kinds of evidence. The evaluation results show which models qualified. The event log shows whether the chosen model still had permission when each request arrived.

CertHead v2.2.0 includes both forms of evidence from a [simulation with historical wind measurements](wind.md). A reviewer can reconstruct the decisions without raw turbine measurements, a database of privacy charges or a running prediction service. A [separate check](joint.md) assesses a rule for seeking help against the evidence and what the recipient can observe.

The commands below assume `certhead-ai==2.2.0` is installed. The working directory must be writable and the output filenames unused.

```sh
python -m certhead verify
python -m certhead export --out evidence.json
python -m certhead report --out wind.html
```

The first command repeats the decisions and prints a JSON summary. The second saves the evidence in `evidence.json`. The third creates `wind.html`, an interactive report that opens offline.

A successful check shows both `"verified": true` and `"deployable": false`. The first result means the calculations agree with the record. The second means the report grants no permission to issue new predictions.

<a id="check-the-expected-outcome"></a>

<a id="expected-verification-results"></a>

<a id="what-should-the-results-show"></a>

## Interpreting a successful verification

| Field | Expected value | Interpretation |
|---|---|---|
| `verified` | `true` | The verifier reproduced the recorded calculations. |
| `deployable` | `false` | The report cannot authorize deployment. |
| `passed` | `[9, 9, 9, 9, 9]` | The selected model met all nine requirements in each of five periods. |
| `reports` | 60 | The study evaluated 12 candidate models in each of five periods. |
| `journal_entries` | 3,461 | The event log contains 3,461 entries. |
| `requests` | 1,931 | The simulation scheduled 1,931 requests with available data. |
| `served` | 1,525 | The service issued predictions for 1,525 requests. |
| `blocked` | 406 | The service withheld 370 predictions before initial authorization and 36 after expiry. |
| `joined` | 1,525 | Each prediction was matched to a subsequent power measurement. |
| `expired` | 36 | The service withheld 36 predictions after authorization expired. |
| `replay_privacy_spend` | 0 | Verification consumes no additional privacy budget. |

The counts let a reviewer check that the study accounted for every request. The 1,525 predictions issued and the 406 withheld sum to all 1,931 requests. The 36 requests after expiry are already part of the 406.

<a id="how-to-check-the-exported-file"></a>

### Checking the identity of an exported file

The following command compares the exported evidence with its published identifier. A reviewer needs a trusted verifier and an expected identifier obtained independently of the file under review. Otherwise, a person changing the file could also supply a new identifier for the altered contents.

```sh
python -m certhead verify --file evidence.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
```

CertHead computes the identifier from a standard representation of the evidence. It leaves out the field that holds the identifier itself. A checksum of the entire formatted JSON file therefore gives a different value. The verifier stops if the file is unavailable, the identifiers disagree or any consistency check fails.

<a id="what-is-reconstructed"></a>

<a id="which-calculations-does-the-verifier-repeat"></a>

## Reconstructing model choices and individual requests

The verifier checks the software and study protocol against the versions named in the evidence. It rebuilds the candidate models from released statistics and repeats the calculations for each period. It compares all 60 candidate reports and five decisions with the recorded results.

For each request, the verifier identifies the decision in force at that time and checks whether authorization had expired. It tests whether the selected model could have produced the recorded message. It also checks that the service recorded predictions and matched them to measured power in the required order. A possible message alone cannot establish that a device drew it with the prescribed probability.

**Why later releases can check the v2.0 study.** The evidence includes a checksum of the file that initializes the v2.0 package. When checking that file, the v2.1.0 and v2.2.0 verifiers temporarily substitute the v2.0 version string in memory. Every other byte in that file and all other source files listed in the study must match the recorded versions. Agreement cannot establish where an executable came from or the state of the computer used in the original study.

<a id="your-own-pilot"></a>

<a id="verify-decisions-for-another-application"></a>

<a id="verification-for-another-application"></a>

<a id="how-to-check-a-different-prediction-study"></a>

## Verification in another application

The function `verify_renewal` checks a saved sequence of decisions. Here `track` manages the evaluation history and `export_path` points to the exported copy. The value `trusted_event_id` identifies the latest event. It must come from a separately retained record. Before the first evaluation, `track.status()["tip"]` provides the initial identifier.

```python
from certhead import verify_renewal

history = verify_renewal(export_path, expected_id=trusted_event_id)
for event in history["events"]:
    print(event["name"], event["passed"], event["action"])
```

The verifier reconstructs the decisions from the export. The site must still check that the plan and evaluation sets match the registered protocol. It also needs to check how the application receives measured outcomes, detects missing values and records delivery times.

<a id="scientific-examples"></a>

<a id="minimum-prediction-risk-and-screening-before-training"></a>

<a id="when-is-further-training-justified"></a>

## Evidence for deciding whether to train

A team can sometimes rule out a worthwhile improvement before it reads the training records. Two examples illustrate the difference between finding the best permitted rule and deciding whether training is justified. They require an installed copy of CertHead and run from the root of the [v2.2.0 repository](https://github.com/MohitKumarRostock/CertHead/tree/v2.2.0).

```sh
python -m examples.finite_law
python -m examples.covertype
```

**Minimum attainable error.** The first example has a finite list of possible outcomes. The predictors use a decision tree with at most four endpoints, called leaves. The smallest expected squared error among the permitted rules is 4/25.

**A decision to stop before training.** In the Covertype example, the study required a potential reduction in expected squared error of at least 0.01 relative to a public predictor. Even the upper bound for the full data pool was only 0.00603608. Screening therefore ended the study without using any of the 61,012 records reserved for training.

Both examples use public inputs and require no additional random noise. The [scientific references](citation.md) identify the paper and experimental code.

### Reproducing the published tables

Tables 1–6 of [the scientific paper](https://arxiv.org/abs/2612.36569v1) rely on saved random draws from a simulation. The v2.1.0 and v2.2.0 packages omit those draws. Reproduction needs an authorized copy of `examples/paper_counts.json` from CertHead v2.0. Its SHA-256 checksum is `a226ffd1658ec82a7e69646fc3574194b48de9bf6e10d3ae46f34180b6adc789`. In `python -m certhead.paper_replay PATH_TO_COUNTS`, the path to this file replaces `PATH_TO_COUNTS`.

<a id="optional-source-check"></a>

## Optional check of the original turbine measurements

The [OpenOA archive](https://raw.githubusercontent.com/NatLabRockies/OpenOA/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip) contains turbine measurements from 2014 and 2015. The [source notice](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/THIRD_PARTY.md) describes where they came from. The recorded SHA-256 checksum is `be5ea66a3355286e491f5618250dc83e85252a8cb337748d7ba19edc50df6138`.

With the archive available locally, this command reconstructs which records went into each dataset and checks the study design derived from public records. It leaves the trained models and their permissions unchanged.

```sh
python -m certhead rebuild-public --raw la_haute_borne.zip
```
