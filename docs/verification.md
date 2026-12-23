# Verify an outcome independently

The installed package includes the historical wind evidence. Run the command from any directory after installation. The built-in reviewer has no need for the original data, a site ledger or a running service.

```sh
python -m certhead verify
python -m certhead export --out evidence.json
python -m certhead report --out wind.html
```

The first command prints a JSON summary. The second creates a portable copy. The third produces a self-contained, offline explorer. Output files must have new names. The explorer displays the historical simulation and cannot grant permission to make a prediction.

## Check the expected outcome

| Field | Expected value |
|---|---|
| `verified`, `deployable` | true, false |
| `passed` | 9, 9, 9, 9, 9 |
| `reports`, `journal_entries` | 60, 3,461 |
| `served`, `joined`, `expired` | 1,525, 1,525, 36 |
| `replay_privacy_spend` | 0 |

To compare an exported file against an independently retained identifier, use the following single command.

```sh
python -m certhead verify --file evidence.json --id 3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29
```

This identifier covers the canonical evidence body without its own identifier field. It differs from a checksum of the formatted file. A mismatch, unavailable file or invalid release stops the comparison. Keep your verifier and trusted identifier independent of untrusted evidence.

## What is reconstructed?

The reviewer checks the registered source profile and protocol. It reconstructs the candidate list from the earlier releases, repeats the calculations and compares all reports and transitions. A second chronology check identifies the decision available at each request, the expiry boundary and the response alphabet. Rebuilding the journal checks the order in which predictions and label joins were recorded.

The original profile includes a hash of the v2.0 package initializer. To verify it, the v2.1 reviewer reconstructs its historical bytes by reverting exactly one version literal in memory. All other bytes of that file and all other source files in the registered profile must match. An additional check compares the full evidence ID. This preserves the original historical claim. It does not authenticate a new executable or independently validate the machine that ran the study.

## Your own pilot

Use the generic verifier for your own exported renewal history. The built-in command above checks only the published wind study.

```python
from certhead import verify_renewal

history = verify_renewal(export_path, expected_id=trusted_event_id)
for event in history["events"]:
    print(event["name"], event["passed"], event["action"])
```

The expected ID is the independently retained history tip. It is the latest event ID, or the base digest from `track.status()["tip"]` if there have been no events. Compare the plan and cohort definitions with the separately registered protocol. The general verifier checks a renewal history. It does not validate a site's independent label-delivery system.

## Scientific examples

From the installed project’s source root, run both calculations.

```sh
python -m examples.finite_law
python -m examples.covertype
```

The first derives the minimum risk of 4/25 at a four-leaf cap in the finite-law example. The second recovers the full-pool upper bound of 0.00603608 for the published Covertype comparison. This is below 0.01, so the decision leaves 61,012 reserved records untouched. Both examples use public inputs and no new noise draws. See [the paper and reference revision](citation.md).

For the complete six-table arithmetic replay, holders of the earlier research fixture can run `python -m certhead.paper_replay PATH_TO_COUNTS` with the authorized v2.0 `examples/paper_counts.json`. The required SHA-256 is `a226ffd1658ec82a7e69646fc3574194b48de9bf6e10d3ae46f34180b6adc789`. The retained simulation draws are excluded from this package.

## Optional source check

If you hold the original [OpenOA archive](https://raw.githubusercontent.com/NatLabRockies/OpenOA/main/examples/data/la_haute_borne.zip), you can reconstruct the registered roster and public design. The archive must match SHA-256 `be5ea66a3355286e491f5618250dc83e85252a8cb337748d7ba19edc50df6138`. The upstream file can change. The check uses the 2014–2015 turbine table. It does not refit the candidates or renew the grant.

```sh
python -m certhead rebuild-public --raw la_haute_borne.zip
```
