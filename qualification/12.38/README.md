# CertHead Aggregate qualification · Phase 12.38

This development branch tests the standalone calculator and companion scripts on synthetic counts. It preserves stable v2.1.0, the public integrated candidate and the original aggregate wheel. This is a qualification fixture. The source distribution, trained models, benchmark records, private returns and study answers are not part of this test. No package index upload, new stable release or commercial authorization is implied.

The exact fixture `CertHead-Qualification-12.38.zip` has SHA-256 `9fb2ea60f1cef45a9e730a2beced31bc43fb692d5045a74694e6a5a69faf1631`. It contains the unmodified `certhead-aggregate 0.2.0rc1` wheel, test suite, original single-observer comparison, separate joint record verifier, instructions, terms and notices. It requires a trusted host with CPython 3.12 or 3.13, venv and a pip supporting `--python`. Compare the digest against a separately retained reference before extraction.

~~~sh
python -IB CertHead-Qualification-12.38/qualify.py trial38 --exercise
~~~

The run creates a dedicated environment and synthetic records in a new directory. It also tests a second disposable installation, checks refusal after a missing module and verifies that the original still works. The stored result is `trial38/qualification.json`. A successful replay means agreement with the stated comparison. The exercise cannot establish field effectiveness, user understanding or permission to operate.

CertHead project, 30 December 2026. Project code follows Apache 2.0 and original project text follows CC BY 4.0. The fixture includes notices and attribution. AI assistance was used in development and testing.
