"""Editability: what a Word user's first edit does to the page.

The Word file gets three short paragraphs typed at the top of its body, the
way a user adds a line above the first heading, and is printed again. Text
below the insertion moves down. A drawing that belongs to the text (a rule
under a heading, a fill-in line, a chart bar) should move with the text next
to it; one that stays where it was is anchored to the page, and the edit
leaves it stranded. Page furniture (anything in the top or bottom margin
band) and page-sized fills are left out, since they rightly stay.

`follow` is the share of the remaining drawings that moved within 4 pt of
the text nearest them."""

from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path

import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_c

from bench.extract import PDFIUM, Doc
from bench.metrics.layout import align

INSERTED = ["Inserted line one for the edit test.", "Inserted line two.", "Inserted line three."]
TOLERANCE_PT = 4.0
BAND = 0.08
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def insert_paragraphs(src: Path, dst: Path) -> None:
    """Copies `src` to `dst` with INSERTED as plain paragraphs at the start of
    the body."""
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                text = data.decode("utf-8")
                prefix = re.search(r"<(\w+):body>", text)
                if prefix:
                    ns = prefix.group(1)
                    paras = "".join(
                        f"<{ns}:p><{ns}:r><{ns}:t xml:space=\"preserve\">{t}</{ns}:t></{ns}:r></{ns}:p>" for t in INSERTED
                    )
                    text = text[: prefix.end()] + paras + text[prefix.end() :]
                data = text.encode("utf-8")
            zout.writestr(item, data)


def drawings(pdf: Path) -> list[tuple[int, str, tuple[float, float, float, float]]]:
    """(page, kind, (x0, y0, x1, y1) top-down) of every path and image."""
    out = []
    with PDFIUM:
        doc = pdfium.PdfDocument(str(pdf))
        try:
            for p in range(len(doc)):
                page = doc[p]
                h = page.get_height()
                for obj in page.get_objects(
                    filter=[pdfium_c.FPDF_PAGEOBJ_PATH, pdfium_c.FPDF_PAGEOBJ_IMAGE], max_depth=4
                ):
                    left, bottom, right, top = obj.get_bounds()
                    kind = "image" if obj.type == pdfium_c.FPDF_PAGEOBJ_IMAGE else "path"
                    out.append((p, kind, (left, h - top, right, h - bottom)))
        finally:
            doc.close()
    return out


def score(before_pdf: Path, after_pdf: Path, before: Doc, after: Doc) -> dict:
    inserted = {w for line in INSERTED for w in line.lower().replace(".", "").split()}
    pairs = {i: j for i, j in align(before, after) if before.words[i].token not in inserted}
    if not pairs:
        return {"follow": None, "drawings": 0}
    db, da = drawings(before_pdf), drawings(after_pdf)
    total = ok = 0
    for page, kind, (x0, y0, x1, y1) in db:
        if page >= len(before.pages):
            continue
        w, h = before.pages[page].width, before.pages[page].height
        if (x1 - x0) * (y1 - y0) > 0.5 * w * h or y1 < BAND * h or y0 > (1 - BAND) * h:
            continue
        i = _nearest(before, pairs, page, (x0 + x1) / 2, (y0 + y1) / 2)
        if i is None:
            continue
        a = after.words[pairs[i]]
        want_page, want_y = a.page, a.cy + (y0 - before.words[i].cy)
        total += 1
        same = [
            b
            for p2, k2, b in da
            if p2 == want_page and k2 == kind and abs((b[2] - b[0]) - (x1 - x0)) <= 1
            and abs((b[3] - b[1]) - (y1 - y0)) <= 1 and abs(b[0] - x0) <= 1
        ]
        if any(abs(b[1] - want_y) <= TOLERANCE_PT for b in same):
            ok += 1
    return {"follow": None if total == 0 else round(100.0 * ok / total, 2), "drawings": total}


def _nearest(doc: Doc, pairs: dict, page: int, x: float, y: float) -> int | None:
    best, dist = None, None
    for i in pairs:
        w = doc.words[i]
        if w.page != page:
            continue
        d = abs(w.cy - y) * 3 + abs(w.cx - x)
        if dist is None or d < dist:
            best, dist = i, d
    return best
