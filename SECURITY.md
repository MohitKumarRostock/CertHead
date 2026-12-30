# Security and privacy reporting

Use a private channel to report suspected disclosures, incorrect certificates, unauthorized predictions or unexpected software changes. The **privacy ledger** records how much of the privacy budget each operation consumes. Report any discrepancy in this record through the same private channel.

<a id="confidential-reporting"></a>

<a id="where-should-i-report-a-concern"></a>

## Confidential reporting channels

For a suspected software vulnerability, select [Report a vulnerability](https://github.com/MohitKumarRostock/CertHead/security/advisories/new) under the repository’s Security tab. If that option is unavailable, agree on a private channel with the project owner before sending details. For an incident at a participating site, use the private channel designated by the organization responsible for the evaluation. Keep sensitive information out of public issues, discussions, pull requests and build logs.

## Information for the investigation

Include only information you have permission to share. If the incident concerns a service that requests a missing record from a second source, describe when the service should contact that source, what each recipient should be able to observe and which requirement may have failed. A synthetic example can illustrate the problem without disclosing the original evidence or agreement.

- Identify the package version and installation method. Include the source commit or the checksum of the installation file if available.
- Identify the affected component and compare its expected behavior with the observed result.
- Give the approximate time and identify the affected operations. Indicate whether a device may have transmitted a message or the ledger may have reserved part of the privacy budget.
- Use synthetic records to illustrate the problem. Remove sensitive details from diagnostic messages.

Exclude raw inputs, labels, lists of record identifiers, input tokens, customer identifiers, ledger copies, authentication headers, live monitor URLs and private traces. If the investigation requires additional evidence, agree on who may receive it, how to transfer it and how long to retain it.

<a id="containment-and-recovery"></a>

<a id="how-should-an-operator-respond"></a>

## Incident containment and recovery

During a **shadow evaluation**, the model runs alongside the existing procedure and operators retain control of the equipment. A CertHead evaluation grants no permission to automate these decisions.

1. Stop processing affected requests. Pause scheduled evaluations and pending publication. Refer decisions to human reviewers. A dashboard warning alone cannot prevent a device from transmitting a message.
2. Preserve the current privacy ledger, evidence directory, source commit and trusted identifiers. Restrict access to these records. Stop all affected processes before attempting recovery. An interrupted operation may already have consumed its privacy budget.
3. If credentials were exposed, stop the affected local services and replace their credentials before restarting them. Preserve the ledger entries that link each protected record or prediction request to its identifier.
4. Compare the checksum of the installation file with a value obtained from an independently trusted source. Check the package contents, dependencies and build configuration. If the verifier may be compromised, use a trusted copy to reproduce the recorded decisions offline.
5. With the responsible operator, compare the latest trusted event identifier, recorded times, authorization status and privacy expenditure with the saved records. Do not roll back the ledger, assign another identifier to the same input or repeat a randomized operation to recover a lost response. Resume only after the operator identifies the cause and confirms that each operation is authorized.

Identify the affected software versions and guarantees. Prepare a software fix and a regression test that uses synthetic records to reproduce the failure. Coordinate any advisory with the responsible maintainers. Preserve the original evidence and its provenance. Exclude details that could identify participants from any public account of the incident.

See [privacy boundaries](docs/privacy.md) and [monitoring and recovery](docs/operations.md) for the limits of local enforcement.
