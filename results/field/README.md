# Field results

[`table.md`](table.md) is a run of every converter on the tuning, probe and held-out cases, printed by LibreOffice 24.2 in the bench's image, at metrics v41. Each converter's `results.json` holds every case's layers and, for a case that failed, the converter's error. CI writes a newer table to the `ci-results` branch on every push; this copy changes only when someone commits one.

The tuning templates are the ones Quillmark's authors fixed Quillmark against, and the probes were written from Quillmark's own issues, so both favour Quillmark. The held-out split is the fair comparison: ten templates drawn by hash before any result was measured, which nobody has tuned against. The other converters' authors have not yet checked how their tools are run here, so none of this is a published comparison.

## Why cases failed

A failure is the converter's own error with its default settings, in the same environment every converter gets. The counts are for the 40 tuning templates.

| Converter | Failed | Cause |
|---|---|---|
| pandoc 3.10.1 | 37 | 23 stop on an evaluation error in Pandoc's Typst interpreter (typst-hs), usually a function or show rule it does not implement. 14 look for a file a package imports by a relative path at the package's root rather than beside the importing file. |
| typlite 0.15.2 | 40 | Typlite wraps the document before converting it, and Typst refuses a `set page` or `set document` rule inside that wrapper. Every template sets one. Typlite is built for documentation-style sources, which this corpus does not hold. |
| typ2docx 0.8.0 | 20 | 15 call `datetime.today()`, which typ2docx's extractor does not provide (its `World::today` returns nothing). 3 need Typst 0.15, and typ2docx bundles 0.14. 2 other compile errors. |
| typst-html-pandoc | 5 | Typst's HTML export, still experimental, stops: a link anchor it cannot place, a label missing in HTML, a page rule inside a container. |
| qmdocx 1.0.0 | 0 | |

## Held-out

| Converter | Converted | Text | Layout | Structure | Editability |
|---|---|---|---|---|---|
| qmdocx 1.0.0 | 10/10 | 100 | 97 | 100 | 100 |
| typst-html-pandoc | 10/10 | 90 | 0 | 59 | 100 |
| typ2docx 0.8.0 | 6/10 | 96 | 13 | 0 | 100 |
| pandoc 3.10.1 | 0/10 | 0 | 0 | 0 | 0 |
| typlite 0.15.2 | 0/10 | 0 | 0 | 0 | 0 |

Medians over the ten; a case a converter could not convert scores 0, so typ2docx's medians run over its four failures too. The causes match the tuning set's: Pandoc stops on 9 evaluation errors and 1 package-root import, typlite on its wrapper in all 10, typ2docx on `datetime.today()` (2) and Typst 0.15 (2).

## What the scores say where tools converted

- **typ2docx** sets the page closest to Typst's on the probes (Layout 99), because it rebuilds the page from Typst's PDF, and keeps no Word structure (Structure 0): headings are not Heading styles and lists are not Word lists.
- **typst-html-pandoc** keeps most of the text and, on the probes, all the structure, in a flowing document that ignores the page: Layout near 0, and 10 of 40 templates on the reference's page count.
- **pandoc** where it runs keeps the text and the structure, without the layout.
- **qmdocx** keeps text and structure, and sets 78% of a tuning template's words within 3% of the page diagonal of their place (median). It is the only converter that converted every case, and it scores 100 on every probe, which were written from its own fixed issues.

Editability is 100 for most converters because a flowing document has nothing to drift: it measures how a page-faithful export holds up once someone types, and a converter that does not try to hold the page passes it trivially.
