| case | content | placement | spacing | breaks | strict | structure | shapes | paint | follow | gaps | pages |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **median** | 100 (+0.14) | 100 | 99.3 (-0.02) | 99.15 (-0.09) | 96.99 (+0.31) | 100 | 99.03 (-0.09) | 100 | 100 | 100 | |
| brilliant-cv ‡ | 99.75 (+0.16) | 97.82 (+0.66) | 99.67 (+0.07) | 99.13 (+0.34) | 96.23 (+1.64) | 100 | 93.26 (-0.13) | 100 | 100 | 100 | 1 |
| card-in-grid | 100 (+5.13) | 100 | 100 | 97.37 (+0.82) | 100 (+5.13) | 100 | 100 | 100 | 100 | 100 | 1 |
| classy-german-invoice | 100 (+0.99) | 100 | 100 | 100 | 100 (+0.99) | 100 | 100 | 100 | 100 | 100 | 1 |
| clean-dhbw ‡ | 98.24 (-0.59) | 99.11 (+0.18) | 96.4 (-0.05) | 87.25 | 6.26 (-0.83) | 97.27 | 88.01 | 99.74 (-0.01) | 100 | 100 | 0.923 |
| clean-math-thesis ‡ | 97.36 (+0.06) | 99.51 (+0.06) | 98.26 (+0.08) | 99.5 | 86.99 | 91.93 | 94.49 | 100 | 100 | 100 | 1 |
| gradient-sidebar | 100 | 100 | 97.33 | 92.36 | 75.95 | 100 | 100 | 99.52 (-0.12) | – | 100 | 1 |
| half-point-column | 100 | 100 | 95.22 (-4.78) | 92.93 (+0.22) | 73 | – | 100 | 96.67 | – | 100 | 1 |
| imprecv | 100 | 100 | 100 | 99.3 (-0.23) | 99.65 (-0.12) | 100 | 99.06 | 100 | 100 | 100 | 1 |
| margin-row-numbers | 100 (+3.49) | 100 | 100 | 100 | 100 (+3.49) | 100 | – | 100 | – | 100 | 1 |
| modern-cv ‡ | 98.32 | 100 | 94.04 (-0.94) | 95.73 (-4.27) | 83.69 (-14.15) | 100 | 90.74 (-9.26) | 99.7 | 100 | 100 | 1 |
| orange-book | 96.92 (+1.99) | 97.05 (+0.11) | 96.46 (+0.74) | 96.96 (-0.05) | 4.09 (-5.58) | 92.37 | 50.49 | 89.89 | 100 | 100 | 0.935 |
| pesha | 98.15 | 100 | 100 | 99.15 (+0.04) | 98.34 | 100 | 100 | 100 | 100 | 100 | 1 |

‡ fonts substituted in the renderer (24 cases): widths and breaks there may differ for that reason, not the export.
- article-two-column: substituted NewCMMath
- auto-columns: substituted TeXGyreTermes
- bloated-neurips: substituted NewCMMath, TeXGyreTermes
- bookly: substituted LibertinusSerif, NewCMMath
- brilliant-cv: substituted SourceSans3
- charged-ieee: substituted NewCMMath, TeXGyreTermes
- classic-jmlr: substituted NewCMMath
- clean-dhbw: substituted LibertinusSerif, NewCMMath, SourceSans3
- clean-math-thesis: substituted NewCMMath
- elsearticle: substituted STIXTwoMath
- equations: substituted NewCMMath
- fh-joanneum-iit-thesis: substituted NewCMMath
- fine-lncs: substituted NewCMMath
- graceful-genetics: substituted NewCMMath, TeXGyreHeros
- ledger-rail: substituted PlayfairDisplay
- minimal-cv: substituted LibertinusSerif
- modern-cv: substituted SourceSans3
- qm-numbered-letter: substituted Roboto
- qm-sample-memo: substituted TeXGyreTermes
- rubber-article: substituted NewCMMath
- sepia-memo: substituted LibertinusSerif, NewCMMath
- smooth-tmlr: substituted NewCMMath
- tonguetoquill-usaf-memo: substituted TeXGyreTermes
- unequivocal-ams: substituted NewCMMath

† limited by this renderer (see `renderer_limited` in corpus.toml); not gated.

**Regressions**
- half-point-column: spacing 100.0 -> 95.22
- modern-cv: breaks 100.0 -> 95.73
- modern-cv: strict 97.84 -> 83.69
- modern-cv: shapes 100.0 -> 90.74
- orange-book: strict 9.67 -> 4.09
