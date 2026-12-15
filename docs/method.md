# Method

How a case is scored, layer by layer, and what the scores can't see. The [README](../README.md) gives the four headline scores; each is one of the layers below, or two of them averaged.

## Layers

Every score is a percentage, per case, and they are never added together.

| layer | what it measures |
|---|---|
| content | the reference's words found in the Word PDF (F1). A block read in another order still counts, through a second alignment pass; `order` reports the share found in order |
| placement | line edges and the gaps between words where the reference sets them, on lines both documents set alike, so reflow costs nothing here; a gap filled by a leader (dots, underscores) is the writer's tab and is not scored |
| spacing | the distance between two neighbouring lines, where both documents set them as neighbours: full credit within 2 pt or 15%, falling linearly to none at twice that; none below three such pairs. The gap below a page's first converted line is left out; the second and third gaps also earn the credit of the page's first three gaps taken as one span, with up to `first_line_offset_pt` (at most 10 pt) of its miss forgiven, where that is higher, since a word processor that sets the first line low takes the deficit back from whichever gaps follow |
| breaks | line breaks in the same places |
| strict | the layout headline: words on the same page within 3% of the page diagonal of their reference place |
| structure | of the headings, list items, tables, equations, links and footnotes the reference PDF's tags hold, the share the `.docx` holds as Word's own. Typst's bibliography, tagged as a list whose labels link, is not counted as list items or links |
| shapes | the reference's vector drawings and pictures, weighted by area (or length for a rule), found again in the Word PDF by kind, colour and size on the same or a neighbouring page. Colours are read as they show on white paper, a tiling pattern (paper grain, hatching) in its tile's mean colour; a gradient, whether one pattern fill, several shadings or many stepped bands, is one drawing in its mean colour. A smaller or larger one gives partial credit, a vector rasterized to a picture half. A run of underscore glyphs, as a tab leader or a typed fill-in line, counts as a rule, and a stroked rectangle counts as its four edges, so a frame drawn as one rectangle matches one drawn as four paragraph borders. Thin rules on one row join across a word space, since Typst underlines word by word where Word draws one line. A stroked rectangle with rounded corners counts as its edges too; a drawing's box is cut to its clip path; and two or more reference vectors inside one picture of the export (a logo or chart rasterized whole) count as rasterized, at half credit, and so does a group of touching reference vectors left unmatched that fits one unmatched picture on the same or a neighbouring page, since reflow moves figures. The score is half the size-weighted share and half the per-drawing match rate (each reference drawing scores its credit, a lost one 0), so many small lost drawings beside one large found one still cost; both halves are kept in results.json as `shapes_by_size` and `shapes_by_count`. Lost, changed and extra drawings are listed per case |
| paint | page cells whose paper colour (tints, fills, shading, pictures) agrees |
| follow | with `--edit`: after three paragraphs are typed at the top of the Word file, the share of drawings that move with the text beside them, found again at the same left edge with their size within 30%. Page furniture is left out: margin bands, page-sized fills, drawings repeated at one place on several pages, ones most of the page tall, ones touching or bleeding off a page edge, ones wholly outside the page's text other than words drawn inside them (logos), ones at the place of a reference drawing that stands so in the reference, and, when the document has footnotes, a thin rule with only smaller words below it (Word's footnote separator). Paths and pictures that touch or overlap count as one drawing, which follows when at least half its pieces are found moved with the text, so a figure printed as many paths counts once |
| gaps | with `--edit`: after a sentence is typed at the start of the first long paragraph, so it rewraps, the share of gaps between neighbouring words that keep their width; a tab to a fixed stop jumps. Each line the edit leaves ragged that was not, made shorter, and broke between two words one line held, costs a quarter |

Also reported: page counts, line drift in points, the first-line offset (how
far below the reference's the first line of each page sits, median over
pages), the converter's warnings, and
the Word file's pictures, shapes, text boxes, line breaks and fields.

The reference counts for **structure** come from the tagged PDF Typst writes,
so no converter's reading of the page decides them.

## Renderers

`--renderer` picks how a `.docx` becomes a PDF:

- `libreoffice`: `soffice --convert-to pdf`, with the case's own fonts added
  through fontconfig.
  CI's LibreOffice has no hyphenation dictionaries, so it does not hyphenate
  where Word does (basic-report: 31 line-end hyphens in Word, 7 in Typst).
  With them installed it hyphenates but, in the corpus fonts, prints no hyphen
  glyph at the break, which costs `content`; so they stay out.
- `word`: `renderers/word_mac.py`, Word for Mac, run in one batch.
  On a Mac: Word needs Automation permission for the calling app (macOS
  asks once), and PDFs are staged in one folder Word may write to
  (`--stage`, `$WORD_STAGE_DIR`, default `.word-stage`). Word for Mac is
  sandboxed, so the first save into a new stage folder makes Word ask to grant
  access; the script checks this up front and exits 2 with a message instead
  of hanging. Error dialogs (repair prompts, unreadable files) are recorded in
  the manifest and dismissed; a hung Word is force-quit and relaunched only if
  it had no documents open before the run. Runs are serialized by a lock, and
  the Mac is kept awake while one runs.

  Word for Mac keeps fonts from earlier documents in one session: a later
  document that embeds the same family (Libertinus Serif especially) prints
  with another document's glyphs and widths. The same quick-minutes and yagenda
  files print correctly in a fresh Word and wrongly after 159 other prints. So
  the script restarts Word before each case (the case's `~edited` and `~inline`
  copies share its session), which adds a few seconds per case;
  `--no-restart-per-case` prints everything in one session, and the manifest
  records `restart_per_case`. Every
  Word result set made before the renderer restarted Word per case carries
  `"session_contaminated": true` in its `meta`, and worst.md flags such columns;
  read their cases that share an embedded family as noise, not the converter.
- `batch:<command>`: any command with the batch contract:
  `<command> CASE.docx... --out DIR` writes `DIR/CASE.pdf` for each input and
  may write `DIR/word-manifest.json` (`word_version`, and `files` mapping each
  input name to `{status, pages, seconds, error, dialogs}`; word_mac.py adds
  `retried_after`, the first error, to a file it printed again after a -1708
  failure). Exit 0 is all
  printed, 1 is some printed, anything else is none.
  With `--edit`, each case's edited copy is in the same batch as `<case>~edited.docx` and `<case>~inline.docx`.
- `cmd:<command>`: one file per call, `{docx}`, `{pdf}` and `{case}` replaced.
- `pdfdir:<dir>`: reads `<dir>/<case>.pdf` printed elsewhere, so `.docx`
  files made in one place can be printed on a machine that has Word.

Margin line numbers (Typst's line numbering or Word's own) leave every layer, in both documents: digit-only words outside the page's text that share a left or a right edge, of which a stretch of at least five, beside at least 60% of the page's lines, counts up by a fixed step (a page number below the column stays). Row numbers beside a few table rows, or a column of figures, stay as content.

`bench rescore RUN --edits libreoffice` makes the edit pass again from each case's out.docx and prints it before scoring, so a hand-changed out.docx rescores `follow` and `gaps` too.

A case can mark layers that judge the renderer rather than the converter, per renderer, with `renderer_limited` in corpus.toml (equations on LibreOffice, whose math renderer draws its own fraction bars); compare.md marks them † and the gate skips them.

A Universe adopt that fails is retried twice; if it still fails the case is marked `failed_at: infra`, and `compare` lists it under Infrastructure failures, outside the medians and the gate, instead of as a drop to 0.

## Fonts

A face the renderer lacks is replaced, which moves widths, line breaks and pages for reasons that are not the converter's. So every tool in a run sees the same fonts: those the image installs (Liberation, Carlito, Caladea, DejaVu, TeX Gyre), Typst's own defaults in `corpus/fonts/typst`, and each family a Universe template names that Typst cannot find, which `bench vendor` fetches from Google Fonts into `corpus/fonts/<family>`. The reference compile, the converters and LibreOffice all get them (`bench/env.py`). A font a template ships in its own folder, or in a package it imports, is added for that case. Quillmark sets a named family only from fonts a quill ships, so its adapter copies the case's fonts into the quill before `quillmark adopt`.

A converter that embeds fonts in the .docx carries them to a Word machine that lacks them; one that does not depends on Word's own. LibreOffice prints a family the run installs from the installed face, as Word does on a machine with the template's fonts: it prints a copy of the .docx whose font table embeds no face of an installed family, and a family nothing installs keeps its embedded face. Offered both, it took either from one print to the next, and builds of one family differ in the Windows ascent and descent Word lays lines out with (Typst's OTF Libertinus Serif and Google Fonts' TrueType one do), so one unchanged .docx scored twice as far apart as the gate's threshold. Hiding the installed faces instead made LibreOffice abort on quick-minutes. On a Word renderer, install every family in `corpus/fonts` and TeX Gyre Termes before a run counts.

Every case records, in `result.json` under `fonts`, the families in each PDF and which reference families the renderer `substituted` (absent from its PDF) or `synthesized` (drawn stroked, a fake bold); families with fewer than three text objects are ignored. compare.md marks those cases ‡, and report.html shows a red line.

## Metric history

`METRICS_VERSION` in `bench/run.py` changes whenever a score can change; runs at different versions are not compared. Earlier versions are in the git log.

When a push changes `bench/`, CI rescores its own run twice from the same PDFs, with the pushed metrics and with those of the commit before the push, and lists every case and layer that moves (`scripts/stability.py`; the job summary and `stability.md` on the ci-results branch). A metric change shows its whole effect there before it is merged. Release metric changes in batches: each version moves every published number and needs a Word rescore.

- v41: the reference PDF is Typst's own compile (typst-py, pinned) of a committed project, not Quillmark's render of an adopted quill; every converter gets the same project, packages, fonts and date. Results also carry the four headline scores. Scores before v41 are not comparable.
- v40: fills of one colour that share one span and overlap or abut the other way are one box, as Word paints a shaded table's rows as overlapping row-height pieces (clean-dhbw's code blocks; ledger-rail 94.5→97.8 on LibreOffice).
- v39: A word's baseline is read from the characters on the baseline nearest the foot of its box: LibreOffice's word boxes are tall enough to hold characters of the line above, so words on one line took alternating baselines and `spacing` lost most of its credit under LibreOffice (imprecv 51→100, tiled-background 34→97, 36 cases up by 22 on average; Word's PDFs barely move).
- v38: `shapes` can cost points for a match of the right size and colour. A box-like path whose points all stay over 1 pt off its corners has rounded corners; a reference box (or a rounded frame's edges) drawn with the other kind of corner in the export earns three quarters of its credit, and a plain rule counts as square. A rule or edge stroked at under 0.6 of the other's thickness, and at least 0.5 pt apart, earns four fifths. The changed list says which ("with square corners", "stroked 0.4 pt, not 0.9 pt"). Before, rounded-pills scored 100 in Word with square corners and thinner borders.
- v37: a lost dotted rule of the reference counts as found where the export sets leader dots (five or more `.`, `·` or `…` in a row) of about its length nearby, as a dot-leader tab stands for a template's `box(width: 1fr, line(stroke: dotted))` contents fill (clean-math-thesis 93.8→99.5, check-six). Only dashed reference strokes qualify, so a missing solid rule stays lost.
- v36 (batch): `structure` counts a heading Typst tags inside another heading (a show rule that wraps a heading in a heading) once, and counts a paragraph in an Unlisted Heading style, which Quillmark gives no outline level so Word's table of contents leaves it out, as a heading (quick-minutes 51.5→83.3, isec 78→100). A fill under 6% opacity is left out, as it barely shows; reference vectors drawn one path apiece, lost and together the size of one unmatched export path of their colour near them, count as that path even where the export moved it (clean-math-thesis' outlined LOGO Placeholder under Word, 83.6→93.8).
- v35: a tiling pattern whose tile covers under 5% of its area (Word's paper grain, sparse specks) is left out, not read as a page fill; a reference vector with an exact match of its own in the export no longer counts as rasterized into a picture over it, and among equal pairs the closer colour pairs first, so a page tint pairs with the export's tint and its grain with the grain picture (sepia-memo under Word, 45→59). `follow` checks a drawing against the nearest aligned words above and below as well as the nearest overall, since at a page break it may go with the text on either side (quick-minutes under Word, 91.67→100).
- v34 (batch): drawings pair globally, all same-size pairs first, nearest first, then resizes, rather than heaviest reference drawing first; the v33 same-page rule missed tables that reflow onto another page, where a long rule still took a short one's partner (bloated-neurips page 4). A path filled with a tiling pattern takes the mean colour of its tile; pdfium reports it as flat #bfbfbf, which read Word's paper grain as six grey page fills (sepia-memo). `spacing` gives a page's second and third gaps the credit of its first three gaps as one span, forgiving up to `first_line_offset_pt` of its miss, where that is higher; it only adds credit. A path of several subpaths, as Word writes a row of border segments, counts as one object per subpath in `follow` and as separate rules in `shapes`, when every subpath is a rule (at most 3 pt thick, at least 10 pt long and four times its thickness), so a figure's strokes stay whole; before, its bounds were their union, so three 140 pt signature rules read as one 426 pt object (quick-minutes).
- v33 (batch): each reference drawing first takes an export drawing of its own size on the same page within 200 pt, before any resize is considered, so rules of two lengths no longer swap partners (bloated-neurips tables); vectors inside a picture count as rasterized only if they hold most of each touching cluster they come from (fine-lncs' moved chart); `spacing` leaves out the gap below a page's first converted line, which `first_line_offset_pt` reports.
- v32: vectors inside a picture count as rasterized only if together they span at least half the picture one way, so a few strays where a reflowed figure's picture now lies leave the picture free for the figure that moved there (fine-lncs).
- v31: the v30 check compares contrast, not colour coverage: the vector's box must stand out from a 3 pt ring around it in the export at least half as much as in the reference, in much the same colour. Thin and translucent shapes on a gradient no longer pass on its variation.
- v30: a picture counts a reference vector inside it as rasterized only if its pixels show that vector's colour over at least half the share of the vector's box the reference shows; before, a large picture absorbed every vector within its bounds, drawn or not. `structure.converted.anchors_in_text_boxes` counts drawings anchored inside a text box, which Word for Mac does not draw; report.html and worst.md flag them.
- v29: `shapes` blends the size-weighted share with the per-drawing match rate, half each, and records both (`drawings.shapes_by_size`, `drawings.shapes_by_count`). Before, one large found drawing hid many small lost ones (ledger-rail's sidebar beside its monogram, dividers and timeline dots).

## Limits

- The reference PDF is Typst's own compile of the project, by the Typst
  release `pyproject.toml` pins (through typst-py). A converter built on
  another Typst release is compared with that one, and a template that
  behaves differently across releases costs it.
- Text order comes from poppler's reading of each PDF, which differs between
  writers for headers, footers and floats; the second alignment pass forgives
  a moved block, not a moved word.
- LibreOffice is not Word. Treat a LibreOffice score as a regression guard and
  the Word score as the measure.
- LibreOffice drops the blank page an odd- or even-page section break
  inserts, which Word prints, unless `IsSkipEmptyPages` is off; with it off
  it also prints a blank page where a section restarts numbering at an odd
  number on an even page, which Word does not. The renderer turns it off
  only for a document with an odd- or even-page break (`renderer_version`
  ends in "blank pages kept after odd/even-page breaks"; runs before
  2026-12-10 lack it). Bookly prints 39 pages (Word 38), not 29;
  a document with both kinds of break can still gain a page.
- In compatibility mode 15 LibreOffice drops the space before the first
  paragraph of every page after the first, whatever started the page, while
  Word keeps it after `pageBreakBefore`. A page whose text sits exactly that
  space too high under LibreOffice alone is this, not the export
  (fh-joanneum-iit-thesis, 42.5 and 87 pt).
