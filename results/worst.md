# Worst templates

Word columns are held until Word runs that restart Word per case arrive; the earlier Word runs are session-contaminated (see README, Renderers).

Ranked by the lowest layer under LibreOffice 24.2.7.2 420(Build:2) (metrics v36, Quillmark ae26c90), then mean, over 53 cases. Layers below 80 are listed.
The integration (LibreOffice) column is the same case under LibreOffice 24.2.7.2 420(Build:2) (metrics v35, Quillmark 8028ca2).

| # | Template | Weak layers | Likely cause | Issues | Quillmark warnings | integration (LibreOffice) |
|---|---|---|---|---|---|---|
| 1 | fireside (tuning) | shapes 0, paint 0, strict 25, spacing 59 | text reflows (drift median 26pt, p90 41pt); line spacing differs; drawings: p1 vector #f4f1eb 595×842 at (0, 0); fills lost (840 painted cells in Typst, 0 in Word) | #2653 | spacing_dropped | strict 25, spacing 59 |
| 2 | sepia-memo (tuning) | paint 0, strict 40, shapes 52, spacing 62 | FONTS: substituted NewCMMath (layout layers likely affected); text reflows (drift median 36pt, p90 65pt); structure lost: links 50%; drawings: p1 vector #231f1a 199×0 at (183, 137); p3 vector #231f1a 7×1 at (245, 85) (+4); fills lost (2520 painted cells in Typst, 102 in Word) | #2658 | probes_disabled, margins_assumed, rasterized, link_internal | strict 40, spacing 62, shapes 63 |
| 3 | paragraphs-in-cell (probe) | shapes 0, paint 0, spacing 67 | drawings: p1 vector #fbf4e6 612×792 at (0, 0); fills lost (825 painted cells in Typst, 0 in Word) | #2653 | — | spacing 67 |
| 4 | page-tint (probe) | shapes 0, paint 0, spacing 60 | drawings: p1 vector #f3ead7 612×792 at (0, 0); fills lost (825 painted cells in Typst, 0 in Word) | #2658, #2653 | — | spacing 60 |
| 5 | inline-box-gaps (probe) | gaps 0, shapes 71 | drawings: p1 vector #e6e6e6 54×13 at (280, 83) resized to 49×10; p1 vector #e6e6e6 43×13 at (107, 68) resized to 38×10 (+4); inline gaps break on edit (ragged lines 2 → 10; verify by eye, the ragged count is coarse) | #2710 | — | shapes 71 |
| 6 | repeat-leaders (probe) | shapes 0 | drawings: p1 vector #000000 113×0 at (108, 79) | — | — | — |
| 7 | rule-under-heading (probe) | shapes 0, spacing 70 | drawings: p1 vector #000000 243×1 at (54, 89); p1 vector #000000 243×1 at (54, 160) (+1) | #2678 | — | spacing 70 |
| 8 | page-anchored-shapes (probe) | follow 0 | drawings stay put when text above them grows (2 drawings) | #2610 | — | — |
| 9 | check-six (tuning) | strict 3, spacing 56, shapes 71 | text reflows (drift median 51pt, p90 590pt); line spacing differs; drawings: p1 vector #c0202a 1×24 at (33, 378) resized to 1×29; p1 vector #c0202a 1×24 at (288, 378) resized to 1×29 (+10) | #2678 | rasterized, page_number_frozen | spacing 53, strict 65 |
| 10 | clean-dhbw (tuning) | strict 5, spacing 70 | FONTS: substituted NewCMMath (layout layers likely affected); text reflows (drift median 173pt, p90 189pt); structure lost: links 32% | — | rasterized | strict 5, spacing 70 |
| 11 | bloated-neurips (tuning) | strict 7 | FONTS: substituted NewCMMath, TeXGyreTermes (layout layers likely affected); pages 13 → 22; text reflows (drift median 1586pt, p90 1638pt) | — | unstructured_text | strict 7 |
| 12 | pro-letter (tuning) | follow 10, spacing 79 | drawings stay put when text above them grows (10 drawings) | #2677 | spacing_dropped | — |
| 13 | fine-lncs (tuning) | strict 11, shapes 24 | FONTS: substituted NewCMMath (layout layers likely affected); text reflows (drift median 79pt, p90 385pt); drawings: p2 vector #231f20 8×5 at (135, 223); p2 vector #231f20 8×5 at (135, 236) (+13) | #2675 | rasterized, unstructured_text | strict 11 |
| 14 | modern-cv (tuning) | strict 12, follow 25, spacing 50 | text reflows (drift median 67pt, p90 98pt); line spacing differs; drawings stay put when text above them grows (4 drawings) | #2644 | ink_dropped | spacing 58 |
| 15 | chapter-heading (probe) | structure 12, spacing 73 | structure lost: headings 25%, links 0% | #2642 | — | spacing 73 |
| 16 | quick-minutes (tuning) | shapes 14, strict 17, structure 50, content 58, spacing 75 | FONTS: synthesized LibertinusSerif Italic (layout layers likely affected); pages 4 → 16; 50% of Word's words are extra (repeated or shown twice); text reflows (drift median 3378pt, p90 10112pt); structure lost: links 0%; drawings: p2 vector #000000 313×0 at (225, 547); p2 vector #ff4136 192×1 at (230, 161) (+10) | #2656 | rasterized, link_internal, unstructured_text | structure 52 |
| 17 | runin-heading (probe) | spacing 14, strict 69 | text reflows (drift median 28pt, p90 56pt); line spacing differs | #2675 | — | spacing 44, strict 70 |
| 18 | ledger-rail (tuning) | strict 15, shapes 50, content 63, follow 75 | pages 1 → 2; 46% of Word's words are extra (repeated or shown twice); text reflows (drift median 53pt, p90 848pt); drawings: p1 vector #f4f5f7 595×842 at (0, 0); p1 vector #b8892b 38×38 at (22, 30) resized to 44×25 (+11); drawings stay put when text above them grows (12 drawings) | #2655 | rasterized | strict 36, content 74 |
| 19 | definitely-not-isec-thesis (tuning) | strict 15, structure 31, shapes 68 | pages 18 → 21; text reflows (drift median 800pt, p90 2482pt); structure lost: headings 62%, links 0%; drawings: 2 vectors p1 91×31 at (252, 50) rasterized as one picture | — | rasterized, font_not_embedded | strict 15, shapes 68, structure 78 |
| 20 | minimal-cv (tuning) | strict 17, spacing 66, shapes 76 | FONTS: substituted NewCM10 (layout layers likely affected); pages 1 → 4; text reflows (drift median 1036pt, p90 2256pt); drawings: p1 vector #99b9d6 4×4 at (66, 433); p1 vector #99b9d6 1×35 at (67, 455) (+11) | — | rasterized | strict 17, spacing 60 |
| 21 | margin-grid-heading (probe) | strict 23, structure 25 | text reflows (drift median 188pt, p90 433pt); structure lost: headings 25% | #2656 | — | — |
| 22 | charged-ieee (tuning) | strict 26 | FONTS: substituted NewCMMath, TeXGyreTermes (layout layers likely affected); text reflows (drift median 35pt, p90 48pt) | #2660 | rasterized | strict 26 |
| 23 | elsearticle (tuning) | strict 27, shapes 52 | FONTS: substituted NewCMMath (layout layers likely affected); text reflows (drift median 15pt, p90 84pt); structure lost: equations 27%; drawings: 37 vectors p4 193×109 at (201, 145) rasterized as one picture; 37 vectors p5 193×109 at (201, 145) rasterized as one picture (+4) | — | rasterized | strict 21 |
| 24 | basic-report (tuning) | strict 32, spacing 55 | text reflows (drift median 20pt, p90 29pt); line spacing differs | — | — | strict 32, spacing 55 |
| 25 | yagenda (tuning) | strict 38, spacing 77 | pages 3 → 4; text reflows (drift median 40pt, p90 595pt) | #2657 | — | spacing 69 |

## Lowest per layer

| Layer | Lowest three | integration (LibreOffice) |
|---|---|---|
| content | quick-minutes 58, ledger-rail 63, equations 68 | equations 61, ledger-rail 74, definitely-not-isec-thesis 88 |
| placement | equations 68, yagenda 95, article-two-column 96 | equations 67, yagenda 95, article-two-column 96 |
| spacing | runin-heading 14, equations 39, modern-cv 50 | runin-heading 44, equations 50, imprecv 51 |
| breaks | basic-report 88, elsearticle 89, article-two-column 91 | basic-report 88, elsearticle 89, article-two-column 91 |
| strict | check-six 3, clean-dhbw 5, bloated-neurips 7 | clean-dhbw 5, bloated-neurips 7, fine-lncs 11 |
| structure | chapter-heading 12, margin-grid-heading 25, definitely-not-isec-thesis 31 | quick-minutes 52, definitely-not-isec-thesis 78, clean-math-thesis 80 |
| shapes | fireside 0, page-tint 0, paragraphs-in-cell 0 | inline-gap-tabs 56, bubble 62, sepia-memo 63 |
| paint | fireside 0, page-tint 0, paragraphs-in-cell 0 | ledger-rail 87, dashing-dept-news 93, ttuile 98 |
| follow | page-anchored-shapes 0, pro-letter 10, modern-cv 25 | tonguetoquill-usaf-memo 89, article-two-column 100, auto-columns 100 |
| gaps | inline-box-gaps 0, brilliant-cv 50, inline-gap-tabs 75 | appreciated-letter 100, article-two-column 100, auto-columns 100 |

## Largest moves, integration (LibreOffice) against the ranked run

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
| modern-cv | strict | 12 | 98 |
| quick-minutes | shapes | 14 | 100 |
| margin-grid-heading | strict | 23 | 100 |
| chapter-heading | structure | 12 | 88 |
| margin-grid-heading | structure | 25 | 100 |
| modern-cv | follow | 25 | 100 |
| fine-lncs | shapes | 24 | 98 |
| quick-minutes | strict | 17 | 87 |
