# Attribution and distribution scope

## Included materials

The [project notice](NOTICE) records the changes made for Phase 12.19. Mohit Kumar maintains [CertHead](https://github.com/MohitKumarRostock/CertHead). The [citation record](CITATION.cff) distinguishes the candidate, the stable software and the [scientific work of Mohit Kumar and Somayeh Kargaran](https://arxiv.org/abs/2612.36569v1).

| Distribution | Material and attribution |
|---|---|
| `certhead-unified` 0.1.0rc2 | CertHead code, artificial requests, candidate replies, numerical scores and research records. The [earlier notice](ORIGIN.txt) describes the Phase 12.16 source. Its exclusions concern the earlier wheel. |
| `certhead-review` 0.1.0rc1 | Unmodified CertHead finite decision review wheel with aggregate examples and its own notices. |
| `certhead-ai` 2.1.0 | Unmodified wheel of the [stable release](https://doi.org/10.5281/zenodo.25585259). Its embedded `THIRD_PARTY.md` identifies the sources of the historical evidence. |

The project code uses the [Apache License 2.0](LICENSE). The original documentation, teaching materials and seven packaged language records use [Creative Commons Attribution 4.0 International](CC-BY-4.0.txt). The two licenses cover different components. Retain the component notices, identify modifications and preserve the applicable attributions when redistributing the material.

## Sources of observations

The stable wind study uses 2014–2015 observations from [ENGIE La Haute Borne through OpenOA](https://openoa.readthedocs.io/en/latest/examples/01_utils_examples.html). CertHead supplies derived statistics, randomized symbols, receipts, intervals and simulated decisions. The underlying measurement archive and original power labels are excluded.

The language study scored fixed replies with Google’s FLAN-T5-small and FLAN-T5-base using Xenova ONNX conversions. The [reproduction guide](language/README.md) links the exact revisions. The [input manifest](source/src/certhead_unified/data/prompts.json) records the six file digests. The package excludes weights, ONNX graphs and tokenizer files. NumPy, ONNX Runtime and Tokenizers are [optional dependencies](language-requirements.txt) installed separately under their own terms.

## Scope of the review

This inventory records provenance and package contents. It conveys no rights in upstream materials and implies no endorsement. The supplied records do not establish independent clearance for commercial reuse of the underlying data or models. Before extending distribution to those assets, check each source’s terms for the intended use. A matching digest establishes file identity only.
