# Reconstructing the evidence comparison

This optional reconstruction repeats the Phase 11.10 retrieval and source checks. The separate [decision replay](../replay/README.md) requires no model or manuals. The reconstruction was tested on CPython 3.12.16 with the packages in requirements.txt on a CPU.

## Inputs

The program reads locally supplied public files. It does not download missing sources. Each manual in the input directory has a filename consisting of the ID in [the inventory](sources/sources.csv) followed by .html. Digests refer to the original bytes. The [model directory](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41) contains tokenizer.json and onnx/model.onnx. Both digests appear in study/encoder.py. Access and reuse remain subject to each provider's terms.

In a separate environment, the following commands run from this directory.

```sh
python3 -m pip install -r requirements.txt
python3 -IB verify_sources.py --manuals /path/to/manuals --model /path/to/model
```

The program builds fresh numerical outputs in a temporary directory. It checks cases.csv, segments.csv and revisions.csv against the published files byte for byte. A mismatch stops the check. Source changes and platform differences can affect reproducibility. No approval is drawn. Neither the original documents nor model weights are part of the distribution.

## What to inspect

- study/protocol.md and its SHA-256 digest preserve the laboratory plan. The two samples were independently drawn with replacement and can repeat keys. The heading about disjoint experiments refers to separate decisions. It does not imply different underlying requests. The original plan was locally recorded without external registration.
- study/service.py compiles the full index. study/run.py checks each admission against study/frame.py and reference/parse.py. The reference reads the original file as HTML events. Both implementations depend on the publisher's markup and the same task definition.
- study/challenge.py tests ten changes to every complete direct response. The cases file records the attempted and accepted changes. These counts describe constructed corruptions.
- Each row of evidence/segments.csv identifies a matched span by the request key and one-based inclusive source lines. Heading and section numbers group identical titles and byte sequences. Alert and paragraph counts concern literal HTML markers.
- study/revisions.py is a secondary analysis of document pairs sharing at least one model number. It uses the first document in ID order for a substitution. It makes no assumption about chronology. Text differences can be editorial.
- The inventory retains canonical source locations and content digests. Search-session identifiers and tracking addresses were omitted for this edition. The original internal file manifest covered those columns. The public archive has its own manifest. The scoring endpoints and outcomes are unchanged.

The comparison assumes a correct revision and task. Source coverage alone cannot establish applicability, safety or whether a generated answer adequately addresses a user request.
