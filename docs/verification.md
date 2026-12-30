<a id="verify-an-outcome-independently"></a>

# Verification of model selection and authorization

The CertHead verifier reconstructs model selection decisions and checks the authorization in force for each simulated request. The v2.2.0 package includes statistics and an event log from a [historical wind simulation](wind.md). Verification requires no raw turbine measurements, local privacy ledger or running prediction service.

The commands below apply to the prediction study. A separate [verification procedure](joint.md) checks an intervention record against its case and observation agreement.

The following example assumes an installed copy of `certhead-ai==2.2.0` and a writable directory in which the output filenames are unused.

```sh
python -m certhead verify
python -m certhead export --out evidence.json
python -m certhead report --out wind.html
```

The first command reconstructs the decisions and prints a JSON summary. The second saves the evidence in `evidence.json`. The third creates an interactive offline report in `wind.html`. Verification grants no permission to issue predictions.

<a id="check-the-expected-outcome"></a>

## Expected verification results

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

The following command checks the exported file against the published evidence identifier. A trustworthy comparison requires a verifier and an expected identifier obtained independently of the file under review.

```sh
python -m certhead verify --file evidence.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
```

The identifier is computed from a standardized representation of the evidence that excludes the field holding the identifier itself. A checksum of the formatted JSON file therefore differs from the evidence identifier. The verifier reconstructs the expected content and compares it with the submitted file. Verification stops if the file is unavailable, identifiers disagree or a consistency check fails.

## What is reconstructed?

The verifier compares the software and study protocol with the versions recorded in the evidence. It reconstructs the candidate models from the released statistics and repeats the calculations for each model and period. It then compares all 60 candidate reports and five decisions with the recorded results.

For each request, the verifier identifies the decision in force at the time and determines whether the authorization had expired. It checks whether the randomized message was a possible output of the selected model. It also checks the sequence in which the service recorded predictions and matched them to measured power values.

The study records a hash of the v2.0 package initialization file. The v2.1.0 and v2.2.0 verifiers substitute the v2.0 version string in memory when checking that hash. All other bytes in the file and all other source files listed in the study must match the recorded versions. These checks establish consistency with the study record. They cannot establish the origin of an executable or the state of the computer that ran the study.

<a id="your-own-pilot"></a>

<a id="verify-decisions-for-another-application"></a>

## Verification for another application

For another application, `verify_renewal` checks the saved sequence of model evaluations and decisions. The variable `export_path` identifies the exported history. The latest event identifier, `trusted_event_id`, comes from an independently retained record. Before the first event, the initial identifier is available as `track.status()["tip"]`, where `track` is the study’s renewal object.

```python
from certhead import verify_renewal

history = verify_renewal(export_path, expected_id=trusted_event_id)
for event in history["events"]:
    print(event["name"], event["passed"], event["action"])
```

The verifier reconstructs the recorded decisions. The site must compare the plan and the definition of each evaluation set with the registered protocol. It must also check how the application receives labels, detects missing values and records delivery times.

<a id="scientific-examples"></a>

## Minimum prediction risk and screening before training

The following examples require an installed copy of CertHead and the root directory of the [v2.2.0 repository](https://github.com/MohitKumarRostock/CertHead/tree/v2.2.0), which contains the example programs.

```sh
python -m examples.finite_law
python -m examples.covertype
```

The first example uses a finite probability distribution and a decision tree with at most four leaves. The minimum expected squared error over the permitted predictors is 4/25.

The second example evaluates how much training could reduce expected squared error relative to the public predictor in the Covertype study. The upper bound on this reduction for the full data pool is 0.00603608. The study required a reduction of 0.01 to justify training. Since the upper bound is below that threshold, the procedure leaves all 61,012 records reserved for training unused.

Both examples use public inputs and require no additional random noise. The [scientific references](citation.md) identify the paper and experimental code.

Reproducing the calculations in Tables 1–6 of [the scientific paper](https://arxiv.org/abs/2612.36569v1) requires an authorized copy of `examples/paper_counts.json` from CertHead v2.0. Its SHA-256 checksum is `a226ffd1658ec82a7e69646fc3574194b48de9bf6e10d3ae46f34180b6adc789`. The v2.1.0 and v2.2.0 packages exclude the saved random draws from that simulation. The command `python -m certhead.paper_replay PATH_TO_COUNTS` accepts the path to this file in place of `PATH_TO_COUNTS`.

## Optional source check

The [OpenOA archive](https://raw.githubusercontent.com/NatLabRockies/OpenOA/9bfc7a3dc542b17bbfc06b692dbfb8b23c754975/examples/data/la_haute_borne.zip) contains turbine measurements from 2014 and 2015. The [source notice](https://github.com/MohitKumarRostock/CertHead/blob/v2.2.0/THIRD_PARTY.md) describes their provenance. The recorded SHA-256 checksum is `be5ea66a3355286e491f5618250dc83e85252a8cb337748d7ba19edc50df6138`. With that archive available locally, the following command reconstructs the assignment of records to datasets and checks the study design derived from the public records. It leaves the fitted models and their authorization unchanged.

```sh
python -m certhead rebuild-public --raw la_haute_borne.zip
```
