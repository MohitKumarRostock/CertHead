# CertHead 2.1.0 demonstration of trustworthy AI

The demonstration explains the nine CertHead requirements for prediction error, differential privacy, detection rates, cost and review workload. A simulation using historical wind turbine data shows why the service withheld predictions for nine days while waiting for the next evaluation.

The [browser demonstration](https://mohitkumarrostock.github.io/CertHead/demo/) and the [two files for Hugging Face Spaces](https://mohitkumarrostock.github.io/CertHead/downloads/CertHead-2.1.0-Space.zip) use the same HTML page. It contains selected results from the wind simulation. The page requires no uploads and runs no analytics scripts. The [Hugging Face Space](https://huggingface.co/spaces/MohitKumarRostock/CertHead) has its own publication process. Check the evidence identifier on each site against the output of `python -I -m certhead verify`.

The **Review demand** view uses a synthetic batch of 100 inputs. Each input receives an independent randomized response. In the initial example, 20 inputs fall in the upper feature interval and 80 in the lower interval. The probability of a review is 369/419 in the upper interval and 50/419 in the lower interval.

The probability of receiving more requests than the team can review is 33.17% with 28 slots and 2.86% with 33 slots. If all 100 inputs fall in the upper interval, 93 slots are required to reduce this probability to at most 5%. The controls calculate these probabilities locally. They do not read files or issue predictions.

To verify the results embedded in the demonstration, install the Python distribution specified in `validation/wheel.txt` in a separate virtual environment. From the repository root, run `python -I outreach/space/check.py`. After building the documentation, run `python -I outreach/assemble.py --out site` to assemble the downloadable archives and the demonstration page.

For Hugging Face, use a Static HTML Space. Place only `README.md` and `index.html` from the Space archive in its root directory. Keep the paper citation and software attribution in the Space description. Test all six views. Check whether Hugging Face lists the Space on the paper’s page. A citation alone does not establish that association.

The optional check-in page records daily participation totals. Viewing the demonstration does not register a visit. The public register includes only reports whose authors consented to listing under the [published procedure](../validation/README.md).
