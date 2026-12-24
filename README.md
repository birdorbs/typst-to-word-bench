# typst-to-word-bench

An open benchmark of Typst to Word converters: for real Typst documents, which converter keeps the layout, the text and the structure, and which gives a Word file that still behaves when someone starts typing in it.

Each case is a Typst project. Every converter turns the same project into a `.docx`, a word processor prints that to PDF, and the PDF is compared with Typst's own. Any converter can join, and every converter is run the same way, with its default settings.

## Results

Ten held-out templates, drawn by hash before any result was measured and tuned against by nobody, printed by LibreOffice:

| Converter | Converted | Text | Layout | Structure | Editability |
|---|---|---|---|---|---|
| qmdocx 1.0.0 | 10/10 | 100 | 97 | 100 | 100 |
| typst-html-pandoc | 10/10 | 90 | 0 | 59 | 100 |
| typ2docx 0.8.0 | 6/10 | 96 | 13 | 0 | 100 |
| pandoc 3.10.1 | 0/10 | 0 | 0 | 0 | 0 |
| typlite 0.15.2 | 0/10 | 0 | 0 | 0 | 0 |

Each score is a median over the ten, and a case a converter could not convert scores 0. Editability is 100 for most converters because a flowing document has nothing to drift.

These are early results, not a published comparison: the bench is maintained by Quillmark's authors, and the other converters' authors have not yet checked how their tools are run. A published table is printed by Word, after they have.

[`results/field/README.md`](results/field/README.md) says why each failed case failed, and [`table.md`](results/field/table.md) has every case, the tuning and probe ones included. Quillmark was tuned on those, so they favour it. CI writes a newer table to the `ci-results` branch when the code or the cases change.

Four scores lead, each a percentage per case and never added together:

| Score | The question it answers |
|---|---|
| **Text** | Did all my words survive? The share of the reference's words found in Word's PDF. |
| **Layout** | Does it look like my Typst PDF? The share of words on the same page and within 3% of the page diagonal of their place in Typst's PDF. |
| **Structure** | Is it a real Word document? Of the headings, list items, tables, equations, links and footnotes Typst tagged, the share the `.docx` holds as Word's own. |
| **Editability** | Does it survive editing? After paragraphs are typed at the top, the share of drawings that move with their text; after a sentence is typed into a paragraph, the share of word gaps that keep their width. |

Different converters aim at different things. One that writes a clean, flowing document can lead on Structure and Editability and trail on Layout; one that rebuilds the page from the PDF can do the opposite. The table shows each converter's strengths, and nothing ranks them on one number.

The six diagnostic layers behind these (placement, spacing, breaks, shapes, paint, and the two halves of Editability) and the per-case reports are described in [`docs/method.md`](docs/method.md).

## Converters

| Name | Tool | How it is run |
|---|---|---|
| `qmdocx` | [qmdocx](https://github.com/birdorbs/quillmark/tree/main/crates/quillmark-docx-cli), the command line on Quillmark's quillmark-docx | `qmdocx main.typ out.docx` |
| `pandoc` | [Pandoc](https://pandoc.org)'s Typst reader | `pandoc -f typst -t docx` |
| `typst-html-pandoc` | Typst's HTML export, then Pandoc | `typst compile --format html`, then `pandoc -f html -t docx` |
| `typlite` | [Typlite](https://github.com/Myriad-Dreamin/tinymist), from Tinymist | `typlite main.typ out.docx` |
| `typ2docx` | [typ2docx](https://github.com/sghng/typ2docx) | `typ2docx -e pdf2docx` |

The versions are pinned in the [`Dockerfile`](Dockerfile) and recorded in every result. Adding a converter is a small class; see [CONTRIBUTING.md](CONTRIBUTING.md).

The bench is maintained by Quillmark's authors. That is why it lives apart from Quillmark, runs every converter through the same contract, and asks other converter authors to check how their tool is run.

## Corpus

[`corpus/corpus.toml`](corpus/corpus.toml) lists the cases:

- **tuning**: 40 Typst Universe templates' own examples, at pinned versions, chosen for variety of document type: papers, theses, letters, CVs, invoices, minutes, newsletters, books.
- **heldout**: 10 more, drawn by hash before any result was measured. No converter author tunes against them, and their scores are kept apart from the other cases'.
- **probe**: 27 small projects in [`cases/`](cases), each isolating one pattern a Word export gets wrong (a tinted page, a grid of cards, leaders, run-in headings, equations).

Each Universe case is committed as a plain Typst project under `corpus/projects/<id>/`, as `typst init` lays it out, with the packages it imports under `corpus/packages/` and the fonts it names under `corpus/fonts/`. A run needs no network, and every converter starts from the same files. `bench vendor` builds them; CI runs it when a case is added.

## How a case is scored

1. **Reference.** Typst compiles the project to a tagged PDF: the Typst release pinned in `pyproject.toml`, the corpus's fonts, and a fixed date (2026-01-01).
2. **Convert.** The converter gets a fresh copy of the project and writes a `.docx`.
3. **Print.** A renderer prints the `.docx` to PDF. The measure is Microsoft Word's PDF (`--renderer word`, Word for Mac); LibreOffice 24.2 is the stand-in that runs anywhere, and the one CI uses.
4. **Edit.** With `--edit`, the bench types three paragraphs at the top of a copy and a sentence into a long paragraph of another, and prints both.
5. **Compare.** Words, lines, drawings and fills of the printed PDFs are matched against the reference's, and the reference's PDF tags against the `.docx`'s Word structure.

## Running it

The image holds every converter, LibreOffice and the fonts, at the versions CI uses:

```sh
docker build -t typst-to-word-bench .
docker run --rm -v "$PWD:/bench" -w /bench typst-to-word-bench sh -c '
  bench run --converter pandoc --cases tuning,probe --edit
  bench run --converter typlite --cases tuning,probe --edit
  bench table runs/pandoc-libreoffice runs/typlite-libreoffice'
```

`bench converters` lists the converters and the versions found. `bench run --converter 'cmd:<command>'` runs any command, with `{project}`, `{entry}` and `{docx}` replaced. Each run writes `results.json` and a `report.html` with every case's pages overlaid on the reference.

## Limits

- LibreOffice is not Word. A LibreOffice table says how converters compare; a published table is printed by Word.
- The reference is one Typst release. A converter built on another release is measured against this one.
- Text order comes from poppler's reading of each PDF; headers, footers and floats can read in a different order. A moved block is forgiven, a moved word is not.
- Structure counts what Typst tags. A heading a template draws by hand, untagged, is not expected of any converter.
- The corpus is templates' own examples. They exercise more layout than a typical document does, and a converter aimed at plain prose may do better on its users' files than here.

More in [`docs/method.md`](docs/method.md). Quillmark's regression gate, which uses the same bench, is in [`docs/quillmark.md`](docs/quillmark.md).

## License

Apache-2.0 for the bench. Each case keeps its template's own license, which is in its package under `corpus/packages/`.
