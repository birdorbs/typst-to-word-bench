"""Words with their boxes, lines and pages, read from a PDF by poppler's
`pdftotext -bbox-layout`."""

from __future__ import annotations

import re
import subprocess
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from lxml import etree

NS = {"x": "http://www.w3.org/1999/xhtml"}
DASHES = re.compile(r"[\-­‐‑‒–—−]")
NON_WORD = re.compile(r"^[\W_]+|[\W_]+$")
TOUCH_PT = 0.6
LINE_NUMBER_GAP_PT = 4.0
LINE_NUMBER_MIN = 5
LINE_NUMBER_DENSITY = 0.6
LEADER = re.compile(r"\.{3,}|\u2026{2,}|\u00b7{3,}|_{3,}")
LEADER_ONLY = re.compile(r"^[.\u2026\u00b7_\s]+$")


@dataclass
class Word:
    text: str
    token: str
    page: int
    line: int
    x0: float
    y0: float
    x1: float
    y1: float
    base: float = 0.0
    size: float = 0.0
    after_leader: bool = False

    @property
    def cx(self) -> float:
        return (self.x0 + self.x1) / 2

    @property
    def cy(self) -> float:
        """The baseline: a word's box comes from its font's bounding box,
        which differs between two writers' copies of one face, so positions
        are compared at the baseline."""
        return self.base

    @property
    def height(self) -> float:
        """The font size, an em."""
        return self.size


@dataclass
class Line:
    page: int
    index: int
    x0: float
    y0: float
    x1: float
    y1: float
    block: int = -1


@dataclass
class Page:
    width: float
    height: float


@dataclass
class Doc:
    pages: list[Page] = field(default_factory=list)
    lines: list[Line] = field(default_factory=list)
    words: list[Word] = field(default_factory=list)


def normalize(text: str) -> str:
    """The form two converters' words are compared in: compatibility forms
    folded, case folded, dashes and edge punctuation dropped."""
    text = unicodedata.normalize("NFKC", text).casefold()
    text = DASHES.sub("", text)
    return NON_WORD.sub("", text)


def read(pdf: Path) -> Doc:
    out = subprocess.run(
        ["pdftotext", "-bbox-layout", "-q", str(pdf), "-"],
        check=True,
        capture_output=True,
    ).stdout
    root = etree.fromstring(out, etree.XMLParser(recover=True, huge_tree=True))
    doc = Doc()
    for p, page in enumerate(root.iterfind(".//x:page", NS)):
        doc.pages.append(Page(float(page.get("width")), float(page.get("height"))))
        lines = [(b, line) for b, block in enumerate(page.iterfind(".//x:block", NS)) for line in block.iterfind("x:line", NS)]
        for li, (b, line) in enumerate(lines):
            line_no = len(doc.lines)
            doc.lines.append(
                Line(p, li, *(float(line.get(k)) for k in ("xMin", "yMin", "xMax", "yMax")), block=p * 100000 + b)
            )
            leader = False
            for w in line.iterfind("x:word", NS):
                box = [float(w.get(k)) for k in ("xMin", "yMin", "xMax", "yMax")]
                raw_text = w.text or ""
                if LEADER_ONLY.match(raw_text):
                    leader = True
                    continue
                for k, text in enumerate(LEADER.split(raw_text)):
                    leader = leader or k > 0
                    if text:
                        doc.words.append(Word(text, normalize(text), p, line_no, *box, after_leader=leader))
                        leader = False
    _baselines(pdf, doc)
    _join_touching(doc)
    _join_hyphenated(doc)
    doc.words = [w for w in doc.words if w.token]
    _drop_line_numbers(doc)
    return doc


def _counting_run(col: list[int], doc: Doc) -> list[int]:
    """The longest stretch of `col`, top to bottom, counting up by one fixed
    step, so a page number below the column does not hide it."""
    v = [int(doc.words[k].token) for k in col]
    best, start = col[:1], 0
    for i in range(1, len(v) + 1):
        if i < len(v) and v[i] > v[i - 1] and (i == start + 1 or v[i] - v[i - 1] == v[start + 1] - v[start]):
            continue
        if i - start > len(best):
            best = col[start:i]
        start = i - 1 if i < len(v) and v[i] > v[i - 1] else i
    return best


def _drop_line_numbers(doc: Doc) -> None:
    """Margin line numbers, Typst's or Word's own line numbering, leave every
    layer: the two writers number lines differently and renumber after an
    edit, so counting them would score the numbering, not the text. A margin
    number is a word of digits alone that starts or ends its line, outside the
    page's text column, in a column of at least five such numbers that runs
    beside most of the page's lines and counts up by a fixed step for that stretch (row
    numbers beside a few table rows, or a column of figures, are content
    and stay). A column is numbers sharing a left or a right edge, since one
    writer sets them flush left and another flush right."""
    from collections import defaultdict
    by_page = defaultdict(list)
    for k, w in enumerate(doc.words):
        by_page[w.page].append(k)
    drop: set[int] = set()
    for page, ks in by_page.items():
        others = [doc.words[k] for k in ks if not doc.words[k].token.isdigit()]
        if not others:
            continue
        left, right = min(w.x0 for w in others), max(w.x1 for w in others)
        columns = defaultdict(list)
        for k in ks:
            w = doc.words[k]
            if not w.token.isdigit() or len(w.token) > 4:
                continue
            side = "l" if w.x1 < left - LINE_NUMBER_GAP_PT else "r" if w.x0 > right + LINE_NUMBER_GAP_PT else None
            if side:
                columns[(side, "x0", round(w.x0))].append(k)
                columns[(side, "x1", round(w.x1))].append(k)
        merged = defaultdict(list)
        for (side, edge, x), col in sorted(columns.items()):
            key = next((m for m in merged if m[:2] == (side, edge) and abs(m[2] - x) <= 2), (side, edge, x))
            merged[key].extend(col)
        text_lines = len({w.line for w in others})
        for col in merged.values():
            run = _counting_run(sorted(set(col), key=lambda k: doc.words[k].y0), doc)
            if len(run) >= max(LINE_NUMBER_MIN, LINE_NUMBER_DENSITY * text_lines):
                drop.update(run)
    if not drop:
        return
    doc.words = [w for k, w in enumerate(doc.words) if k not in drop]
    spans = defaultdict(list)
    for w in doc.words:
        spans[w.line].append(w)
    for li, line in enumerate(doc.lines):
        ws = spans.get(li)
        if ws:
            line.x0, line.x1 = min(w.x0 for w in ws), max(w.x1 for w in ws)


def _baselines(pdf: Path, doc: Doc) -> None:
    """Each word's baseline and font size, from pdfium's character origins:
    the median over the characters whose boxes centre inside the word's, on
    the baseline nearest the foot of the word's box, since a tall box also
    holds characters of the line above. The
    size is the font size scaled by the text matrix, since Word sets every
    font at size 1 and scales it there."""
    import ctypes
    import math

    import pypdfium2 as pdfium
    import pypdfium2.raw as raw

    by_page: dict[int, list[Word]] = {}
    for w in doc.words:
        by_page.setdefault(w.page, []).append(w)
    with PDFIUM:
        pdf_doc = pdfium.PdfDocument(str(pdf))
        try:
            for p, words in by_page.items():
                page = pdf_doc[p]
                h = page.get_height()
                tp = page.get_textpage()
                chars = []
                x, y = ctypes.c_double(), ctypes.c_double()
                m = raw.FS_MATRIX()
                l, r, b, t = (ctypes.c_double() for _ in range(4))
                for k in range(tp.count_chars()):
                    if not raw.FPDFText_GetCharBox(tp.raw, k, l, r, b, t):
                        continue
                    raw.FPDFText_GetCharOrigin(tp.raw, k, x, y)
                    size = raw.FPDFText_GetFontSize(tp.raw, k)
                    if raw.FPDFText_GetMatrix(tp.raw, k, m):
                        size *= math.hypot(m.c, m.d) or 1.0
                    chars.append(((l.value + r.value) / 2, h - (b.value + t.value) / 2, h - y.value, size))
                chars.sort(key=lambda c: c[1])
                ys = [c[1] for c in chars]
                import bisect

                for w in words:
                    lo = bisect.bisect_left(ys, w.y0 - 1)
                    hi = bisect.bisect_right(ys, w.y1 + 1)
                    hits = [c for c in chars[lo:hi] if w.x0 - 0.5 <= c[0] <= w.x1 + 0.5]
                    if hits:
                        expected = w.y1 - 0.2 * (w.y1 - w.y0)
                        near = min((c[2] for c in hits), key=lambda b: abs(b - expected))
                        hits = [c for c in hits if abs(c[2] - near) <= 1.0]
                        bases = sorted(c[2] for c in hits)
                        sizes = sorted(c[3] for c in hits)
                        w.base = bases[len(bases) // 2]
                        w.size = sizes[len(sizes) // 2] or (w.y1 - w.y0) * 0.6
                    else:
                        w.base = w.y1 - 0.2 * (w.y1 - w.y0)
                        w.size = 0.6 * (w.y1 - w.y0)
                tp.close()
        finally:
            pdf_doc.close()


def _join_touching(doc: Doc) -> None:
    """Pieces of one word that a renderer sets as separate runs, as synthetic
    small caps set a capital and the smaller rest, touch on their line: they
    are one word."""
    merged: list[Word] = []
    for w in doc.words:
        prev = merged[-1] if merged else None
        if (
            prev is not None
            and prev.line == w.line
            and -TOUCH_PT < w.x0 - prev.x1 < TOUCH_PT
            and prev.text[-1:].isalnum()
            and w.text[:1].isalnum()
        ):
            prev.text += w.text
            prev.token = normalize(prev.text)
            prev.x1 = w.x1
            prev.y0 = min(prev.y0, w.y0)
            prev.y1 = max(prev.y1, w.y1)
            prev.size = max(prev.size, w.size)
            continue
        merged.append(w)
    doc.words = merged


def _join_hyphenated(doc: Doc) -> None:
    """A word a line break hyphenates is one token, on the line it starts on,
    since the two converters hyphenate at different places."""
    words = doc.words
    for i in range(len(words) - 1):
        w, nxt = words[i], words[i + 1]
        if (
            w.text.endswith(("-", "­", "‐"))
            and w.line != nxt.line
            and w.token
            and nxt.token
            and nxt.text[:1].islower()
        ):
            w.token += nxt.token
            nxt.token = ""


import threading

PDFIUM = threading.Lock()
"""pdfium is not thread safe: every call into it holds this lock."""
