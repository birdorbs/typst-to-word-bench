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
LEADER = re.compile(r"\.{3,}|\u2026{2,}|\u00b7{3,}")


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

    @property
    def cx(self) -> float:
        return (self.x0 + self.x1) / 2

    @property
    def cy(self) -> float:
        return (self.y0 + self.y1) / 2

    @property
    def height(self) -> float:
        return self.y1 - self.y0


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
            for w in line.iterfind("x:word", NS):
                box = [float(w.get(k)) for k in ("xMin", "yMin", "xMax", "yMax")]
                for text in LEADER.split(w.text or ""):
                    if text:
                        doc.words.append(Word(text, normalize(text), p, line_no, *box))
    _join_touching(doc)
    _join_hyphenated(doc)
    doc.words = [w for w in doc.words if w.token]
    return doc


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
