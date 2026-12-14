| case | content | placement | spacing | breaks | strict | structure | shapes | paint | follow | gaps | pages |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **median** | 99.67 (-0.19) | 100 | 99.32 | 99.41 (+0.17) | 95.69 (-0.99) | 100 | 99.12 | 100 | 100 | 100 | |
| article-two-column ‡ | 98.91 (-0.93) | 96.33 (-0.04) | 93.18 (-0.7) | 94.23 (-0.09) | 55.14 (-0.93) | 100 | 100 | 100 | 100 | 100 | 1 |
| content-sized-cells | 94.74 (-5.26) | 100 | 90.38 (-5.34) | 100 | 94.74 (-5.26) | 100 | 100 | 100 | 100 | 100 | 1 |
| equations ‡ | 60.76† | 68.42† | 54 (+15.33)† | 100 (+6.67) | 47.22† | 100 | 78.83† | 100 | 100 | 100 | 1 |
| fh-joanneum-iit-thesis ‡ | 98.68 | 98.34 (-0.05) | 98.77 (-0.01) | 96.35 | 19.62 | 99.19 | 77.16 | 99.9 | 100 | 100 | 1 |
| inline-box-gaps | 100 | 100 | – | 95.79 | 84.38 | – | 71.32 (-0.07) | 100 | 100 | 100 | 1 |
| quick-minutes | 99.53 | 98.05 | 97.28 (-0.04) | 99.01 | 84.67 | 83.34 | 92.97 | 99.35 | 100 | 100 | 1 |

‡ fonts substituted in the renderer (22 cases): widths and breaks there may differ for that reason, not the export.
- article-two-column: substituted NewCMMath
- auto-columns: substituted TeXGyreTermes
- bloated-neurips: substituted NewCMMath, TeXGyreTermes
- bookly: substituted LibertinusSerif, NewCMMath
- charged-ieee: substituted NewCMMath, TeXGyreTermes
- classic-jmlr: substituted NewCMMath
- clean-dhbw: substituted LibertinusSerif, NewCMMath
- clean-math-thesis: substituted NewCMMath
- elsearticle: substituted STIXTwoMath
- equations: substituted NewCMMath
- fh-joanneum-iit-thesis: substituted NewCMMath
- fine-lncs: substituted NewCMMath
- graceful-genetics: substituted NewCMMath, TeXGyreHeros
- ledger-rail: substituted PlayfairDisplay
- minimal-cv: substituted LibertinusSerif
- qm-numbered-letter: substituted Roboto
- qm-sample-memo: substituted TeXGyreTermes
- rubber-article: substituted NewCMMath
- sepia-memo: substituted LibertinusSerif, NewCMMath
- smooth-tmlr: substituted NewCMMath
- tonguetoquill-usaf-memo: substituted TeXGyreTermes
- unequivocal-ams: substituted NewCMMath

† limited by this renderer (see `renderer_limited` in corpus.toml); not gated.

**Regressions**
- content-sized-cells: content 100.0 -> 94.74
- content-sized-cells: spacing 95.72 -> 90.38
- content-sized-cells: strict 100.0 -> 94.74
