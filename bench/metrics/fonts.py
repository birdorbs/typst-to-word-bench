"""Fonts: which faces the converted PDF prints the reference's text in.

A renderer that lacks a face the reference uses substitutes another, or
synthesizes bold and italic from the regular face (Word for Mac does this
with faces embedded in the .docx), and every width, line break and page
break after that differs for a reason outside the export. This layer is not
a score: it marks the case, so a layout difference is read with the fonts
in mind."""

from __future__ import annotations

import ctypes
import re
from pathlib import Path

import pypdfium2 as pdfium
import pypdfium2.raw as raw

from bench.extract import PDFIUM

STYLE = re.compile(r"(?i)(bold|black|heavy|semibold|demibold|italic|oblique|regular|book|medium|light|roman)")
MIN_OBJECTS = 3
FILL_STROKE = 2


def _face(base: str) -> tuple[str, bool, bool]:
    name = base.split("+", 1)[-1]
    family, _, style = name.partition("-")
    family = re.sub(r"(PSMT|MT|PS)$", "", family)
    style = style or ""
    bold = bool(re.search(r"(?i)bold|black|heavy", style))
    italic = bool(re.search(r"(?i)italic|oblique", style))
    return re.sub(r"[^a-z0-9]", "", family.lower()), bold, italic


def faces(pdf: Path) -> tuple[dict[tuple[str, bool, bool], int], set[str], dict[str, str]]:
    """Counts of text objects per (family, bold, italic); the families printed
    with fill-and-stroke, the way a synthesized bold is drawn; display names."""
    counts: dict[tuple[str, bool, bool], int] = {}
    stroked: set[str] = set()
    names: dict[str, str] = {}
    with PDFIUM:
        doc = pdfium.PdfDocument(str(pdf))
        try:
            for p in range(len(doc)):
                for obj in doc[p].get_objects(filter=[raw.FPDF_PAGEOBJ_TEXT], max_depth=4):
                    font = raw.FPDFTextObj_GetFont(obj.raw)
                    n = raw.FPDFFont_GetBaseFontName(font, None, 0)
                    buf = ctypes.create_string_buffer(n)
                    raw.FPDFFont_GetBaseFontName(font, buf, n)
                    base = buf.value.decode(errors="replace")
                    if not base:
                        continue
                    face = _face(base)
                    names.setdefault(face[0], base.split("+", 1)[-1].split("-")[0])
                    counts[face] = counts.get(face, 0) + 1
                    if raw.FPDFTextObj_GetTextRenderMode(obj.raw) == FILL_STROKE:
                        stroked.add(face[0])
        finally:
            doc.close()
    return counts, stroked, names


def compare(ref_pdf: Path, out_pdf: Path) -> dict:
    ref, _, ref_names = faces(ref_pdf)
    out, stroked, out_names = faces(out_pdf)
    out_families = {f for f, _, _ in out}
    substituted, synthesized = [], []
    for family in sorted({f for f, _, _ in ref}):
        if sum(n for (f, _, _), n in ref.items() if f == family) < MIN_OBJECTS:
            continue
        if family not in out_families:
            substituted.append(ref_names[family])
            continue
        for (f, bold, italic), n in sorted(ref.items()):
            if f != family or not (bold or italic) or n < 1:
                continue
            if (f, bold, italic) not in out:
                style = " ".join(s for s, on in (("Bold", bold), ("Italic", italic)) if on)
                synthesized.append(f"{ref_names[family]} {style}" + (" (stroked)" if bold and f in stroked else ""))
    return {
        "ref": sorted({ref_names[f] for f, _, _ in ref}),
        "out": sorted({out_names[f] for f, _, _ in out}),
        "substituted": substituted,
        "synthesized": synthesized,
        "ok": not substituted and not synthesized,
    }
