<a id="verify-an-outcome-independently"></a>

<a id="verification-of-model-selection-and-authorization"></a>

# How to check why a service issued or withheld a prediction

A reviewer can ask two questions about a recorded decision. Did the selected model meet the requirements? Did it still have permission to predict when the request arrived? CertHead can repeat both checks using the statistics and event log included with v2.2.0. The example comes from a [simulation with historical wind measurements](wind.md).

This check needs no raw turbine measurements, database of privacy charges or running prediction service. It applies to the prediction study. A [separate check](joint.md) evaluates a rule for seeking assistance against the evidence and the recipient’s permitted observations.

The commands below assume `certhead-ai==2.2.0` is installed. The working directory must be writable and the output filenames unused.

```sh
python -m certhead verify
python -m certhead export --out evidence.json
python -m certhead report --out wind.html
```

The first command repeats the decisions and prints a JSON summary. The second saves the evidence in `evidence.json`. The third creates `wind.html`, an interactive report that opens offline.

A successful check should show both `"verified": true` and `"deployable": false`. The calculations agree with the record. A historical report cannot authorize new predictions.

<a id="check-the-expected-outcome"></a>

<a id="expected-verification-results"></a>

## What should the results show?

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

The service issued 1,525 predictions and withheld 406. Together these account for all 1,931 requests. The 36 requests after expiry are already included in the 406.

### How to check the exported file

The following command compares the export with a published identifier for this body of evidence. A reviewer needs a trusted verifier and an expected identifier obtained independently of the file under review.

```sh
python -m certhead verify --file evidence.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
```

CertHead computes the identifier from a standard representation of the evidence. It leaves out the field that holds the identifier itself. A checksum of the entire formatted JSON file therefore gives a different value. The verifier stops if the file is unavailable, the identifiers disagree or any consistency check fails.

<a id="what-is-reconstructed"></a>

## Which calculations does the verifier repeat?

The verifier checks the software and study protocol against the versions named in the evidence. It rebuilds the candidate models from released statistics and repeats the calculations for each period. It compares all 60 candidate reports and five decisions with the recorded results.

For each request, the verifier finds the decision in force at the time and checks whether permission had expired. It checks whether the selected model could have produced the recorded random message. It also checks the order in which the service recorded predictions and matched them to measured power.

**Why later releases can check the v2.0 study.** The evidence includes a checksum of the file that initializes the v2.0 package. When checking that file, the v2.1.0 and v2.2.0 verifiers temporarily substitute the v2.0 version string in memory. Every other byte in that file and all other source files listed in the study must match the recorded versions. Agreement cannot establish where an executable came from or the state of the computer used in the original study.

<a id="your-own-pilot"></a>

<a id="verify-decisions-for-another-application"></a>

<a id="verification-for-another-application"></a>

## How to check a different prediction study

The function `verify_renewal` checks the saved sequence of evaluations and decisions. Here `export_path` points to the exported history. The value `trusted_event_id` identifies the latest event and comes from a separately retained copy. Before the first evaluation, `track.status()["tip"]` provides the initial identifier. The object `track` manages the study’s evaluation history.

```python
from certhead import verify_renewal

history = verify_renewal(export_path, expected_id=trusted_event_id)
for event in history["events"]:
    print(event["name"], event["passed"], event["action"])
```

The verifier reconstructs the decisions from the export. The site must still check that the plan and evaluation sets match the registered protocol. It also needs to check how the application receives measured outcomes, detects missing values and records delivery times.

<a id="scientific-examples"></a>

<a id="minimum-prediction-risk-and-screening-before-training"></a>

## When is further training justified?

Two short examples examine the best possible error and the potential benefit of training. They require an installed copy of CertHead. The commands run from the root of the [v2.2.0 repository](https://github.com/MohitKumarRostock/CertHead/tree/v2.2.0), which contains both programs.

```sh
python -m examples.finite_law
python -m examples.covertype
```

The first example asks how small the average squared error can be when only a finite list of outcomes is possible. The predictors use a decision tree with at most four leaves. The smallest expected squared error in this family is 4/25.

The second example asks how much training could improve on a public predictor in the Covertype study. Training required a potential reduction in expected squared error of at least 0.01. For the full data pool, the upper bound was only 0.00603608. Screening therefore stopped the study before it used any of the 61,012 records reserved for training.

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
