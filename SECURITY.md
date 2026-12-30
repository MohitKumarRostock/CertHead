# Security and privacy reporting

Please report a suspected disclosure, incorrect certificate, unauthorized prediction or change to the software privately. The same applies if the record of privacy spending, called the privacy ledger, appears incorrect. During a shadow evaluation the model runs alongside the regular process. Operators retain control of the equipment. A CertHead evaluation gives no permission to automate those decisions.

<a id="confidential-reporting"></a>

## Where should I report a concern?

For suspected software vulnerabilities, use [Report a vulnerability](https://github.com/MohitKumarRostock/CertHead/security/advisories/new) under the repository’s Security tab. For an incident at a participating site, contact the organization responsible for the evaluation through its designated private channel. If the GitHub option is unavailable, arrange a private route with the project owner before sending details. Keep sensitive information out of public issues, discussions, pull requests and build logs.

A report should contain only information the sender has permission to share. For a rule that asks for help, describe when the call should occur, what others should be able to see and which requirement may have failed. A synthetic example can illustrate a discrepancy without disclosing the original case or agreement.

- Identify the package version and installation method. Include the source commit or the checksum of the installation file if available.
- Name the affected component. Describe what you expected and what happened.
- Give the approximate time and describe which operations were affected. Indicate whether the device may have sent a message or the ledger may have reserved part of a privacy budget.
- Use synthetic records to illustrate the problem. Remove sensitive details from diagnostic messages.

Exclude raw inputs, labels, lists of record identifiers, input tokens, customer identifiers, ledger copies, authentication headers, live monitor URLs and private traces. If the investigation requires additional evidence, agree on who may receive it, how to transfer it and how long to retain it.

<a id="containment-and-recovery"></a>

## How should an operator respond?

1. Stop processing affected requests. Pause scheduled evaluations and any pending publication. Route decisions to human review. A warning on the dashboard cannot prevent a device from transmitting a message.
2. Restrict access to the current privacy ledger, evidence directory, source commit and trusted identifiers. Preserve these records. Stop all affected processes before attempting recovery. An interrupted operation may already have consumed its privacy budget.
3. If access details were exposed, stop the affected local services and replace their credentials before reuse. Preserve the ledger entries that associate each protected record or prediction request with its identifier.
4. Compare the checksum of the installation file with a value obtained from an independently trusted source. Check the package contents, dependencies and build configuration. If the verifier may be compromised, use a trusted copy to reproduce the recorded decisions offline.
5. With the responsible operator, compare the latest trusted event identifier, recorded times, authorization status and privacy expenditure with the saved records. Do not roll back the ledger, assign another identifier to the same input or repeat a randomized operation to recover a lost response. Resume only after the operator identifies the cause and confirms that each operation is authorized.

Identify the software versions and guarantees affected by the incident. Prepare a regression test using synthetic records and a software fix. Coordinate any advisory with the responsible maintainers. Keep the original evidence traceable and avoid disclosing incident details that could identify participants.

See [privacy boundaries](docs/privacy.md) and [monitoring and recovery](docs/operations.md) for the limits of local enforcement.
