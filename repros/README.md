# Word export repro cases

Minimal hand-written Typst cases for the open Word export issues in birdorbs/quillmark, rendered with `qmcli` built from quillmark main at ae26c90. Each folder holds `main.typ`; the ones listed below also hold the exported `.docx` and the Typst PDF (`<case>.typst.pdf`).

## Render in Word: these decide an issue

| Case | Issue | What to look at |
|---|---|---|
| `c2508` | #2508 | Does the "Offices" header wrap in its auto-sized column? |
| `c2610` | #2610 | The rect and box are anchored to the page; baseline before the fix moves them to their paragraph. |
| `c2677` | #2677 | Do the "State of" / "County of" fill-in lines and the signature line sit at their text? |
| `c2710` | #2710 | The gaps around the grey `x` are tabs to fixed stops; do they jump when Word rewraps? |
| `c2713` | #2713 | Left-aligned, start-numbered and aligned equations; is the aligned equation's column gap wider than Typst's? |

## Render in Word: before-pictures of live bugs

| Case | Issue |
|---|---|
| `c2656` | #2656 heading in a giant-inset grid |
| `c2675` | #2675 run-in headings |
| `c2711` | #2711 small caps lost in a heading with a line |
| `c2655b` | #2655 rounded card rasterized, text below it |
| `crep` | new: `repeat` leaders lost |

The other folders hold only `main.typ`: cases for issues that did not reproduce or that need no Word check. `run.sh <case>` renders one case to PDF and .docx with qmcli and converts it in LibreOffice; `paras.py` lists the .docx's paragraphs; `cmp.sh` puts Typst and LibreOffice side by side. The full findings are in the sprint's issue re-check.
