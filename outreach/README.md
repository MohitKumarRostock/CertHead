# CertHead 2.1.0 demonstration of trustworthy AI

Start with the framework and its risk, privacy and review requirements. Then inspect the historical wind example to see why permission can lapse between assessments.

The [six-view browser demo](https://mohitkumarrostock.github.io/CertHead/demo/) and the [two-file Space bundle](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Space.zip) use the same static page and a frozen extract of the published evidence. The demo runs without uploads or analytics scripts. The [Hugging Face Space](https://huggingface.co/spaces/MohitKumarRostock/CertHead) is updated separately and may show an earlier version.

The **Assurance** view uses synthetic counts and a two-symbol probability calculation. Its experimental examples are separate from the released wind evidence. At the default mix, 28 slots give 33.17% overflow and 33 slots give 2.86%. Choosing the worst mix requires 93 slots for the illustrative 5% target. These controls do not issue predictions or read files.

To check the extract, install the pinned public wheel from `validation/wheel.txt` in an isolated environment. Run `python -I outreach/space/check.py` from the repository root. Use `python -I outreach/assemble.py --out site` after the documentation build to create the ZIPs and the hosted demo.

For Hugging Face, use a public Static HTML Space. Place only `README.md` and `index.html` from the Space bundle in the Space root. Keep the arXiv link and the software attribution in the card. Verify the six interactive views and check the paper association on the Hub separately. A link in the card does not guarantee placement on arXiv.

For participation counts the optional check-in page stores aggregate daily totals. No viewer is counted by the demo automatically. The validation register covers only consented submissions reviewed under the [published procedure](../validation/README.md).
