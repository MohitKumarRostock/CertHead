# Evidence for joint privacy and risk assessments

Open [index.html](index.html) locally with JavaScript enabled. The page is self-contained. It displays stored results from 16 assessments, eight finite registers and one linked study. The browser makes no network requests and runs no model. The accompanying Python software recomputes results. No finding grants operating permission.

## Feasibility under a privacy constraint

Start with **Shared errors**. The two procedures are both wrong on 342 of 1,801 equally weighted artificial cases. With fixed references the best margin is 1/966500. Increasing the shared count by one makes the best margin negative. Allowing one reference change has the same effect here. Removing harms leaves the shared count unchanged, but intervention can no longer improve on the alternative alone. The shared count therefore provides a necessary condition only.

**Example** selects any of the eight registers. **Compare all eight exact results** displays their margins and the model assumptions. The [proof](../proof/README.md) explains the restriction to at most 5,000 cases and the scope of the privacy guarantee. The [earlier results](../proof/results.json) supply the registers and exact margins. Their historical report identifiers refer to the earlier candidate. Recalculation with this candidate produces its own report identifiers.

To repeat the original assessment, choose **Original**, then **Save count table**. Run the following commands in the download directory with `certhead-unified 0.1.0rc2` installed. Choose a fresh output filename.

```sh
certhead-unified screen frontier.json
certhead-unified assess frontier.json --out frontier.report.json
certhead-unified verify frontier.json frontier.report.json
```

The screen returns `unresolved` in this case. The full assessment establishes strict feasibility. In general, `unresolved` can precede either a positive or a negative result.

## Scope of the stored assessments

**Prediction** varies the response ratio on fixed fitting and assessment tables. **Replay** shows how stable CertHead v2.1.0 checked earlier decisions. **Intervention** examines a choice between procedures when references can change. **Joint observation** compares two limits when the observer sees five randomized messages and the instruction.

Use **Save input** and **Save full report** to obtain the selected pair. The displayed command verifies it by recomputation. For example, the first joint observation uses

```sh
certhead-unified verify joint.json joint.report.json
```

The identifiers refer to canonical content. The report digest excludes its own identifier. Reproduction can verify a finding that one or more requirements failed.

## Illustration with language models

**Language models** compares the two model replies on 30 artificial requests. **Linked model study** opens a separate retrospective assessment using the stable prediction head and an intervention rule. The head fits the 15 odd-numbered requests. Both variants use the same 15 even-numbered requests for evaluation. The order selector changes both displays. The two variants provide paired observations on one set of requests.

**Save full linked report** exports one record for both variants. Verify it with `certhead-unified pipeline --verify pipeline.json`. **Save input** and **Save full report** in the next section refer to the 30-request assessment. The builder compares the linked [summary](../language/summary.json) against the [full report](../language/pipeline.json). Score replay uses stored scores and establishes no claim about fresh inference.

## Reproduction with the kit

The launcher can replace the installed command. Start at the root of the extracted kit with Python 3.12 or 3.13 and use new output paths.

```sh
python -ISB run.py check
python -ISB run.py verify examples/inputs/head.json examples/reports/head.json
python -ISB run.py audit language
python -ISB reader/build.py --out ../rebuilt.html
cmp reader/index.html ../rebuilt.html
```

The optional browser test uses Node.js, `playwright-core` and a local Chromium executable. Set `CHROMIUM` to the executable path. The command creates a directory for screenshots and exports.

```sh
node reader/browser.cjs ../reader-test
```

The [internal browser run](browser.json) checked 24 selections at 19 widths from 300 to 1,280 pixels. It compared 32 input and report files and one linked report byte for byte. It also compared the eight exported count tables as parsed JSON objects with the earlier registers. These checks cover the tested Chromium configuration. External evaluation and field validation remain open.
