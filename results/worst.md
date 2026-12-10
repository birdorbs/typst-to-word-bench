# Worst templates

Ranked by the lowest layer under Word 16.115.3 (16.115.26112915) (metrics v38, Quillmark ae26c90), then mean, over 60 cases. Layers below 80 are listed.
The Word integration column is the same case under Word 16.115.3 (16.115.26112915) (metrics v38, Quillmark 144405b).
The LibreOffice baseline column is the same case under LibreOffice 24.2.7.2 420(Build:2) (metrics v39, Quillmark ae26c90).
The integration (LibreOffice) column is the same case under LibreOffice 24.2.7.2 420(Build:2) (metrics v37, Quillmark e122a2c).

| # | Template | Weak layers | Likely cause | Issues | Quillmark warnings | Word integration | LibreOffice baseline | integration (LibreOffice) |
|---|---|---|---|---|---|---|---|---|
| 1 | margin-grid-heading (probe) | failed | failed at render: Word's PDF export rejected the document (AppleScript -1708; the file opens, but Save As PDF fails): 66:158: execution error: Microsoft Word got an error: docume | #2656 | — | — | strict 23, structure 25 | — |
| 2 | quick-minutes (tuning) | failed | failed at render: Word's PDF export rejected the document (AppleScript -1708; the file opens, but Save As PDF fails): 66:158: execution error: Microsoft Word got an error: docume | #2656 | rasterized, link_internal, unstructured_text | — | shapes 14, strict 17, structure 50, content 58 | — |
| 3 | fireside (tuning) | shapes 0, paint 0, strict 27 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 26pt, p90 32pt); drawings: p1 vector #f4f1eb 595×842 at (0, 0); fills lost (840 painted cells in Typst, 0 in Word) | #2653 | spacing_dropped | strict 27 | shapes 0, paint 0, strict 27 | strict 25, spacing 59 |
| 4 | sepia-memo (tuning) | paint 0, strict 42, shapes 44 | FONTS: substituted NewCMMath; synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 65pt, p90 85pt); structure lost: links 50%; drawings: p1 vector #231f1a 199×0 at (183, 137); p3 vector #231f1a 7×1 at (245, 85) (+7); fills lost (2520 painted cells in Typst, 66 in Word) | #2658 | probes_disabled, margins_assumed, rasterized, link_internal | strict 42, shapes 73 | paint 0, strict 37, shapes 52 | strict 42, spacing 62, shapes 73 |
| 5 | paragraphs-in-cell (probe) | shapes 0, paint 0 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); drawings: p1 vector #fbf4e6 612×792 at (0, 0); fills lost (825 painted cells in Typst, 0 in Word) | #2653 | — | — | shapes 0, paint 0 | spacing 67 |
| 6 | page-tint (probe) | shapes 0, paint 0 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); drawings: p1 vector #f3ead7 612×792 at (0, 0); fills lost (825 painted cells in Typst, 0 in Word) | #2658, #2653 | — | — | shapes 0, paint 0 | spacing 60 |
| 7 | inline-box-gaps (probe) | gaps 0, strict 27 | text reflows (drift median 4pt, p90 19pt); inline gaps break on edit (ragged lines 6 → 9; verify by eye, the ragged count is coarse) | #2710 | — | — | gaps 0, shapes 71 | shapes 71 |
| 8 | repeat-leaders (probe) | shapes 0 | drawings: p1 vector #000000 113×0 at (108, 79) | — | — | — | shapes 0 | — |
| 9 | page-anchored-shapes (probe) | follow 0 | drawings stay put when text above them grows (2 drawings) | #2610 | — | — | follow 0 | — |
| 10 | rule-under-heading (probe) | shapes 0 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); drawings: p1 vector #000000 243×1 at (54, 89); p1 vector #000000 243×1 at (54, 160) (+1) | #2678 | — | — | shapes 0 | spacing 70 |
| 11 | minimal-cv (tuning) | strict 2, shapes 70 | FONTS: substituted NewCM10; synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); pages 1 → 5; text reflows (drift median 1562pt, p90 2185pt); drawings: p1 vector #99b9d6 4×4 at (66, 193); p1 vector #99b9d6 4×4 at (66, 294) (+11) | — | rasterized | strict 2 | strict 20, shapes 76 | strict 17, spacing 60 |
| 12 | check-six (tuning) | strict 3, shapes 72, content 77 | FONTS: synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); words lost 20%, extra 25%; text reflows (drift median 51pt, p90 590pt); drawings: p1 vector #1b3a6b 527×1 at (34, 67) rasterized; p1 vector #1b3a6b 254×1 at (34, 758) rasterized (+8) | #2678 | rasterized, page_number_frozen | — | strict 3, shapes 71 | spacing 53, strict 65 |
| 13 | bloated-neurips (tuning) | strict 7 | FONTS: substituted NewCMMath, TeXGyreTermes (layout layers likely affected); pages 13 → 22; text reflows (drift median 1585pt, p90 1586pt) | — | unstructured_text | strict 7 | strict 7 | strict 7 |
| 14 | modern-cv (tuning) | strict 9, follow 25 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 67pt, p90 98pt); drawings stay put when text above them grows (4 drawings) | #2644 | ink_dropped | — | strict 9, follow 25 | spacing 58 |
| 15 | pro-letter (tuning) | follow 10, shapes 75 | FONTS: synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); drawings: p1 vector #000000 47×1 at (166, 582); p1 vector #000000 216×0 at (72, 511) stroked 1 pt, not 0.5 pt (+8); drawings stay put when text above them grows (10 drawings) | #2677 | spacing_dropped | — | follow 10, shapes 74 | — |
| 16 | chapter-heading (probe) | structure 12 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); structure lost: headings 25%, links 0% | #2642 | — | — | structure 12 | spacing 73 |
| 17 | definitely-not-isec-thesis (tuning) | strict 15, structure 31, shapes 68 | FONTS: synthesized NewCM10 Bold (stroked) (layout layers likely affected); pages 18 → 21; text reflows (drift median 801pt, p90 2482pt); structure lost: headings 62%, links 0%; drawings: 2 vectors p1 91×31 at (252, 50) rasterized as one picture | — | rasterized, font_not_embedded | strict 15 | strict 15, structure 31, shapes 68 | strict 15 |
| 18 | fine-lncs (tuning) | strict 16, shapes 22 | FONTS: substituted NewCMMath; synthesized NewCM10 Italic, NewCM10 Bold (stroked) (layout layers likely affected); text reflows (drift median 79pt, p90 384pt); drawings: p1 vector #000000 58×0 at (134, 653); p2 vector #000000 58×0 at (134, 642) (+11) | #2675 | rasterized, unstructured_text | strict 16 | strict 11, shapes 23 | strict 11 |
| 19 | brilliant-cv (tuning) | strict 21, shapes 72, gaps 75 | FONTS: synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 80pt, p90 178pt); drawings: p1 vector #ededee 57×10 at (40, 796); p1 vector #000000 439×1 at (117, 152) stroked 1.8 pt, not 0.9 pt (+11); inline gaps break on edit (ragged lines 7 → 9; verify by eye, the ragged count is coarse) | — | rasterized, link_internal | strict 25 | strict 37, gaps 50, shapes 75, follow 79 | spacing 67 |
| 20 | tiled-background (probe) | strict 24, paint 32, shapes 38 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 7pt, p90 16pt); drawings: p1 vector #d0c8bc 595×842 at (0, 0) rasterized; p1 vector #f4ebdc 595×842 at (0, 0) rasterized; fills lost (840 painted cells in Typst, 641 in Word) | — | probes_disabled, margins_assumed, rasterized | strict 24, paint 34, shapes 75 | strict 23, shapes 50 | shapes 50, strict 50, spacing 59 |
| 21 | basic-report (tuning) | strict 29 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 21pt, p90 37pt) | — | — | strict 29 | strict 32 | strict 32, spacing 55 |
| 22 | rounded-pills (probe) | strict 32, shapes 69 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 165pt, p90 185pt); drawings: p1 vector #fff6e6 467×103 at (64, 140) with square corners; p1 vector #1565c0 55×1 at (224, 64) with square corners (+5) | — | rasterized | shapes 76 | strict 32, shapes 66 | spacing 56, follow 67 |
| 23 | yagenda (tuning) | strict 36 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); pages 3 → 4; text reflows (drift median 37pt, p90 598pt) | #2657 | — | — | strict 35 | spacing 69 |
| 24 | elsearticle (tuning) | strict 36, shapes 44 | FONTS: substituted NewCMMath; synthesized NewCM10 Italic, NewCM10 Bold (stroked) (layout layers likely affected); text reflows (drift median 25pt, p90 142pt); structure lost: equations 27%; drawings: p5 vector #1cc6b5 70×70 at (165, 345); p5 vector #1cc6b5 42×25 at (224, 361) (+15) | — | rasterized | strict 28 | strict 27, shapes 52 | strict 46 |
| 25 | bubble (tuning) | shapes 39 | FONTS: synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); structure lost: list_items 50%; drawings: p2 vector #fdedec 62×11 at (255, 182) resized to 57×16; p1 vector #f6b6b5 150×150 at (26, 71) rasterized (+2) | #2710 | list_marker_replaced, rasterized, spacing_dropped | — | shapes 43 | shapes 62, spacing 74 |

## Lowest per layer

| Layer | Lowest three | Word integration | LibreOffice baseline | integration (LibreOffice) |
|---|---|---|---|---|
| content | equations 67, ledger-rail 77, check-six 77 | equations 67, definitely-not-isec-thesis 88, minimal-cv 91 | quick-minutes 58, ledger-rail 63, equations 68 | equations 61, definitely-not-isec-thesis 88, minimal-cv 91 |
| placement | yagenda 85, equations 94, brilliant-cv 97 | yagenda 95, brilliant-cv 97, quick-minutes 98 | equations 68, yagenda 95, article-two-column 96 | equations 68, yagenda 95, article-two-column 96 |
| spacing | translucent-rounded-box 83, modern-cv 86, card-in-grid 88 | brilliant-cv 86, ledger-rail 87, fireside 88 | equations 39, inline-box-gaps 81, card-in-grid 83 | gradient-sidebar 44, runin-heading 44, translucent-rounded-box 45 |
| breaks | inline-box-gaps 85, article-two-column 85, basic-report 88 | article-two-column 85, basic-report 88, tiled-background 89 | basic-report 88, tiled-background 88, elsearticle 89 | basic-report 88, elsearticle 89, article-two-column 91 |
| strict | minimal-cv 2, check-six 3, bloated-neurips 7 | minimal-cv 2, bloated-neurips 7, definitely-not-isec-thesis 15 | check-six 3, clean-dhbw 6, bloated-neurips 7 | clean-dhbw 5, bloated-neurips 7, fine-lncs 11 |
| structure | chapter-heading 12, definitely-not-isec-thesis 31, ttuile 72 | elsearticle 82, quick-minutes 83, sepia-memo 88 | chapter-heading 12, margin-grid-heading 25, definitely-not-isec-thesis 31 | elsearticle 82, quick-minutes 83, ttuile 90 |
| shapes | fireside 0, page-tint 0, paragraphs-in-cell 0 | inline-gap-tabs 42, sepia-memo 73, tiled-background 75 | fireside 0, page-tint 0, paragraphs-in-cell 0 | tiled-background 50, inline-gap-tabs 56, bubble 62 |
| paint | fireside 0, page-tint 0, paragraphs-in-cell 0 | tiled-background 34, ledger-rail 85, dashing-dept-news 95 | fireside 0, page-tint 0, paragraphs-in-cell 0 | ledger-rail 88, dashing-dept-news 93, half-point-column 97 |
| follow | page-anchored-shapes 0, pro-letter 10, modern-cv 25 | check-six 91, article-two-column 100, auto-columns 100 | page-anchored-shapes 0, pro-letter 10, modern-cv 25 | rounded-pills 67, tonguetoquill-usaf-memo 89, article-two-column 100 |
| gaps | inline-box-gaps 0, brilliant-cv 75, inline-gap-tabs 75 | appreciated-letter 100, article-two-column 100, auto-columns 100 | inline-box-gaps 0, brilliant-cv 50, inline-gap-tabs 75 | appreciated-letter 100, article-two-column 100, auto-columns 100 |

## Largest moves, Word integration against the ranked run

| Template | Layer | From | To |
|---|---|---|---|
| fireside | shapes | 0 | 100 |
| fireside | paint | 0 | 100 |
| inline-box-gaps | gaps | 0 | 100 |
| page-anchored-shapes | follow | 0 | 100 |
| page-tint | shapes | 0 | 100 |
| page-tint | paint | 0 | 100 |
| paragraphs-in-cell | shapes | 0 | 100 |
| paragraphs-in-cell | paint | 0 | 100 |
| repeat-leaders | shapes | 0 | 100 |
| rule-under-heading | shapes | 0 | 100 |
| sepia-memo | paint | 0 | 100 |
| check-six | strict | 3 | 96 |
| modern-cv | strict | 9 | 99 |
| pro-letter | follow | 10 | 100 |
| chapter-heading | structure | 12 | 100 |
| modern-cv | follow | 25 | 100 |
| fine-lncs | shapes | 22 | 96 |
| inline-box-gaps | strict | 27 | 100 |
| definitely-not-isec-thesis | structure | 31 | 100 |
| rounded-pills | strict | 32 | 100 |

## Largest moves, LibreOffice baseline against the ranked run

| Template | Layer | From | To |
|---|---|---|---|
| inline-box-gaps | strict | 27 | 96 |
| tiled-background | paint | 32 | 100 |
| equations | spacing | 100 | 39 |
| clean-dhbw | strict | 57 | 6 |
| charged-ieee | strict | 61 | 26 |
| unequivocal-ams | strict | 96 | 62 |
| ledger-rail | strict | 43 | 15 |
| runin-heading | strict | 42 | 69 |
| equations | placement | 94 | 68 |
| brilliant-cv | gaps | 75 | 50 |
| dashing-dept-news | shapes | 85 | 62 |
| equations | shapes | 100 | 79 |
| qm-sample-memo | strict | 100 | 79 |
| inline-box-gaps | shapes | 90 | 71 |
| inline-box-gaps | spacing | 100 | 81 |
| minimal-cv | strict | 2 | 20 |
| brilliant-cv | strict | 21 | 37 |
| brilliant-cv | follow | 94 | 79 |
| ledger-rail | content | 77 | 63 |
| inline-gap-tabs | shapes | 42 | 56 |

## Largest moves, integration (LibreOffice) against LibreOffice baseline

| Template | Layer | From | To |
|---|---|---|---|
| fireside | shapes | 0 | 100 |
| fireside | paint | 0 | 100 |
| inline-box-gaps | gaps | 0 | 100 |
| page-anchored-shapes | follow | 0 | 100 |
| page-tint | shapes | 0 | 100 |
| page-tint | paint | 0 | 100 |
| paragraphs-in-cell | shapes | 0 | 100 |
| paragraphs-in-cell | paint | 0 | 100 |
| repeat-leaders | shapes | 0 | 100 |
| rule-under-heading | shapes | 0 | 100 |
| sepia-memo | paint | 0 | 100 |
| pro-letter | follow | 10 | 100 |
| modern-cv | strict | 9 | 98 |
| chapter-heading | structure | 12 | 100 |
| quick-minutes | shapes | 14 | 100 |
| margin-grid-heading | strict | 23 | 100 |
| margin-grid-heading | structure | 25 | 100 |
| modern-cv | follow | 25 | 100 |
| fine-lncs | shapes | 23 | 98 |
| quick-minutes | strict | 17 | 87 |
