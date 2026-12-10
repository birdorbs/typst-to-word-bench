"""Side-by-side pages for the report: the reference page with each word the
conversion lost boxed in red, and the converted page with each word that
landed more than 3% of the diagonal from its reference place boxed in orange."""

from __future__ import annotations

import math
from pathlib import Path

import pypdfium2 as pdfium
from PIL import ImageDraw

from bench.extract import PDFIUM, Doc
from bench.metrics.layout import STRICT_DIAGONAL, align

DPI = 60
CLEAN_DPI = 100
MAX_PAGES = 6


def _render(pdf: Path, n: int):
    with PDFIUM:
        return _render_locked(pdf, n)


def _render_locked(pdf: Path, n: int):
    doc = pdfium.PdfDocument(str(pdf))
    try:
        return [doc[i].render(scale=CLEAN_DPI / 72).to_pil().convert("RGB") for i in range(min(n, len(doc)))]
    finally:
        doc.close()


def draw(ref_pdf: Path, out_pdf: Path, ref: Doc, out: Doc, dest: Path) -> None:
    pairs = align(ref, out)
    matched_ref = {i for i, _ in pairs}
    moved_out = set()
    for i, j in pairs:
        r, o = ref.words[i], out.words[j]
        page = ref.pages[r.page]
        if r.page != o.page or math.dist((r.cx, r.cy), (o.cx, o.cy)) > STRICT_DIAGONAL * math.hypot(
            page.width, page.height
        ):
            moved_out.add(j)
    s = DPI / 72
    for name, pdf, doc, marks, colour in (
        ("ref", ref_pdf, ref, [k for k in range(len(ref.words)) if k not in matched_ref], (220, 30, 30)),
        ("out", out_pdf, out, sorted(moved_out), (240, 140, 0)),
    ):
        clean = _render(pdf, MAX_PAGES)
        for i, im in enumerate(clean):
            im.save(dest / f"clean-{name}-{i + 1}.png", optimize=True)
        images = [im.resize((round(im.width * DPI / CLEAN_DPI), round(im.height * DPI / CLEAN_DPI))) for im in clean]
        draws = [ImageDraw.Draw(im) for im in images]
        for k in marks:
            w = doc.words[k]
            if w.page < len(draws):
                draws[w.page].rectangle(
                    [w.x0 * s - 1, w.y0 * s - 1, w.x1 * s + 1, w.y1 * s + 1], outline=colour, width=2
                )
        for i, im in enumerate(images):
            im.save(dest / f"{name}-{i + 1}.png", optimize=True)
