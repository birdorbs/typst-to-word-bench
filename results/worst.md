# Worst templates

Ranked by the lowest layer under Word 16.115.3 (16.115.26112915) (metrics v18, Quillmark ae26c90), then mean, over 53 cases. Layers below 80 are listed.
The Word integration column is the same case under Word 16.115.3 (16.115.26112915) (metrics v18, Quillmark 8fe4861).
The LibreOffice baseline column is the same case under LibreOffice 24.2.7.2 420(Build:2) (metrics v18, Quillmark ae26c90).
The integration (LibreOffice) column is the same case under LibreOffice 24.2.7.2 420(Build:2) (metrics v17, Quillmark 8fe4861).

| # | Template | Weak layers | Likely cause | Issues | Quillmark warnings | Word integration | LibreOffice baseline | integration (LibreOffice) |
|---|---|---|---|---|---|---|---|---|
| 1 | margin-grid-heading (probe) | failed | failed at render: Word's PDF export rejected the document (AppleScript -1708; the file opens, but Save As PDF fails): 66:158: execution error: Microsoft Word got an error: docume | #2656 | — | — | strict 23, structure 25 | — |
| 2 | quick-minutes (tuning) | failed | failed at render: Word's PDF export rejected the document (AppleScript -1708; the file opens, but Save As PDF fails): 66:158: execution error: Microsoft Word got an error: docume | #2656 | rasterized, link_internal, unstructured_text | structure 52, strict 77 | shapes 3, strict 17, structure 18, content 58, spacing 66 | structure 52 |
| 3 | fireside (tuning) | shapes 0, paint 0, strict 27 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 26pt, p90 32pt); drawings: p1 vector #f4f1eb 595×842 at (0, 0); fills lost (840 painted cells in Typst, 0 in Word) | #2653 | spacing_dropped | strict 27 | shapes 0, paint 0, strict 25, spacing 60 | strict 25, spacing 60 |
| 4 | sepia-memo (tuning) | paint 0, shapes 20, strict 42 | FONTS: substituted NewCMMath; synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 65pt, p90 85pt); structure lost: links 50%; drawings: p2 vector #f4ebdd 595×842 at (0, 0); p2 vector #ffffff 595×842 at (0, 0) (+13); fills lost (2520 painted cells in Typst, 66 in Word) | #2658 | probes_disabled, margins_assumed, rasterized, link_internal | strict 42, shapes 44 | paint 0, strict 40, shapes 50, spacing 60 | strict 40, shapes 50, spacing 60 |
| 5 | paragraphs-in-cell (probe) | shapes 0, paint 0 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); drawings: p1 vector #fbf4e6 612×792 at (0, 0); fills lost (825 painted cells in Typst, 0 in Word) | #2653 | — | — | shapes 0, paint 0, spacing 43 | spacing 29 |
| 6 | page-tint (probe) | shapes 0, paint 0 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); drawings: p1 vector #f3ead7 612×792 at (0, 0); fills lost (825 painted cells in Typst, 0 in Word) | #2658, #2653 | — | — | shapes 0, paint 0, spacing 67 | spacing 67 |
| 7 | repeat-leaders (probe) | shapes 0 | drawings: p1 vector #000000 113×0 at (108, 79) | — | — | — | shapes 0 | — |
| 8 | rule-under-heading (probe) | shapes 0 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); drawings: p1 vector #000000 244×2 at (53, 89); p1 vector #000000 244×2 at (53, 159) (+1) | #2678 | — | — | shapes 0, spacing 64 | spacing 64 |
| 9 | page-anchored-shapes (probe) | follow 0 | drawings stay put when text above them grows (2 drawings) | #2610 | — | — | follow 0, spacing 75 | spacing 75 |
| 10 | minimal-cv (tuning) | strict 2, shapes 79 | FONTS: substituted NewCM10; synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); pages 1 → 5; text reflows (drift median 1562pt, p90 2185pt); drawings: p1 vector #99b9d6 188×2 at (366, 567); p1 vector #99b9d6 188×2 at (366, 708) (+12) | — | rasterized | strict 2, shapes 80 | strict 17, spacing 62, shapes 74 | strict 17, spacing 62, shapes 75 |
| 11 | fine-lncs (tuning) | shapes 2, strict 16, structure 76 | FONTS: substituted NewCMMath; synthesized NewCM10 Italic, NewCM10 Bold (stroked) (layout layers likely affected); text reflows (drift median 79pt, p90 384pt); structure lost: list_items 0%, links 55%; drawings: p2 vector #ffffff 333×127 at (151, 226); p2 vector #231f20 333×116 at (151, 238) (+11) | #2675 | rasterized, unstructured_text | strict 16, structure 76 | shapes 2, strict 11, structure 76 | strict 11, structure 76 |
| 12 | check-six (tuning) | strict 3, shapes 61, content 77, spacing 79 | FONTS: synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); words lost 20%, extra 25%; text reflows (drift median 51pt, p90 590pt); drawings: 4 vectors p1 527×1 at (34, 76) rasterized as one picture; p1 vector #fff2a8 254×11 at (34, 611) resized to 261×15 (+8) | #2678 | rasterized, page_number_frozen | — | strict 3, spacing 49, shapes 62 | spacing 52, strict 65 |
| 13 | bloated-neurips (tuning) | strict 7, shapes 41 | FONTS: substituted NewCMMath, TeXGyreTermes (layout layers likely affected); pages 13 → 22; text reflows (drift median 1585pt, p90 1586pt); drawings: p1 vector #000000 404×8 at (104, 77) | — | unstructured_text | strict 7, shapes 41 | strict 7 | strict 7 |
| 14 | modern-cv (tuning) | strict 9, follow 25, structure 62 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 67pt, p90 98pt); structure lost: headings 0%; drawings stay put when text above them grows (4 drawings) | #2644 | ink_dropped | strict 11, spacing 78 | strict 12, follow 25, spacing 50, structure 62 | strict 16, spacing 52 |
| 15 | definitely-not-isec-thesis (tuning) | structure 9, strict 15, shapes 69 | FONTS: synthesized NewCM10 Bold (stroked) (layout layers likely affected); pages 18 → 21; text reflows (drift median 801pt, p90 2482pt); structure lost: headings 19%, links 0%; drawings: 2 vectors p1 91×31 at (252, 50) rasterized as one picture | — | rasterized, font_not_embedded | strict 15, shapes 69, structure 78 | structure 9, strict 15, shapes 69 | strict 15, shapes 69, structure 78 |
| 16 | pro-letter (tuning) | follow 10 | FONTS: synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); drawings stay put when text above them grows (10 drawings) | #2677 | spacing_dropped | — | follow 10, spacing 69 | spacing 74 |
| 17 | chapter-heading (probe) | structure 12 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); structure lost: headings 25%, links 0% | #2642 | — | — | structure 12, spacing 65 | spacing 65 |
| 18 | brilliant-cv (tuning) | strict 21, gaps 75 | FONTS: synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 80pt, p90 178pt); inline gaps break on edit (ragged lines 8 → 9; verify by eye, the ragged count is coarse) | — | rasterized, link_internal | gaps 25, strict 25 | gaps 0, strict 42, spacing 68, follow 79 | spacing 65, gaps 75 |
| 19 | card-in-grid (probe) | shapes 23 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); drawings: p1 vector #ebebeb 235×66 at (57, 57); p1 vector #000000 2×69 at (56, 145) (+3) | #2655 | — | shapes 23 | spacing 50 | spacing 60 |
| 20 | ledger-rail (tuning) | shapes 24, strict 43, content 76 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); pages 1 → 2; 34% of Word's words are extra (repeated or shown twice); text reflows (drift median 32pt, p90 848pt); drawings: p1 vector #f4f5f7 595×842 at (0, 0); p1 vector #b8892b 1×17 at (530, 102) (+5) | #2655 | rasterized | strict 68 | strict 15, shapes 21, content 63, follow 75 | strict 35, content 73 |
| 21 | inline-box-gaps (probe) | gaps 25, strict 27 | text reflows (drift median 4pt, p90 19pt); inline gaps break on edit (ragged lines 6 → 9; verify by eye, the ragged count is coarse) | #2710 | — | — | gaps 0, shapes 65, spacing 75 | shapes 65 |
| 22 | qm-roster-form (tuning) | gaps 25 | inline gaps break on edit (ragged lines 2 → 5; verify by eye, the ragged count is coarse) | — | — | gaps 25 | gaps 25 | gaps 25 |
| 23 | bubble (tuning) | shapes 28, follow 33 | FONTS: synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); structure lost: list_items 50%; drawings: p1 vector #f4a4a2 300×300 at (406, 681) rasterized; p1 vector #e94845 300×300 at (-88, -125) rasterized (+2); drawings stay put when text above them grows (3 drawings) | #2710 | list_marker_replaced, rasterized, spacing_dropped | follow 33 | shapes 28, follow 33, spacing 66 | follow 33, shapes 49, spacing 65 |
| 24 | basic-report (tuning) | strict 29 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 21pt, p90 37pt) | — | — | strict 29 | strict 32, spacing 52 | strict 32, spacing 52 |
| 25 | elsearticle (tuning) | shapes 30, strict 36, structure 64 | FONTS: substituted NewCMMath; synthesized NewCM10 Italic, NewCM10 Bold (stroked) (layout layers likely affected); text reflows (drift median 25pt, p90 142pt); structure lost: list_items 0%, equations 27%; drawings: p5 vector #1cc6b5 72×72 at (264, 150); p5 vector #ffffff 72×72 at (267, 145) (+16) | — | rasterized | strict 36, structure 64 | shapes 20, strict 27, structure 64 | strict 35, structure 64 |
| 26 | yagenda (tuning) | strict 36 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); pages 3 → 4; text reflows (drift median 37pt, p90 598pt) | #2657 | — | strict 80 | strict 38, spacing 74 | spacing 75, strict 78 |
| 27 | runin-heading (probe) | strict 42 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 28pt, p90 56pt) | #2675 | — | — | spacing 25, strict 69 | spacing 50, strict 70 |
| 28 | inline-gap-tabs (probe) | shapes 42, gaps 75 | drawings: p1 vector #e6e6e6 9×11 at (237, 69) resized to 5×14; inline gaps break on edit (ragged lines 0 → 1; verify by eye, the ragged count is coarse) | #2710 | — | shapes 42 | shapes 56, gaps 75 | shapes 56 |
| 29 | dashing-dept-news (tuning) | strict 50 | FONTS: synthesized LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 26pt, p90 52pt) | — | rasterized, spacing_dropped | strict 50 | strict 48, spacing 57 | strict 48, spacing 55 |
| 30 | article-two-column (probe) | follow 50, strict 55, shapes 71 | FONTS: substituted NewCMMath; synthesized LibertinusSerif Italic, LibertinusSerif Bold (stroked) (layout layers likely affected); text reflows (drift median 1pt, p90 44pt); structure lost: list_items 75%, links 60%; drawings: p1 vector #000000 2×72 at (105, 531); p1 vector #000000 2×72 at (147, 531) (+2); drawings stay put when text above them grows (2 drawings) | #2731 | — | follow 50, strict 55, shapes 71 | strict 55, spacing 55 | strict 55, spacing 55 |

## Lowest per layer

| Layer | Lowest three | Word integration | LibreOffice baseline | integration (LibreOffice) |
|---|---|---|---|---|
| content | equations 67, ledger-rail 76, check-six 77 | equations 67, quick-minutes 86, definitely-not-isec-thesis 87 | quick-minutes 58, ledger-rail 63, equations 68 | equations 61, ledger-rail 73, minimal-cv 86 |
| placement | yagenda 85, equations 94, brilliant-cv 97 | yagenda 85, brilliant-cv 97, quick-minutes 98 | equations 68, yagenda 95, article-two-column 96 | equations 68, yagenda 95, article-two-column 96 |
| spacing | right-column-dates 78, check-six 79, equations 80 | right-column-dates 78, modern-cv 78, equations 80 | runin-heading 25, equations 33, paragraphs-in-cell 43 | paragraphs-in-cell 29, imprecv 49, equations 50 |
| breaks | inline-box-gaps 85, article-two-column 85, basic-report 88 | article-two-column 85, basic-report 88, charged-ieee 89 | basic-report 88, elsearticle 89, article-two-column 91 | basic-report 88, elsearticle 89, article-two-column 91 |
| strict | minimal-cv 2, check-six 3, bloated-neurips 7 | minimal-cv 2, bloated-neurips 7, modern-cv 11 | check-six 3, clean-dhbw 5, bloated-neurips 7 | clean-dhbw 5, bloated-neurips 7, fine-lncs 11 |
| structure | definitely-not-isec-thesis 9, chapter-heading 12, modern-cv 62 | quick-minutes 52, elsearticle 64, clean-math-thesis 75 | definitely-not-isec-thesis 9, chapter-heading 12, quick-minutes 18 | quick-minutes 52, elsearticle 64, clean-math-thesis 75 |
| shapes | fireside 0, page-tint 0, paragraphs-in-cell 0 | card-in-grid 23, clean-dhbw 34, bloated-neurips 41 | fireside 0, page-tint 0, paragraphs-in-cell 0 | clean-dhbw 34, bubble 49, sepia-memo 50 |
| paint | fireside 0, page-tint 0, paragraphs-in-cell 0 | ledger-rail 86, dashing-dept-news 95, quick-minutes 99 | fireside 0, page-tint 0, paragraphs-in-cell 0 | ledger-rail 86, dashing-dept-news 93, ttuile 98 |
| follow | page-anchored-shapes 0, pro-letter 10, modern-cv 25 | bubble 33, article-two-column 50, graceful-genetics 67 | page-anchored-shapes 0, pro-letter 10, modern-cv 25 | bubble 33, graceful-genetics 67, rubber-article 75 |
| gaps | inline-box-gaps 25, qm-roster-form 25, brilliant-cv 75 | brilliant-cv 25, qm-roster-form 25, clean-dhbw 98 | brilliant-cv 0, charged-ieee 0, inline-box-gaps 0 | charged-ieee 0, qm-roster-form 25, brilliant-cv 75 |

## Largest moves, Word integration against the ranked run

| Template | Layer | From | To |
|---|---|---|---|
| fireside | shapes | 0 | 100 |
| fireside | paint | 0 | 100 |
| page-anchored-shapes | follow | 0 | 100 |
| page-tint | shapes | 0 | 100 |
| page-tint | paint | 0 | 100 |
| paragraphs-in-cell | shapes | 0 | 100 |
| paragraphs-in-cell | paint | 0 | 100 |
| repeat-leaders | shapes | 0 | 100 |
| rule-under-heading | shapes | 0 | 100 |
| sepia-memo | paint | 0 | 100 |
| fine-lncs | shapes | 2 | 99 |
| check-six | strict | 3 | 96 |
| pro-letter | follow | 10 | 100 |
| chapter-heading | structure | 12 | 88 |
| inline-box-gaps | gaps | 25 | 100 |
| modern-cv | follow | 25 | 100 |
| inline-box-gaps | strict | 27 | 100 |
| bubble | shapes | 28 | 100 |
| definitely-not-isec-thesis | structure | 9 | 78 |
| ledger-rail | shapes | 24 | 90 |

## Largest moves, LibreOffice baseline against the ranked run

| Template | Layer | From | To |
|---|---|---|---|
| charged-ieee | gaps | 100 | 0 |
| card-in-grid | shapes | 23 | 100 |
| brilliant-cv | gaps | 75 | 0 |
| inline-box-gaps | strict | 27 | 96 |
| runin-heading | spacing | 86 | 25 |
| bloated-neurips | shapes | 41 | 99 |
| paragraphs-in-cell | spacing | 100 | 43 |
| imprecv | spacing | 100 | 49 |
| article-two-column | follow | 50 | 100 |
| clean-dhbw | strict | 54 | 5 |
| equations | spacing | 80 | 33 |
| appreciated-letter | spacing | 100 | 56 |
| basic-report | spacing | 95 | 52 |
| graceful-genetics | spacing | 100 | 60 |
| article-two-column | spacing | 95 | 55 |
| dashing-dept-news | spacing | 94 | 57 |
| sepia-memo | spacing | 97 | 60 |
| charged-ieee | strict | 61 | 26 |
| unequivocal-ams | strict | 96 | 62 |
| clean-math-thesis | spacing | 96 | 62 |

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
| fine-lncs | shapes | 2 | 100 |
| quick-minutes | shapes | 3 | 100 |
| pro-letter | follow | 10 | 100 |
| elsearticle | shapes | 20 | 99 |
| margin-grid-heading | strict | 23 | 100 |
| brilliant-cv | gaps | 0 | 75 |
| chapter-heading | structure | 12 | 88 |
| margin-grid-heading | structure | 25 | 100 |
| modern-cv | follow | 25 | 100 |
