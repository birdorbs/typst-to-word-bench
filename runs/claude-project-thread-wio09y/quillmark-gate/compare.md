| case | content | placement | spacing | breaks | strict | structure | shapes | paint | follow | gaps | pages |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **median** | 99.67 (-0.19) | 100 | 99.32 | 99.5 (+0.26) | 94.81 (-1.87) | 100 | 99.12 | 100 | 100 | 100 | |
| article-two-column ‡ | 98.91 (-0.93) | 96.33 (-0.04) | 93.18 (-0.7) | 94.23 (-0.09) | 55.14 (-0.93) | 100 | 100 | 100 | 100 | 100 | 1 |
| athena-tu-darmstadt-thesis | 96.38 | 95.7 (+0.05) | 100 | 100 (+1.12) | 47.42 | 87.5 | 96.59 | 89.88 | 100 | 100 | 1.125 |
| bookly ‡ | 99.23 | 99.87 | 97.18 | 92.62 | 42.96 (+0.02) | 86.29 | 96.06 | 99.62 (+0.02) | 100 | 100 | 1.026 |
| clean-dhbw ‡ | 99 (+0.17) | 98.93 | 96.48 (+0.03) | 87.45 (+0.2) | 7.17 (+0.08) | 97.27 | 88.01 | 99.75 | 100 | 100 | 0.923 |
| content-sized-cells | 94.74 (-5.26) | 100 | 90.38 (-5.34) | 100 | 94.74 (-5.26) | 100 | 100 | 100 | 100 | 100 | 1 |
| dashing-dept-news | 99.42 | 95.39 (-1.79) | 96.43 (+2.09) | 88.17 (-4.41) | 60.57 (+13.43) | 100 | 63.6 (+0.01) | 87.74 (-1.55) | 100 | 100 | 1 |
| elsearticle ‡ | 96.31 (-1.2) | 99.66 | 98.68 (-0.02) | 92.01 (-0.1) | 56.7 (-1.19) | 81.82 | 99.17 | 99.96 | 100 | 100 | 1 |
| equations ‡ | 60.76† | 68.42† | 54 (+15.33)† | 100 (+6.67) | 47.22† | 100 | 78.83† | 100 | 100 | 100 | 1 |
| fh-joanneum-iit-thesis ‡ | 98.68 | 98.37 (-0.02) | 98.78 | 96.4 (+0.05) | 19.62 | 99.19 | 77.16 | 99.9 | 100 | 100 | 1 |
| inline-box-gaps | 100 | 100 | – | 95.79 | 84.38 | – | 71.32 (-0.07) | 100 | 100 | 100 | 1 |
| ledger-rail | 94.42 (-2.85) | 99.74 (-0.01) | 81.33 (+0.7) | 99.13 (-0.02) | 92.14 (-5) | 100 | 99.01 | 85.83 (-2.62) | – | 100 | 1 |
| pro-letter ‡ | 100 | 100 | 96.73 | 100 | 100 | 100 | 90.34 (+0.49) | 100 | 100 | 100 | 1 |
| quick-minutes | 0 (-99.53) | 0 (-98.05) | 0 (-97.32) | 0 (-99.01) | 0 (-84.67) | 0 (-83.34) | 0 (-92.97) | 0 (-99.35) | – | – | – |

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
- minimal-cv: substituted LibertinusSerif
- pro-letter: synthesized LibertinusSerif Bold (stroked)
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
- dashing-dept-news: breaks 92.58 -> 88.17
- ledger-rail: content 97.27 -> 94.42
- ledger-rail: strict 97.14 -> 92.14
- ledger-rail: paint 88.45 -> 85.83
- quick-minutes: content 99.53 -> 0.0
- quick-minutes: placement 98.05 -> 0.0
- quick-minutes: spacing 97.32 -> 0.0
- quick-minutes: breaks 99.01 -> 0.0
- quick-minutes: strict 84.67 -> 0.0
- quick-minutes: structure 83.34 -> 0.0
- quick-minutes: shapes 92.97 -> 0.0
- quick-minutes: paint 99.35 -> 0.0
- quick-minutes: stopped converting (soffice exited 1: Warning: failed to launch javaldx - java may not function correctly
terminate called after throwing an instance of 'com::sun::star::lang::WrappedTargetRuntimeException'
Unspecified Application Error)
