# CertHead 2.1.0 public demonstration

The [live Hugging Face Space](https://huggingface.co/spaces/MohitKumarRostock/CertHead) and the [browser demo](https://mohitkumarrostock.github.io/CertHead/demo/) use the same static page as the [two-file Space bundle](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Space.zip). Both use a frozen extract of the published evidence. No uploads or analytics scripts run on this page.

To check the extract, install the pinned public wheel from `validation/wheel.txt` in an isolated environment. Run `python -I outreach/space/check.py` from the repository root. Use `python -I outreach/assemble.py --out site` after the documentation build to create the ZIPs and the hosted demo.

For Hugging Face, use a public Static HTML Space. Place only `README.md` and `index.html` from the Space bundle in the Space root. Keep the arXiv link and the software attribution in the card. Verify the four interactive views and check the paper association on the Hub separately. A link in the card does not guarantee placement on arXiv.

For participation counts the optional check-in page stores aggregate daily totals. No viewer is counted by the demo automatically. The validation register covers only consented submissions reviewed under the [published procedure](../validation/README.md).
