# Worst templates

Ranked by the lowest layer under Word 16.115.3 (16.115.26112915) (metrics v40, Quillmark ae26c90), then mean, over 71 cases. Layers below 80 are listed.
The Word integration column is the same case under Word 16.115.3 (16.115.26112915) (metrics v40, Quillmark 74322c4).
The LibreOffice baseline column is the same case under LibreOffice 24.2.7.2 420(Build:2), blank pages kept after odd/even-page breaks (metrics v40, Quillmark ae26c90).
The integration (LibreOffice) column is the same case under LibreOffice 24.2.7.2 420(Build:2), blank pages kept after odd/even-page breaks (metrics v40, Quillmark 40baa39).

| # | Template | Weak layers | Likely cause | Issues | Quillmark warnings | Word integration | LibreOffice baseline | integration (LibreOffice) |
|---|---|---|---|---|---|---|---|---|
| 1 | margin-grid-heading (probe) | failed | failed at render: Word's PDF export rejected the document (AppleScript -1708; the file opens, but Save As PDF fails): 66:158: execution error: Microsoft Word got an error: docume | #2656 | — | — | strict 23, structure 25 | — |
| 2 | quick-minutes (tuning) | failed | failed at render: Word's PDF export rejected the document (AppleScript -1708; the file opens, but Save As PDF fails): 66:158: execution error: Microsoft Word got an error: docume | #2656 | rasterized, link_internal, unstructured_text | — | shapes 14, strict 17, structure 50, content 58 | — |
| 3 | fireside (tuning) | shapes 0, paint 0, strict 27 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 26pt, p90 32pt); drawings: p1 vector #f4f1eb 595×842 at (0, 0); fills lost (840 painted cells in Typst, 0 in Word) | #2653 | spacing_dropped | strict 23 | shapes 0, paint 0, strict 27 | strict 23 |
| 4 | sepia-memo (tuning) | paint 0, strict 42, shapes 44 | FONTS: substituted NewCMMath; synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 65pt, p90 85pt); structure lost: links 50%; drawings: p1 vector #231f1a 199×0 at (183, 137); p3 vector #231f1a 7×1 at (245, 85) (+7); fills lost (2520 painted cells in Typst, 66 in Word) | #2658 | probes_disabled, margins_assumed, rasterized, link_internal | shapes 76 | paint 0, strict 37, shapes 52 | shapes 73 |
| 5 | paragraphs-in-cell (probe) | shapes 0, paint 0 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); drawings: p1 vector #fbf4e6 612×792 at (0, 0); fills lost (825 painted cells in Typst, 0 in Word) | #2653 | — | — | shapes 0, paint 0 | — |
| 6 | page-tint (probe) | shapes 0, paint 0 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); drawings: p1 vector #f3ead7 612×792 at (0, 0); fills lost (825 painted cells in Typst, 0 in Word) | #2658, #2653 | — | — | shapes 0, paint 0 | — |
| 7 | inline-box-gaps (probe) | gaps 0, strict 27 | text reflows (drift median 4pt, p90 19pt); inline gaps break on edit (ragged lines 6 → 9; verify by eye, the ragged count is coarse) | #2710 | — | — | gaps 0, shapes 71 | shapes 71 |
| 8 | repeat-leaders (probe) | shapes 0 | drawings: p1 vector #000000 113×0 at (108, 79) | — | — | — | shapes 0 | — |
| 9 | page-anchored-shapes (probe) | follow 0 | drawings stay put when text above them grows (2 drawings) | #2610 | — | — | follow 0 | — |
| 10 | rule-under-heading (probe) | shapes 0 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); drawings: p1 vector #000000 243×1 at (54, 89); p1 vector #000000 243×1 at (54, 160) (+1) | #2678 | — | — | shapes 0 | — |
| 11 | minimal-cv (tuning) | strict 2, shapes 70 | FONTS: substituted NewCM10; synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); pages 1 → 5; text reflows (drift median 1562pt, p90 2185pt); drawings: p1 vector #99b9d6 4×4 at (66, 193); p1 vector #99b9d6 4×4 at (66, 294) (+11) | — | rasterized | strict 72 | strict 20, shapes 76 | strict 44 |
| 12 | check-six (tuning) | strict 3, shapes 72, content 77 | FONTS: synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); words lost 20%, extra 25%; text reflows (drift median 51pt, p90 590pt); drawings: p1 vector #1b3a6b 527×1 at (34, 67) rasterized; p1 vector #1b3a6b 254×1 at (34, 758) rasterized (+8) | #2678 | rasterized, page_number_frozen | — | strict 3, shapes 71 | strict 71 |
| 13 | orange-book (tuning) | strict 3, shapes 22, structure 68, paint 78 | FONTS: substituted NewCMMath, TeXGyreTermes; synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); pages 31 → 37; text reflows (drift median 5139pt, p90 5315pt); structure lost: headings 32%, links 7%; drawings: p3 picture 595×266 at (0, 0); p3 vector #f36619 513×48 at (82, 185) (+22); fills lost (4468 painted cells in Typst, 3304 in Word) | — | rasterized, link_internal, toc_frozen, font_not_embedded, ink_dropped | strict 3, shapes 20, paint 78 | strict 0, content 7, shapes 11, structure 68 | strict 5, shapes 55 |
| 14 | bloated-neurips (tuning) | strict 7 | FONTS: substituted NewCMMath, TeXGyreTermes (layout layers likely affected); pages 13 → 22; text reflows (drift median 1585pt, p90 1586pt) | — | unstructured_text | strict 53 | strict 7 | strict 52 |
| 15 | modern-cv (tuning) | strict 9, follow 25 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 67pt, p90 98pt); drawings stay put when text above them grows (4 drawings) | #2644 | ink_dropped | — | strict 9, follow 25 | — |
| 16 | pro-letter (tuning) | follow 10, shapes 75 | FONTS: synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); drawings: p1 vector #000000 47×1 at (166, 582); p1 vector #000000 216×0 at (72, 511) stroked 1 pt, not 0.5 pt (+8); drawings stay put when text above them grows (10 drawings) | #2677 | spacing_dropped | — | follow 10, shapes 74 | — |
| 17 | chapter-heading (probe) | structure 12 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); structure lost: headings 25%, links 0% | #2642 | — | — | structure 12 | — |
| 18 | definitely-not-isec-thesis (tuning) | strict 15, structure 31, shapes 68 | FONTS: synthesized NewCM10 Bold (stroked) (layout layers likely affected); pages 18 → 21; text reflows (drift median 801pt, p90 2482pt); structure lost: headings 62%, links 0%; drawings: 2 vectors p1 91×31 at (252, 50) rasterized as one picture | — | rasterized, font_not_embedded | strict 49 | strict 15, structure 31, shapes 68 | strict 41 |
| 19 | fine-lncs (tuning) | strict 16, shapes 22 | FONTS: substituted NewCMMath; synthesized NewCM10 Italic, NewCM10 Bold (stroked) (layout layers likely affected); text reflows (drift median 79pt, p90 384pt); drawings: p1 vector #000000 58×0 at (134, 653); p2 vector #000000 58×0 at (134, 642) (+11) | #2675 | rasterized, unstructured_text | strict 16 | strict 11, shapes 23 | strict 12 |
| 20 | abiding-ifacconf (tuning) | strict 20 | FONTS: substituted NewCMMath; synthesized NewCM10 Italic, NewCM10 Bold (stroked) (layout layers likely affected); text reflows (drift median 92pt, p90 216pt) | — | font_not_embedded | strict 36 | strict 23, gaps 50, follow 56 | strict 23, follow 67 |
| 21 | brilliant-cv (tuning) | strict 21, shapes 72, gaps 75 | FONTS: synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 80pt, p90 178pt); drawings: p1 vector #ededee 57×10 at (40, 796); p1 vector #000000 439×1 at (117, 152) stroked 1.8 pt, not 0.9 pt (+11); inline gaps break on edit (ragged lines 7 → 9; verify by eye, the ragged count is coarse) | — | rasterized, link_internal | strict 59 | strict 37, gaps 50, shapes 75, follow 79 | — |
| 22 | tiled-background (probe) | strict 24, paint 32, shapes 38 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 7pt, p90 16pt); drawings: p1 vector #d0c8bc 595×842 at (0, 0) rasterized; p1 vector #f4ebdc 595×842 at (0, 0) rasterized; fills lost (840 painted cells in Typst, 641 in Word) | — | probes_disabled, margins_assumed, rasterized | paint 34, shapes 75 | strict 23, shapes 50 | shapes 50 |
| 23 | basic-report (tuning) | strict 29 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 21pt, p90 37pt) | — | — | strict 28 | strict 32 | strict 34 |
| 24 | fh-joanneum-iit-thesis (tuning) | strict 32, shapes 66 | FONTS: substituted NewCMMath; synthesized DejaVuSansMono Italic, DejaVuSansMono Bold (stroked), LibertinusSerif Italic, LibertinusSerif Bold (stroked), LibertinusSerif Bold Italic (stroked) (layout layers likely affected); text reflows (drift median 33pt, p90 59pt); structure lost: links 72%; drawings: p1 vector #84bf41 1×6 at (349, 149); p14 vector #1a1918 9×12 at (277, 700) (+19) | — | rasterized, font_not_embedded | strict 37 | strict 28, shapes 59 | strict 19, shapes 79 |
| 25 | rounded-pills (probe) | strict 32, shapes 69 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 165pt, p90 185pt); drawings: p1 vector #fff6e6 467×103 at (64, 140) with square corners; p1 vector #1565c0 55×1 at (224, 64) with square corners (+5) | — | rasterized | shapes 76 | strict 32, shapes 66 | shapes 73 |

## Lowest per layer

| Layer | Lowest three | Word integration | LibreOffice baseline | integration (LibreOffice) |
|---|---|---|---|---|
| content | equations 67, ledger-rail 77, check-six 77 | equations 67, minimal-cv 83, grape-suite 92 | orange-book 7, quick-minutes 58, ledger-rail 63 | equations 61, minimal-cv 89, ledger-rail 89 |
| placement | yagenda 85, equations 94, brilliant-cv 97 | brilliant-cv 97, abiding-ifacconf 97, article-two-column 97 | equations 68, abiding-ifacconf 95, yagenda 95 | equations 68, abiding-ifacconf 95, article-two-column 96 |
| spacing | abiding-ifacconf 82, translucent-rounded-box 83, modern-cv 86 | ledger-rail 86, abiding-ifacconf 87, fireside 88 | equations 39, inline-box-gaps 81, card-in-grid 83 | equations 54, ledger-rail 82, orange-book 83 |
| breaks | inline-box-gaps 85, article-two-column 85, basic-report 88 | basic-report 88, bookly 91, half-point-column 93 | basic-report 88, tiled-background 88, elsearticle 89 | basic-report 88, bookly 91, abiding-ifacconf 91 |
| strict | minimal-cv 2, check-six 3, orange-book 3 | orange-book 3, fine-lncs 16, fireside 23 | orange-book 0, check-six 3, clean-dhbw 6 | clean-dhbw 5, orange-book 5, fine-lncs 12 |
| structure | chapter-heading 12, definitely-not-isec-thesis 31, grape-suite 67 | athena-tu-darmstadt-thesis 70, elsearticle 82, quick-minutes 83 | chapter-heading 12, margin-grid-heading 25, definitely-not-isec-thesis 31 | athena-tu-darmstadt-thesis 70, elsearticle 82, quick-minutes 83 |
| shapes | fireside 0, page-tint 0, paragraphs-in-cell 0 | orange-book 20, inline-gap-tabs 42, tiled-background 75 | fireside 0, page-tint 0, paragraphs-in-cell 0 | tiled-background 50, orange-book 55, inline-gap-tabs 56 |
| paint | fireside 0, page-tint 0, paragraphs-in-cell 0 | tiled-background 34, orange-book 78, athena-tu-darmstadt-thesis 87 | fireside 0, page-tint 0, paragraphs-in-cell 0 | orange-book 82, ledger-rail 91, dashing-dept-news 93 |
| follow | page-anchored-shapes 0, pro-letter 10, modern-cv 25 | check-six 91, abiding-ifacconf 100, article-two-column 100 | page-anchored-shapes 0, pro-letter 10, modern-cv 25 | abiding-ifacconf 67, tonguetoquill-usaf-memo 89, minimal-cv 95 |
| gaps | inline-box-gaps 0, brilliant-cv 75, inline-gap-tabs 75 | grape-suite 100, abiding-ifacconf 100, appreciated-letter 100 | inline-box-gaps 0, brilliant-cv 50, abiding-ifacconf 50 | classic-jmlr 75, grape-suite 100, abiding-ifacconf 100 |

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
| tiled-background | strict | 24 | 100 |
| modern-cv | follow | 25 | 100 |
| fine-lncs | shapes | 22 | 96 |
| inline-box-gaps | strict | 27 | 100 |
| minimal-cv | strict | 2 | 72 |

## Largest moves, LibreOffice baseline against the ranked run

| Template | Layer | From | To |
|---|---|---|---|
| orange-book | content | 96 | 7 |
| inline-box-gaps | strict | 27 | 96 |
| tiled-background | paint | 32 | 100 |
| equations | spacing | 100 | 39 |
| clean-dhbw | strict | 57 | 6 |
| abiding-ifacconf | gaps | 100 | 50 |
| charged-ieee | strict | 61 | 26 |
| unequivocal-ams | strict | 96 | 62 |
| abiding-ifacconf | follow | 88 | 56 |
| ledger-rail | strict | 43 | 15 |
| runin-heading | strict | 42 | 69 |
| equations | placement | 94 | 68 |
| brilliant-cv | gaps | 75 | 50 |
| classic-jmlr | gaps | 100 | 75 |
| dashing-dept-news | shapes | 85 | 62 |
| bookly | strict | 42 | 19 |
| smooth-tmlr | strict | 76 | 54 |
| equations | shapes | 100 | 79 |
| qm-sample-memo | strict | 100 | 79 |
| inline-box-gaps | shapes | 90 | 71 |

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
| orange-book | content | 7 | 95 |
| quick-minutes | shapes | 14 | 93 |
| margin-grid-heading | strict | 23 | 100 |
| tiled-background | strict | 23 | 100 |
| margin-grid-heading | structure | 25 | 100 |
| modern-cv | follow | 25 | 100 |
