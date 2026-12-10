"""Editability: what a Word user's first edit does to the page.

The Word file gets three short paragraphs typed at the top of its body, the
way a user adds a line above the first heading, and is printed again. Text
below the insertion moves down. A drawing that belongs to the text (a rule
under a heading, a fill-in line, a chart bar) should move with the text next
to it; one that stays where it was is anchored to the page, and the edit
leaves it stranded. Page furniture is left out, since it rightly stays:
anything in the top or bottom margin band, page-sized fills, drawings
repeated at one place on several pages, ones most of the page tall, and ones
wholly outside the page's text.

`follow` is the share of the remaining drawings that moved within 4 pt of
the text nearest them. A drawing counts as found again at the same left
edge with its size within 30% (3 pt at least), since a table re-split
across pages or a reprinted fraction bar changes length."""

from __future__ import annotations

import re
import shutil
import statistics
import zipfile
from pathlib import Path

import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_c
from lxml import etree

from bench.extract import PDFIUM, Doc
from bench.metrics.drawings import subpaths
from bench.metrics.layout import align

INSERTED = ["Inserted line one for the edit test.", "Inserted line two.", "Inserted line three."]
TOLERANCE_PT = 4.0
BAND = 0.08
POSITION_PT = 2.0
SIZE_PT = 3.0
SIZE_SHARE = 0.3
TALL_SHARE = 0.8
RULE_PT = 1.5
FOOTNOTE_SHARE = 0.95
REF_MATCH_PT = 6.0
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


INLINE = "Words typed here push the rest of this paragraph along. "
LONG_PARAGRAPH = 120


def insert_inline(src: Path, dst: Path) -> None:
    """Copies `src` to `dst` with INLINE typed at the start of the first body
    paragraph that holds a long run of text, so Word rewraps it."""
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                text = data.decode("utf-8")
                for m in re.finditer(r"<(\w+):p\b[^>]*>(.*?)</\1:p>", text, re.S):
                    ns, body = m.group(1), m.group(2)
                    words = "".join(re.findall(rf"<{ns}:t\b[^>]*>([^<]*)</{ns}:t>", body))
                    if len(words) < LONG_PARAGRAPH or f"<{ns}:txbxContent" in body:
                        continue
                    run = re.search(rf"<{ns}:r\b", body)
                    if not run:
                        continue
                    at = m.start(2) + run.start()
                    new = f"<{ns}:r><{ns}:t xml:space=\"preserve\">{INLINE}</{ns}:t></{ns}:r>"
                    text = text[:at] + new + text[at:]
                    break
                data = text.encode("utf-8")
            zout.writestr(item, data)


def gaps(before: Doc, after: Doc) -> dict:
    """`gaps`: after the inline edit, of the word pairs next to each other on
    one line in both prints, the share whose gap kept its width within half
    an em. A tab to a fixed stop jumps when its line rewraps; a space does
    not. A line that fills its block's width and is not the block's last
    may be justified, so its gaps stretch as it rewraps: it is left out."""
    typed = {w.casefold().strip(".") for w in INLINE.split()}
    pairs = [(i, j) for i, j in align(before, after) if before.words[i].token not in typed]
    index = dict(pairs)
    full_b, full_a = _full_lines(before), _full_lines(after)
    ok = total = 0
    for i, j in pairs:
        if index.get(i - 1) != j - 1:
            continue
        b0, b1, a0, a1 = before.words[i - 1], before.words[i], after.words[j - 1], after.words[j]
        if b0.line != b1.line or a0.line != a1.line:
            continue
        if b1.line in full_b or a1.line in full_a:
            continue
        total += 1
        if abs((b1.x0 - b0.x1) - (a1.x0 - a0.x1)) <= 0.5 * max(b1.height, 1.0):
            ok += 1
    ragged_b, ragged_a = _ragged(before), _ragged(after)
    rb, ra = len(ragged_b), len(ragged_a)
    gap_share = None if total == 0 else ok / total
    if gap_share is None:
        return {"gaps": None, "gap_pairs": 0, "ragged_before": rb, "ragged_after": ra}
    back = {j: i for i, j in pairs}
    on_line: dict[int, list[int]] = {}
    for j, w in enumerate(after.words):
        if j in back:
            on_line.setdefault(w.line, []).append(j)
    new_ragged = 0
    for la in ragged_a:
        here, below = on_line.get(la), on_line.get(la + 1)
        if not here or not below:
            continue
        lb = before.words[back[here[0]]].line
        wa, wb = after.lines[la].x1 - after.lines[la].x0, before.lines[lb].x1 - before.lines[lb].x0
        split = before.words[back[here[-1]]].line == before.words[back[below[0]]].line
        if lb not in ragged_b and wa < wb - SHORTER_PT and split:
            new_ragged += 1
    score = gap_share * max(0.0, 1.0 - RAGGED_COST * new_ragged)
    return {"gaps": round(100.0 * score, 2), "gap_pairs": total, "ragged_before": rb, "ragged_after": ra}


def _full_lines(doc: Doc) -> set[int]:
    by_block: dict[int, list[int]] = {}
    for k, ln in enumerate(doc.lines):
        by_block.setdefault(ln.block, []).append(k)
    full = set()
    for ks in by_block.values():
        right = max(doc.lines[k].x1 for k in ks)
        full.update(k for k in ks[:-1] if doc.lines[k].x1 >= right - 1.0)
    return full


RAGGED_COST = 0.25
RAGGED_SHARE = 0.6
SHORTER_PT = 2.0


def _ragged(doc: Doc) -> set[int]:
    """Lines that stop well short of their block's width while another line
    of the block follows them: where a jumping tab or a forced gap breaks a
    line early. Each line ragged after the edit that was not before, that
    the edit made shorter, and that now breaks between two words one line
    held before, costs a quarter of `gaps`: a forced-break line left as it
    was, or one a rewrap shortened up to its forced break, is not a jump."""
    by_block: dict[int, list[int]] = {}
    for k, ln in enumerate(doc.lines):
        by_block.setdefault(ln.block, []).append(k)
    out: set[int] = set()
    for ks in by_block.values():
        if len(ks) < 2:
            continue
        width = max(doc.lines[k].x1 - doc.lines[k].x0 for k in ks)
        out.update(k for k in ks[:-1] if doc.lines[k].x1 - doc.lines[k].x0 < RAGGED_SHARE * width)
    return out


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
    """(page, kind, (x0, y0, x1, y1) top-down) of every drawing, where the
    paths and images that touch or overlap on a page make one drawing: a
    figure printed as many paths moves as one."""
    return [(p, k, b) for p, k, b, _ in _group(_objects(pdf))]


def _group(items):
    t = TOUCH_PT
    parent = list(range(len(items)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a in range(len(items)):
        pa, _, (ax0, ay0, ax1, ay1) = items[a]
        for b in range(a + 1, len(items)):
            pb, _, (bx0, by0, bx1, by1) = items[b]
            if pa == pb and ax0 - t <= bx1 and bx0 - t <= ax1 and ay0 - t <= by1 and by0 - t <= ay1:
                parent[find(a)] = find(b)
    groups: dict[int, list] = {}
    for i, it in enumerate(items):
        groups.setdefault(find(i), []).append(it)
    out = []
    for g in groups.values():
        kind = "image" if any(k == "image" for _, k, _ in g) else "path"
        out.append((g[0][0], kind, (min(b[0] for _, _, b in g), min(b[1] for _, _, b in g),
                                    max(b[2] for _, _, b in g), max(b[3] for _, _, b in g)), g))
    return out


def _objects(pdf: Path) -> list[tuple[int, str, tuple[float, float, float, float]]]:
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
                    bounds = obj.get_bounds()
                    if obj.type == pdfium_c.FPDF_PAGEOBJ_IMAGE:
                        out.append((p, "image", (bounds[0], h - bounds[3], bounds[2], h - bounds[1])))
                        continue
                    for left, bottom, right, top in subpaths(obj, bounds):
                        out.append((p, "path", (left, h - top, right, h - bottom)))
        finally:
            doc.close()
    return out


TOUCH_PT = 0.5


def has_footnotes(docx: Path) -> bool:
    """Whether the document has footnotes of its own, under whose separator
    Word draws a rule of its own."""
    try:
        with zipfile.ZipFile(docx) as z:
            root = etree.fromstring(z.read("word/footnotes.xml"))
    except (KeyError, OSError, zipfile.BadZipFile):
        return False
    return any(f.get(f"{{{W}}}type") in (None, "normal") for f in root.iter(f"{{{W}}}footnote"))


def score(before_pdf: Path, after_pdf: Path, before: Doc, after: Doc, footnotes: bool = False,
          placed=()) -> dict:
    inserted = {w for line in INSERTED for w in line.lower().replace(".", "").split()}
    pairs = {i: j for i, j in align(before, after) if before.words[i].token not in inserted}
    if not pairs:
        return {"follow": None, "drawings": 0}
    groups, da = _group(_objects(before_pdf)), _objects(after_pdf)
    db = [(p, k, b) for p, k, b, _ in groups]
    furniture = _furniture(db, before, footnotes, placed)
    total = ok = 0
    for n, (page, kind, (x0, y0, x1, y1), members) in enumerate(groups):
        if page >= len(before.pages) or n in furniture:
            continue
        w, h = before.pages[page].width, before.pages[page].height
        if (x1 - x0) * (y1 - y0) > 0.5 * w * h or y1 < BAND * h or y0 > (1 - BAND) * h:
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        near = {i for i in (_nearest(before, pairs, page, cx, cy), _nearest(before, pairs, page, cx, cy, -1),
                            _nearest(before, pairs, page, cx, cy, 1)) if i is not None}
        if not near:
            continue
        total += 1
        if any(_follows(members, da, after.words[pairs[i]], before.words[i]) for i in near):
            ok += 1
    return {"follow": None if total == 0 else round(100.0 * ok / total, 2), "drawings": total}


def _follows(members, da, a, b) -> bool:
    """Whether most of a group's members stand in the edited PDF where the
    word `b`, now `a`, carried them."""
    dy = a.cy - b.cy
    moved = sum(
        any(
            p2 == a.page and k2 == mk and abs(box[0] - m[0]) <= POSITION_PT
            and _close(box[2] - box[0], m[2] - m[0]) and _close(box[3] - box[1], m[3] - m[1])
            and abs(box[1] - (m[1] + dy)) <= TOLERANCE_PT
            for p2, k2, box in da
        )
        for _, mk, m in members
    )
    return moved >= len(members) / 2


def _close(a: float, b: float) -> bool:
    return abs(a - b) <= max(SIZE_PT, SIZE_SHARE * max(abs(a), abs(b)))


def _around(words: list, box) -> list:
    """The words not drawn inside `box`."""
    x0, y0, x1, y1 = box
    e = TOUCH_PT
    return [w for w in words if not (w.x0 >= x0 - e and w.x1 <= x1 + e and w.y0 >= y0 - e and w.y1 <= y1 + e)]


def _apart(words: list, box) -> bool:
    """Whether `box` stands wholly beside, above or below all of `words`."""
    x0, y0, x1, y1 = box
    return bool(words) and (x1 <= min(w.x0 for w in words) or x0 >= max(w.x1 for w in words)
                            or y1 <= min(w.y0 for w in words) or y0 >= max(w.y1 for w in words))


def placed_apart(pdf: Path, doc: Doc) -> list[tuple[int, tuple]]:
    """The reference's drawings that stand wholly apart from its page's text:
    placed on the page, so the converted copy at the same place is furniture
    even where the converted text has run up beside it."""
    words: dict[int, list] = {}
    for wd in doc.words:
        words.setdefault(wd.page, []).append(wd)
    return [(p, b) for p, _, b in drawings(pdf) if _apart(_around(words.get(p, []), b), b)]


def _furniture(db, doc: Doc, footnotes: bool = False, placed=()) -> set[int]:
    """Drawings that belong to the page, not the text, and rightly stay put:
    ones repeated at the same place on two or more pages (header and footer
    rules, running sidebars), ones running most of the page's height, ones
    touching or bleeding off a page edge, ones wholly outside the page's text
    other than words drawn inside them (corner ornaments, logos, fold marks),
    or at the place of a reference drawing that stands so in the reference,
    and the footnote separator: a thin rule with only smaller words below it,
    in a document with footnotes."""
    seen: dict[tuple, set[int]] = {}
    for page, _, (x0, y0, x1, y1) in db:
        seen.setdefault((round(x0), round(y0), round(x1), round(y1)), set()).add(page)
    words: dict[int, list] = {}
    for wd in doc.words:
        words.setdefault(wd.page, []).append(wd)
    out = set()
    for n, (page, _, (x0, y0, x1, y1)) in enumerate(db):
        if len(seen[(round(x0), round(y0), round(x1), round(y1))]) >= 2:
            out.add(n)
            continue
        if page >= len(doc.pages):
            continue
        pw, ph = doc.pages[page].width, doc.pages[page].height
        if y1 - y0 >= TALL_SHARE * ph:
            out.add(n)
            continue
        e = TOUCH_PT
        if x0 <= e or y0 <= e or x1 >= pw - e or y1 >= ph - e:
            out.add(n)
            continue
        ws = _around(words.get(page, []), (x0, y0, x1, y1))
        if _apart(ws, (x0, y0, x1, y1)) or any(
            rp == page and all(abs(a - b) <= REF_MATCH_PT for a, b in zip(rb, (x0, y0, x1, y1))) for rp, rb in placed
        ):
            out.add(n)
            continue
        if footnotes and y1 - y0 <= RULE_PT and ws:
            below = [w.size for w in ws if w.y0 >= y1 and w.size]
            body = statistics.median(w.size for w in ws if w.size) if any(w.size for w in ws) else 0
            if below and max(below) < FOOTNOTE_SHARE * body:
                out.add(n)
    return out


def _nearest(doc: Doc, pairs: dict, page: int, x: float, y: float, side: int = 0) -> int | None:
    """The aligned word nearest a point, or nearest above it (side -1) or
    below it (side 1): a drawing at a page break may go with the text on
    either side of it."""
    best, dist = None, None
    for i in pairs:
        w = doc.words[i]
        if w.page != page or (side and (w.cy - y) * side <= 0):
            continue
        d = abs(w.cy - y) * 3 + abs(w.cx - x)
        if dist is None or d < dist:
            best, dist = i, d
    return best
