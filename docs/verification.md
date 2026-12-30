---
title: Verification of model selection and prediction records
description: CertHead reproduces the recorded model comparisons and checks which requests the service was authorized to answer. Verification applies to the recorded study.
---

<a id="verify-an-outcome-independently"></a>

<a id="verification-of-model-selection-and-authorization"></a>

<a id="how-to-check-why-a-service-issued-or-withheld-a-prediction"></a>

<a id="verification-of-a-recorded-prediction-decision"></a>

# Verification of model selection and prediction records

A prediction service may use a model only while its authorization remains valid. Verification therefore addresses two questions. The evaluation results identify which models met the stated requirements. The event log records whether the service had authorization to use the selected model when each request arrived.

CertHead v2.2.0 includes both sources of evidence from a [simulation with historical wind measurements](wind.md). A reviewer can reconstruct the decisions without access to raw turbine measurements, a database of privacy charges or a running prediction service.

A [separate assessment](joint.md) examines a different decision. When a service can request information from a second source, that request constitutes an intervention. The assessment relates the evidence for the intervention to what the recipient can observe.

The following commands require `certhead-ai==2.2.0`, a writable working directory and unused output filenames.

```sh
python -m certhead verify
python -m certhead export --out evidence.json
python -m certhead report --out wind.html
```

The first command repeats the decisions and displays a summary in JSON format. The second exports the evidence to `evidence.json`. The third creates `wind.html`, an interactive report that a reviewer can open offline.

A successful check returns both `"verified": true` and `"deployable": false`. These values indicate that the calculations agree with the record and that the report confers no authority to issue new predictions.

<a id="check-the-expected-outcome"></a>

<a id="expected-verification-results"></a>

<a id="what-should-the-results-show"></a>

<a id="interpreting-a-successful-verification"></a>

## Interpretation of the verification results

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

The counts account for all 1,931 requests. The service issued 1,525 predictions and withheld 406. The 406 include the 36 requests that arrived after authorization expired.

<a id="how-to-check-the-exported-file"></a>

<a id="checking-the-identity-of-an-exported-file"></a>

### Identity of the exported evidence

The following command compares the exported evidence with its published identifier. The comparison requires a trusted verifier and an expected identifier obtained independently of the file under review. An identifier supplied with a file could have been altered along with the file.

```sh
python -m certhead verify --file evidence.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
```

CertHead computes the identifier from a standard representation of the evidence that excludes the identifier field itself. A checksum of the entire formatted JSON file therefore gives a different value. Verification stops if the file is unavailable, the identifiers differ or a consistency check fails.

<a id="what-is-reconstructed"></a>

<a id="which-calculations-does-the-verifier-repeat"></a>

<a id="reconstructing-model-choices-and-individual-requests"></a>

## Reconstruction of model selection and individual predictions

The verifier checks the versions of the software and study protocol against those specified in the evidence. It reconstructs the candidate models from released statistics, repeats the calculations for each period and compares all 60 candidate reports and five model decisions with the recorded results.

For each request, the verifier identifies the applicable decision and checks whether authorization had expired. It determines whether the selected model could have produced the recorded message and checks the order in which the service recorded predictions and matched them to measured power. A message can be consistent with the model even if the device failed to sample it with the prescribed probability.

**Compatibility with the v2.0 study.** The evidence includes a checksum of the file that initializes the v2.0 package. To check that file, the v2.1.0 and v2.2.0 verifiers temporarily substitute the v2.0 version string in memory. Every other byte in the file and all other source files listed in the study must match the recorded versions. The checks cannot establish the origin of the executable or the state of the computer during the original study.

<a id="your-own-pilot"></a>

<a id="verify-decisions-for-another-application"></a>

<a id="verification-for-another-application"></a>

<a id="how-to-check-a-different-prediction-study"></a>

<a id="verification-in-another-application"></a>

## Verification of authorization in other applications

The function `verify_renewal` checks a saved sequence of decisions. In this example, `track` manages the evaluation history and `export_path` identifies the exported copy. The value `trusted_event_id` identifies the latest event and must come from a separately retained record. Before the first evaluation, `track.status()["tip"]` supplies the initial identifier.

```python
from certhead import verify_renewal

history = verify_renewal(export_path, expected_id=trusted_event_id)
for event in history["events"]:
    print(event["name"], event["passed"], event["action"])
```

The verifier reconstructs the decisions from the exported evidence. The site remains responsible for checking that the plan and evaluation sets conform to the registered protocol. It must also verify how the application receives measured outcomes, detects missing values and records delivery times.

<a id="scientific-examples"></a>

<a id="minimum-prediction-risk-and-screening-before-training"></a>

<a id="when-is-further-training-justified"></a>

<a id="evidence-for-deciding-whether-to-train"></a>

## Evidence of potential improvement before training

A screening calculation can sometimes establish that no permitted model could achieve the required improvement. Two examples distinguish the minimum attainable error from the evidence needed to justify training. Both require an installed copy of CertHead and run from the root directory of the [v2.2.0 repository](https://github.com/MohitKumarRostock/CertHead/tree/v2.2.0).

```sh
python -m examples.finite_law
python -m examples.covertype
```

**Minimum attainable error.** The first example considers a finite set of possible outcomes. Each predictor uses a decision tree with at most four terminal nodes, called leaves. The minimum expected squared error among these prediction rules is 4/25.

**Potential improvement over a reference model.** The Covertype study required a potential reduction of at least 0.01 in expected squared error relative to a public predictor. The upper bound on this reduction for the full data pool was 0.00603608. Screening therefore ruled out the required improvement before the study used any of the 61,012 records reserved for training.

Both examples use public inputs and require no additional random noise. The [scientific references](citation.md) identify the paper and the experimental code.

<a id="reproducing-the-published-tables"></a>

### Reproduction of the published simulation results

Tables 1–6 of [the scientific paper](https://arxiv.org/abs/2612.36569v1) depend on random draws saved during a simulation. The v2.1.0 and v2.2.0 packages omit those draws. Reproduction requires an authorized copy of `examples/paper_counts.json` from CertHead v2.0. Its SHA-256 checksum is `a226ffd1658ec82a7e69646fc3574194b48de9bf6e10d3ae46f34180b6adc789`.

The command `python -m certhead.paper_replay PATH_TO_COUNTS` reproduces the tables, where `PATH_TO_COUNTS` denotes the path to the saved file.

<a id="optional-source-check"></a>

<a id="optional-check-of-the-original-turbine-measurements"></a>

## Verification of the original turbine measurements

The [OpenOA archive](https://raw.githubusercontent.com/NatLabRockies/OpenOA/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip) contains turbine measurements from 2014 and 2015. The [source notice](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/THIRD_PARTY.md) documents their origin. The recorded SHA-256 checksum of the archive is `be5ea66a3355286e491f5618250dc83e85252a8cb337748d7ba19edc50df6138`.

The following optional check requires a local copy of the archive. It reconstructs the allocation of measurements to each dataset and verifies the parts of the study design derived from public records. The trained models and their authorizations remain unchanged.

```sh
python -m certhead rebuild-public --raw la_haute_borne.zip
```
