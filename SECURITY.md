# Security and privacy reporting

Use a private reporting route for suspected disclosure, incorrect certification, unauthorized inference, ledger inconsistency or a compromised distribution. CertHead supports human-supervised shadow evaluation. It does not authorize automatic equipment control.

## Report privately

Use the established private channel for the maintainer or the organization operating your pilot. If no route has been agreed, ask the project owner for a private channel before sending details. Keep sensitive information out of public issues, discussions, pull requests and build logs.

Include the following when safe.

- Package version, source revision or artifact checksum and installation method.
- Affected component, expected behavior and observed behavior.
- The approximate time and scope of impact, including whether a message may have been released or a privacy charge reserved.
- A minimal example using fabricated data and redacted diagnostics.

Exclude raw inputs, labels, roster files, input tokens, customer identifiers, ledger copies, authentication headers, live monitor URLs and private traces. If exact evidence is needed, agree on a restricted transfer and retention procedure first.

## Contain an incident

1. Stop affected requests, scheduled assessments and any pending publication. Route decisions to human review. A warning on the dashboard alone cannot block a sender.
2. Preserve the current ledger, evidence directory, source revision and trusted identifiers under restricted access. Stop all affected workers before recovery. An interrupted operation may already have spent its allowance.
3. If access details were exposed, stop the affected local services and replace their credentials before reuse. Keep the privacy ledger and the original identity bindings intact.
4. Check the installed artifact against an independently trusted checksum. Review the package contents, dependencies and workflow revision. If the verifier may be compromised, use a separately trusted copy for offline replay.
5. Reconcile the last trusted tip, clock history, model authorization and accounting with the responsible operator. Never roll back the ledger, create a replacement identity or repeat a protected draw to recover a lost response. Resume only after the cause is understood and the current authority permits it.

For an affected release, identify the versions and claims in scope. Prepare a regression test with synthetic records and a corrected release. Coordinate any advisory with the responsible maintainers. Keep the original evidence traceable and avoid disclosing incident details that could identify participants.

See [privacy boundaries](docs/privacy.md) and [monitoring and recovery](docs/operations.md) for the limits of local enforcement.
