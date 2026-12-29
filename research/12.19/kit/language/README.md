# A fixed language experiment

The general method applies to a finite choice between paired predictions and a fixed randomized instruction. This illustration uses two quantized language models. It examines the choice between their answers, the estimation of primary error and the information visible in a review instruction.

## Reproduction from stored scores

All commands below start in the extracted kit root. Running the first command needs Python and its standard library only.

```sh
python -ISB run.py pipeline --verify language/pipeline.json
python -ISB run.py audit language
python -ISB run.py demo orders --summary
python -ISB run.py demo orders_swap --summary
```

The [full record](pipeline.json) contains five request and report pairs. One language calculation verifies the two score registers. Two predictions and two intervention calculations give the results for the two presentations. The [summary](summary.json) is provided for comparison. The 30-request studies have their own [reports](../examples/reports). Their signal is the number of orders minus one. The integrated 15-request assessment uses the randomized index from the stable head as its signal. The evidence and decision for each study are distinct.

## Cases and frozen scoring rule

The earlier [design](../source/src/certhead_unified/data/plan.json) and [artificial records](../source/src/certhead_unified/data/prompts.json) are supplied. Each of 30 prompts requests the status of a specified order. Three candidates describe shipped, processing and unknown status. The variant exchanges the description blocks on the 15 records containing two orders. The 15 single-order records are repeated unchanged. The targets, references and candidate order are identical.

The small model is primary. The base model supplies the alternative. Each model ranks the three complete sentences. For each candidate, conditional log probabilities of five text tokens and the end token are multiplied by one billion and rounded to the nearest integer with ties to even. The largest sum wins. The earlier candidate wins a tie. Both procedures were run on every case in this laboratory experiment. No network model access or operational intervention is involved.

The [original](../source/src/certhead_unified/data/orders_scores.json) and [paired](../source/src/certhead_unified/data/orders_swap_scores.json) registers contain 2,160 token entries and 120 selected replies in total. Every unchanged control retained its complete score record. The primary answer changed on Q20, Q25 and Q29, correcting the first and losing the other two. The alternative retained every answer. Both replies were wrong on 12 of 30 and 13 of 30 cases respectively. No selector between them can achieve error below 1/5 on either full register.

## Prediction and intervention on separate cases

The split is retrospective. No test case or exchanged presentation enters fitting. The two assessment groups share identifiers. They cannot be treated as independent samples. For each original odd-numbered request, the fitting cell equals twice the two-order indicator plus an indicator that the primary reply is unknown. The target is primary error. This construction uses no reference at prediction time. It presumes the primary reply is available locally. The signal for possible intervention is generated after that reply.

The fitting counts of correct and wrong replies are (1,2), (2,3), (2,3), (0,2). The stable optimizer assigns (1,0,0,1), with respective scores 1/2 for message zero and 3/4 for message one. A match to the assigned bit has probability 4/5. Both assessments retain this fit. Each even-numbered request contributes four units to the matching message and one unit to the other message. The total of 75 represents 15 cases averaged over channel randomness. Only the nominal result at allowance zero is interpreted. A linked uncertainty set would be needed for reference changes to underlying requests.

| Result | Original | Exchanged |
|---|---:|---:|
| Primary errors | 6/15 | 5/15 |
| Squared error in predicting those errors | 33/100 | 101/300 |
| Minimum error over all selectors between the two replies | 5/15 | 4/15 |
| Largest admissible minimum slack | −1/5 | −2/15 |
| Joint likelihood ratio | 4 | 4 |

The optimal witness skips every call. The first two error slacks of that witness equal the displayed margin. The observation consists of five transmitted bits and one instruction obtained from them under a fixed rule. Conditional on the bits the instruction law is unchanged by a one-input replacement, so its factor cancels. The bits themselves attain four. Every variant also passes 30,720 explicit directed comparisons, including the 25,600 comparisons for unselected positions with zero probability on both sides. The guarantee excludes the answer text, the prompts, the fitted model, the recorded scores and the logs. It assumes fixed parameters and a single batch. No permission to operate follows.

## Fresh inference

The numerical runs used CPython 3.12.16 on Linux x86-64 with [the recorded direct dependencies](../language-requirements.txt). Install those dependencies in a separate environment if needed. Their indirect dependencies and the model files are not included. The inference implementation uses ONNX Runtime on CPU with one thread per parallelism setting. Numerical differences on other machines may prevent equality. A mismatch stops this exact replay.

The [model file manifest](../source/src/certhead_unified/data/prompts.json) gives the six SHA-256 values under `models`. The two sources are Xenova revisions of [FLAN-T5-small](https://huggingface.co/Xenova/flan-t5-small/tree/311454e83bc784267fd7eef5940ee854144abbec) and [FLAN-T5-base](https://huggingface.co/Xenova/flan-t5-base/tree/c6a1b98a4a35e1063d88edaceef4dc52cf3b2784). The tokenizer is at the upstream root and the encoder and decoder graphs are in the upstream `onnx` directory. The tested local files occupy about 357 MiB.

| Local directory | Expected filenames |
|---|---|
| `../models/small` | `tokenizer.json`, `encoder_model_quantized.onnx`, `decoder_model_quantized.onnx` |
| `../models/base` | `tokenizer.json`, `encoder_model_quantized.onnx`, `decoder_model_quantized.onnx` |

The next commands run the two models locally. The interpreter must see the optional packages, so these commands omit `-S`. No model is downloaded by the program. Each execution scores both presentations. The integrated study requires the fresh registers to match the stored digests before it consumes the identical records.

```sh
python -IB run.py pipeline --cache ../models --out ../new-inference.json
python -IB run.py pipeline --cache ../models --verify ../new-inference.json
python -IB run.py verify language/request.json language/report.json --receipt language/receipt.json --cache ../models
```

The [integrated local result](pipeline-local.json) and [verification](verified-local.json) include the actual source mode. The separate [request](request.json), [report](report.json) and [receipt](receipt.json) document the language calculation used in that experiment. Exact report comparison includes platform metadata. The routine offline check compares the archived observations with score replay without claiming it reran any model.

## Verification of the archived study

The seven JSON records are the request, report and receipt for the local language calculation, the linked calculation from stored scores, its summary, the linked local calculation and its verification. The audit compares all seven with expected records reconstructed from stored scores and the known host description. It cannot establish provenance. Fresh execution is a separate comparison. The research candidate also accepts the seven records of the earlier unified release when supplied together.
