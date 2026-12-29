# Research release decision

## Preparation record

The candidate is prepared for review. No public publication, deposit, signed tag, package-index upload or change of stable software is recorded by this archive. The version belongs to the research interface only. An archive build date is not a publication date.

| Distribution | Identity | Status |
|---|---|---|
| Unified interface | `certhead-unified 0.1.0rc2` | Research candidate |
| Finite review | `certhead-review 0.1.0rc1` | Preserved dependency |
| Stable prediction | `certhead-ai 2.1.0` | Preserved stable distribution |

The [lock](requirements.lock) records the exact three wheel identities. The [build record](qualification/build.json) identifies the new source archive. The [file inventory](SHA256SUMS) covers the contents except the inventory itself. It detects changed listed files given a trusted inventory. It cannot establish origin or exclude every additional file in an extraction directory.

## Internal evidence and open decisions

The project compared the complete records, compiled the earlier decisions, tested clean installations, upgrades and rollback, repeated the model illustration and evaluated an offline browser reader. The [qualification guide](qualification/README.md) distinguishes what each check covers. Public packaging checks do not establish a service's privacy, external reproducibility or operating authority.

The candidate is intended for public technical evaluation after the project identifies and approves an exact source revision and the distribution destinations. The proposed release should be separate from stable software. It should preserve prior research assets and provide the exact candidate, checksums, licenses, manuscript and a clear account of limitations. No identifier of a stable deposit should be reassigned.

External review remains open. A reviewer can choose a case before execution, retain both agreements and disagreements and report omitted tests using the [evaluation materials](evaluation/README.md). A material discrepancy warrants investigation against the preserved files. Changes should receive a new candidate identifier. Broader performance or commercial claims require evidence appropriate to their scope. No participating service was available.

## Reproduction of the paper

The editable manuscript is in [paper](paper). Run `pdflatex -interaction=nonstopmode -halt-on-error CertHead-Phase-12.19.tex` twice there in a separate working copy with the packages and fonts listed in [style.tex](paper/style.tex). The vector figure is included. Optional regeneration with `python paper/timing.py` from the archive root uses Matplotlib and the recorded times. Toolchain differences can change PDF bytes.
