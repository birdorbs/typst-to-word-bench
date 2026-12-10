"""Shapes: the reference PDF's vector drawings and pictures, found again in
the converted PDF by kind, colour and size.

Each drawing weighs its area, or its length for a rule. A reference drawing
is found in full when the converted PDF has one of the same kind (vector or
picture), of a colour within 24 levels on every channel, and of a size within
15% (2 pt at least), on the same page or the one before or after, since text
reflows. One at least half as wide and as tall gives back the product of the
two size ratios; a vector the converter rasterizes gives back half of that.
Where it sits is left to the other layers. `shapes` is the found share of the
reference's weight."""

from __future__ import annotations

import ctypes
from dataclasses import dataclass
from pathlib import Path

import pypdfium2 as pdfium
import pypdfium2.raw as raw

from bench.extract import PDFIUM

COLOUR_TOLERANCE = 24
SIZE_SHARE = 0.15
SIZE_MIN_PT = 2.0
MIN_SIZE_RATIO = 0.5
RASTERIZED_CREDIT = 0.5
NEAR_PT = 200.0
RASTER_SLACK_PT = 2.0
RASTER_FILL = 0.5
RASTER_SLACK_SHARE = 0.05
FRAME_MIN_PT = 6.0
FRAME_STRAIGHT = 0.5
FRAME_MAX_SEGMENTS = 64
FRAME_SLOPE = 0.01
THIN_PT = 2.0
UNDERLINE_GAP_PT = 6.0
MIN_WEIGHT = 2.0
STACK_GAP_PT = 1.0
RULE_GAP_PT = 2.0
RULE_MAX_PT = 3.0
RULE_MIN_PT = 10.0
FAINT_ALPHA = 0.06
CORNER_PT = 1.0
SEAM_PT = 0.5
CORNER_CREDIT = 0.75
THIN_MIN_PT = 0.25
STROKE_RATIO = 0.6
STROKE_CREDIT = 0.8
STROKE_GAP_PT = 0.5
STACK_SHARE = 0.9
SLAB_RATIO = 4.0
PATTERN_MIN_PT = 20.0
SHOWN_SCALE = 0.5
GRADIENT_STEP = 12
GRADIENT_MIN = 3
COUNT_SHARE = 0.5
INK_SCALE = 2.0
INK_RING_PT = 3.0
INK_CONTRAST_MIN = 16.0
INK_SHARE = 0.5


@dataclass
class Drawing:
    page: int
    kind: str
    colour: tuple[int, int, int] | None
    x0: float
    y0: float
    x1: float
    y1: float
    edge: bool = False
    graded: bool = False
    dashed: bool = False
    rounded: bool | None = None

    @property
    def w(self) -> float:
        return self.x1 - self.x0

    @property
    def h(self) -> float:
        return self.y1 - self.y0

    @property
    def weight(self) -> float:
        if self.w > 1 and self.h > 1:
            return self.w * self.h
        return max(self.w, self.h)


def read(pdf: Path) -> list[Drawing]:
    out = []
    r, g, b, a = (ctypes.c_uint() for _ in range(4))
    fillmode, stroke = ctypes.c_int(), ctypes.c_int()
    with PDFIUM:
        doc = pdfium.PdfDocument(str(pdf))
        try:
            for p in range(len(doc)):
                page = doc[p]
                h = page.get_height()
                shown = _Shown(page)
                forms: list[tuple[int, tuple | None, float]] = []
                for obj in page.get_objects(max_depth=4):
                    while forms and forms[-1][0] >= obj.level:
                        forms.pop()
                    clip = _intersect(forms[-1][1] if forms else None, _clip_bounds(obj))
                    alpha = forms[-1][2] if forms else 1.0
                    if obj.type == raw.FPDF_PAGEOBJ_FORM:
                        if raw.FPDFPageObj_GetFillColor(obj.raw, r, g, b, a):
                            alpha *= a.value / 255
                        forms.append((obj.level, clip, alpha))
                        continue
                    if obj.type not in (raw.FPDF_PAGEOBJ_PATH, raw.FPDF_PAGEOBJ_IMAGE, raw.FPDF_PAGEOBJ_SHADING):
                        continue
                    left, bottom, right, top = obj.get_bounds()
                    if clip:
                        left, bottom = max(left, clip[0]), max(bottom, clip[1])
                        right, top = min(right, clip[2]), min(top, clip[3])
                        if right - left <= 0 or top - bottom <= 0:
                            continue
                    if obj.type == raw.FPDF_PAGEOBJ_IMAGE:
                        out.append(Drawing(p, "picture", None, left, h - top, right, h - bottom))
                        continue
                    if obj.type == raw.FPDF_PAGEOBJ_SHADING:
                        box = Drawing(p, "vector", None, left, h - top, right, h - bottom, graded=True)
                        box.colour = shown.colour(box)
                        if box.weight >= MIN_WEIGHT:
                            out.append(box)
                        continue
                    if not raw.FPDFPath_GetDrawMode(obj.raw, fillmode, stroke):
                        continue
                    if stroke.value and obj.level == 0:
                        left, bottom, right, top = _stroked_bounds(obj, (left, bottom, right, top))
                    fill = stroke_colour = None
                    if (fillmode.value and raw.FPDFPageObj_GetFillColor(obj.raw, r, g, b, a)
                            and a.value * alpha >= FAINT_ALPHA * 255):
                        fill = _on_paper(r.value, g.value, b.value, a.value * alpha)
                    if stroke.value and raw.FPDFPageObj_GetStrokeColor(obj.raw, r, g, b, a) and a.value:
                        stroke_colour = _on_paper(r.value, g.value, b.value, a.value * alpha)
                    tile = _pattern_colour(doc, obj) if fillmode.value else None
                    if tile:
                        if tile[3] * alpha < FAINT_ALPHA * 255:
                            continue
                        fill = _on_paper(*tile[:3], tile[3] * alpha)
                    box = Drawing(p, "vector", fill or stroke_colour, left, h - top, right, h - bottom, graded=bool(tile))
                    box.dashed = bool(stroke_colour and not fill and raw.FPDFPageObj_GetDashCount(obj.raw) > 0)
                    box.rounded = _corners_cut(obj) if obj.level == 0 else None
                    rules = subpaths(obj, (left, bottom, right, top)) if box.colour else []
                    if len(rules) > 1:
                        out.extend(Drawing(p, "vector", box.colour, r[0], h - r[3], r[2], h - r[1]) for r in rules
                                   if Drawing(p, "vector", None, r[0], h - r[3], r[2], h - r[1]).weight >= MIN_WEIGHT)
                        continue
                    if not tile and fill == (255, 255, 255) and min(box.w, box.h) >= PATTERN_MIN_PT and _is_rect(obj):
                        seen = shown.colour(box)
                        if any(abs(x - y) > COLOUR_TOLERANCE for x, y in zip(seen, fill)):
                            box.colour, box.graded = seen, True
                    if stroke_colour and _is_frame(obj, box):
                        if fill:
                            out.append(box)
                        out.extend(_edges(box, stroke_colour, _stroke_width(obj, box)))
                    elif box.colour:
                        if stroke_colour:
                            # pdfium grows a stroked path's bounds by the whole stroke width on each side.
                            half = _stroke_width(obj, box) / 2
                            box.x0, box.y0, box.x1, box.y1 = box.x0 + half, box.y0 + half, box.x1 - half, box.y1 - half
                        if box.weight >= MIN_WEIGHT:
                            out.append(box)
                out.extend(_underscore_rules(page, p, h))
        finally:
            doc.close()
    return out


def _pattern_colour(doc, obj) -> tuple[int, int, int, float] | None:
    """The mean colour and coverage of a tiling pattern's tile, when the path
    is filled with one: pdfium reports such a fill as a flat grey. A tile of
    sparse specks, as Word writes paper grain, covers too little of the page
    to count as a drawing."""
    import numpy as np

    bitmap = raw.FPDFPageObj_GetRenderedFillPattern(doc.raw, obj.raw)
    if not bitmap:
        return None
    try:
        w, h = raw.FPDFBitmap_GetWidth(bitmap), raw.FPDFBitmap_GetHeight(bitmap)
        stride = raw.FPDFBitmap_GetStride(bitmap)
        if w <= 0 or h <= 0 or raw.FPDFBitmap_GetFormat(bitmap) != raw.FPDFBitmap_BGRA:
            return None
        buf = ctypes.string_at(raw.FPDFBitmap_GetBuffer(bitmap), stride * h)
        px = np.frombuffer(buf, dtype=np.uint8).reshape(h, stride)[:, : w * 4].reshape(-1, 4).astype(float)
    finally:
        raw.FPDFBitmap_Destroy(bitmap)
    a = px[:, 3] / 255
    if not a.any():
        return None
    b, g, r = ((px[:, c] * a).sum() / a.sum() for c in range(3))
    return round(r), round(g), round(b), 255 * float(a.mean())


def subpaths(obj, bounds: tuple) -> list[tuple]:
    """A level-0 path object's subpaths, each bounded on its own in page
    space as (left, bottom, right, top), when every one is a rule: Word
    writes several border segments as one stroked path, whose bounds are
    their union. Any other path, such as a figure's strokes, stays whole."""
    if obj.level != 0:
        return [bounds]
    n = raw.FPDFPath_CountSegments(obj.raw)
    pts = _points(raw.FPDFPath_GetPathSegment(obj.raw, i) for i in range(n))
    runs: list[list[tuple[float, float]]] = []
    for kind, x, y in pts:
        if kind == raw.FPDF_SEGMENT_MOVETO or not runs:
            runs.append([])
        runs[-1].append((x, y))
    if len(runs) < 2:
        return [bounds]
    a, b, c, d, e, f = obj.get_matrix().get()
    fillmode, stroke = ctypes.c_int(), ctypes.c_int()
    w = ctypes.c_float()
    half = 0.0
    if (raw.FPDFPath_GetDrawMode(obj.raw, fillmode, stroke) and stroke.value
            and raw.FPDFPageObj_GetStrokeWidth(obj.raw, w)):
        half = w.value * abs(a * d - b * c) ** 0.5 / 2
    boxes = []
    for run in runs:
        xs = [a * x + c * y + e for x, y in run]
        ys = [b * x + d * y + f for x, y in run]
        box = (max(bounds[0], min(xs) - half), max(bounds[1], min(ys) - half),
               min(bounds[2], max(xs) + half), min(bounds[3], max(ys) + half))
        if box[2] >= box[0] and box[3] >= box[1]:
            boxes.append(box)
    if not boxes or not all(_rule_box(*box) for box in boxes):
        return [bounds]
    return boxes


def _rule_box(left: float, bottom: float, right: float, top: float) -> bool:
    short, long = sorted((right - left, top - bottom))
    return short <= RULE_MAX_PT and long >= RULE_MIN_PT and long >= SLAB_RATIO * short


def _is_rect(obj) -> bool:
    """A path of axis-aligned straight sides only."""
    n = raw.FPDFPath_CountSegments(obj.raw)
    if not 4 <= n <= 6:
        return False
    pts = _points(raw.FPDFPath_GetPathSegment(obj.raw, i) for i in range(n))
    return all(k != raw.FPDF_SEGMENT_BEZIERTO and (abs(x1 - x0) < 1e-3 or abs(y1 - y0) < 1e-3)
               for (_, x0, y0), (k, x1, y1) in zip(pts, pts[1:]))


class _Shown:
    """The page as printed, rendered once on first use, to read the colour a
    gradient shows: pdfium reports a shading pattern fill as white and a shading
    without a colour of its own."""

    def __init__(self, page):
        self.page, self.pixels = page, None

    def colour(self, d: Drawing) -> tuple[int, int, int]:
        import numpy as np

        if self.pixels is None:
            self.pixels = np.asarray(self.page.render(scale=SHOWN_SCALE).to_pil().convert("RGB"), dtype=float)
        ph, pw = self.pixels.shape[:2]
        x0, x1 = (min(pw, max(0, round(v * SHOWN_SCALE))) for v in (d.x0, d.x1))
        y0, y1 = (min(ph, max(0, round(v * SHOWN_SCALE))) for v in (d.y0, d.y1))
        if x1 <= x0 or y1 <= y0:
            return (255, 255, 255)
        return tuple(round(v) for v in self.pixels[y0:y1, x0:x1].reshape(-1, 3).mean(axis=0))


def _stroked_bounds(obj, bounds: tuple) -> tuple:
    """A stroked path's bounds from its points, grown by the stroke width:
    pdfium's own reach out along the miter of a near-zero segment, as
    LibreOffice writes where a rounded corner meets a side."""
    n = raw.FPDFPath_CountSegments(obj.raw)
    pts = _points(raw.FPDFPath_GetPathSegment(obj.raw, i) for i in range(n))
    if not pts:
        return bounds
    a, b, c, d, e, f = obj.get_matrix().get()
    xs = [a * x + c * y + e for _, x, y in pts]
    ys = [b * x + d * y + f for _, x, y in pts]
    w = ctypes.c_float()
    sw = w.value * abs(a * d - b * c) ** 0.5 if raw.FPDFPageObj_GetStrokeWidth(obj.raw, w) else 0.0
    return (max(bounds[0], min(xs) - sw), max(bounds[1], min(ys) - sw),
            min(bounds[2], max(xs) + sw), min(bounds[3], max(ys) + sw))


def _on_paper(r: int, g: int, b: int, a: float) -> tuple[int, int, int]:
    """A translucent colour as it shows on white paper, the way a writer that
    cannot write transparency flattens it. The alpha is the object's own times
    that of each transparency group it is drawn in."""
    return tuple(round(255 - a / 255 * (255 - c)) for c in (r, g, b))


def _points(segments) -> list[tuple[int, float, float]]:
    x, y = ctypes.c_float(), ctypes.c_float()
    out = []
    for seg in segments:
        raw.FPDFPathSegment_GetPoint(seg, x, y)
        out.append((raw.FPDFPathSegment_GetType(seg), x.value, y.value))
    return out


def _intersect(a, b):
    if a is None or b is None:
        return a or b
    return (max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]))


def _clip_bounds(obj) -> tuple[float, float, float, float] | None:
    """The box of the object's clip path on the page, which pdfium's object
    bounds leave out: a logo piece mostly hidden by its clip is small."""
    clip = raw.FPDFPageObj_GetClipPath(obj.raw)
    if not clip:
        return None
    box = None
    for k in range(raw.FPDFClipPath_CountPaths(clip)):
        n = raw.FPDFClipPath_CountPathSegments(clip, k)
        pts = _points(raw.FPDFClipPath_GetPathSegment(clip, k, i) for i in range(n))
        if not pts:
            continue
        xs, ys = [p[1] for p in pts], [p[2] for p in pts]
        b = (min(xs), min(ys), max(xs), max(ys))
        box = b if box is None else (max(box[0], b[0]), max(box[1], b[1]), min(box[2], b[2]), min(box[3], b[3]))
    return box


def _is_frame(obj, box: Drawing) -> bool:
    """A stroked rectangle, corners square or rounded: big enough in both
    directions to read as a frame rather than a rule, and with straight
    sides making up most of its outline, which a circle or a curve lacks."""
    if box.w < FRAME_MIN_PT or box.h < FRAME_MIN_PT:
        return False
    n = raw.FPDFPath_CountSegments(obj.raw)
    if not 4 <= n <= FRAME_MAX_SEGMENTS:
        return False
    pts = _points(raw.FPDFPath_GetPathSegment(obj.raw, i) for i in range(n))
    xs, ys = [p[1] for p in pts], [p[2] for p in pts]
    perimeter = 2 * ((max(xs) - min(xs)) + (max(ys) - min(ys)))
    straight, lines = 0.0, 0
    for (_, x0, y0), (kind, x1, y1) in zip(pts, pts[1:]):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        if kind == raw.FPDF_SEGMENT_LINETO and min(dx, dy) <= max(1e-3, FRAME_SLOPE * max(dx, dy)):
            straight += abs(x1 - x0) + abs(y1 - y0)
            lines += 1
    return lines >= 3 and perimeter > 0 and straight >= FRAME_STRAIGHT * perimeter


def _stroke_width(obj, box: Drawing) -> float:
    """The stroke width on the page: the width a writer gives is in the
    path's own units, which the object's matrix scales (Word writes EMU)."""
    w = ctypes.c_float()
    if not raw.FPDFPageObj_GetStrokeWidth(obj.raw, w) or w.value <= 0:
        return 1.0
    a, b, c, d, _, _ = obj.get_matrix().get()
    width = w.value * abs(a * d - b * c) ** 0.5
    return min(max(width, 0.1), min(box.w, box.h) / 2)


def _edges(box: Drawing, colour: tuple, sw: float) -> list[Drawing]:
    """A frame drawn as one stroked rectangle and one drawn as four border
    lines, as Word draws paragraph borders, both become their four edges.
    The edges of a frame with rounded corners keep that mark."""
    p, x0, y0, x1, y1, r = box.page, box.x0, box.y0, box.x1, box.y1, box.rounded
    return [
        Drawing(p, "vector", colour, x0, y0, x1, y0 + sw, True, rounded=r),
        Drawing(p, "vector", colour, x0, y1 - sw, x1, y1, True, rounded=r),
        Drawing(p, "vector", colour, x0, y0, x0 + sw, y1, True, rounded=r),
        Drawing(p, "vector", colour, x1 - sw, y0, x1, y1, True, rounded=r),
    ]


def _corners_cut(obj) -> bool | None:
    """Whether a box-like path rounds its corners: none of its points comes
    near a corner of its bounds. None for a path that is not box-like, made
    mostly of curves or slanted lines."""
    n = raw.FPDFPath_CountSegments(obj.raw)
    if n < 4:
        return None
    pts = _points(raw.FPDFPath_GetPathSegment(obj.raw, i) for i in range(n))
    a, b, c, d, e, f = obj.get_matrix().get()
    page = [(kind, a * x + c * y + e, b * x + d * y + f) for kind, x, y in pts]
    xs, ys = [x for _, x, _ in page], [y for _, _, y in page]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    if min(x1 - x0, y1 - y0) < 2 * CORNER_PT:
        return None
    straight = sum(abs(xb - xa) + abs(yb - ya) for (_, xa, ya), (k, xb, yb) in zip(page, page[1:])
                   if k == raw.FPDF_SEGMENT_LINETO and min(abs(xb - xa), abs(yb - ya)) < 1e-3)
    if straight < 0.5 * 2 * ((x1 - x0) + (y1 - y0)):
        return None
    return not any(abs(x - cx) <= CORNER_PT and abs(y - cy) <= CORNER_PT
                   for _, x, y in page for cx in (x0, x1) for cy in (y0, y1))


LEADER_CHARS = {ord("."), ord("\u00b7"), ord("\u2026")}
LEADER_MIN_CHARS = 5
LEADER_GAP_PT = 4.0


def _leaders(pdf: Path) -> list[Drawing]:
    """Runs of leader dots in the text, as Word sets a dot-leader tab."""
    out: list[Drawing] = []
    l, r, b, t = (ctypes.c_double() for _ in range(4))
    with PDFIUM:
        doc = pdfium.PdfDocument(str(pdf))
        try:
            for p in range(len(doc)):
                page = doc[p]
                h = page.get_height()
                tp = page.get_textpage()
                run: list | None = None
                try:
                    for i in range(tp.count_chars() + 1):
                        dot = (i < tp.count_chars() and raw.FPDFText_GetUnicode(tp.raw, i) in LEADER_CHARS
                               and raw.FPDFText_GetCharBox(tp.raw, i, l, r, b, t))
                        if dot and run and abs(b.value - run[2]) < 1.0 and -1.0 <= l.value - run[1] <= LEADER_GAP_PT:
                            run[1], run[4] = max(run[1], r.value), run[4] + 1
                            continue
                        if run and run[4] >= LEADER_MIN_CHARS:
                            out.append(Drawing(p, "vector", None, run[0], h - run[3], run[1], h - run[2]))
                        run = [l.value, r.value, b.value, t.value, 1] if dot else None
                finally:
                    tp.close()
        finally:
            doc.close()
    return out


def _dotted_as_leaders(ref: list[Drawing], lost: list[int], out_pdf: Path):
    """Lost dotted rules of the reference that the export sets as leader
    dots of about their length nearby, as a dot-leader tab stands for a
    template's dotted fill line. Solid rules are never excused this way."""
    dotted = [i for i in lost if ref[i].dashed and ref[i].h <= RULE_MAX_PT and ref[i].w >= RULE_MIN_PT]
    if not dotted:
        return []
    leaders, taken, found = _leaders(out_pdf), set(), []
    for i in sorted(dotted, key=lambda i: -ref[i].w):
        d = ref[i]
        best = None
        for k, o in enumerate(leaders):
            if k in taken or abs(o.page - d.page) > 1:
                continue
            ratio = _ratio(d.w, o.w)
            if ratio < MIN_SIZE_RATIO:
                continue
            got = 1.0 if ratio >= 1 - SIZE_SHARE else ratio
            dist = abs(o.page - d.page) * NEAR_PT + abs(o.x1 - d.x1) + abs(_cy(o) - _cy(d))
            if dist <= NEAR_PT and (best is None or (-got, dist) < best[0]):
                best = ((-got, dist), k, got)
        if best:
            taken.add(best[1])
            found.append((i, best[2]))
    return found


def _underscore_rules(page, p: int, h: float) -> list[Drawing]:
    """A run of underscore glyphs, as a tab leader or a typed fill-in line,
    shows as a rule and stands in for one."""
    tp = page.get_textpage()
    rules: list[Drawing] = []
    l, r, b, t = (ctypes.c_double() for _ in range(4))
    cr, cg, cb, ca = (ctypes.c_uint() for _ in range(4))
    run: list[float] | None = None
    try:
        for i in range(tp.count_chars()):
            if raw.FPDFText_GetUnicode(tp.raw, i) != ord("_") or not raw.FPDFText_GetCharBox(tp.raw, i, l, r, b, t):
                if run:
                    rules.append(Drawing(p, "vector", run[4], run[0], h - run[3], run[1], h - run[2]))
                run = None
                continue
            colour = (cr.value, cg.value, cb.value) if raw.FPDFText_GetFillColor(tp.raw, i, cr, cg, cb, ca) else None
            if run and abs(b.value - run[2]) < 1.0 and -1.0 <= l.value - run[1] <= 1.0:
                run[1] = max(run[1], r.value)
                run[3] = max(run[3], t.value)
            else:
                if run:
                    rules.append(Drawing(p, "vector", run[4], run[0], h - run[3], run[1], h - run[2]))
                run = [l.value, r.value, b.value, t.value, colour]
        if run:
            rules.append(Drawing(p, "vector", run[4], run[0], h - run[3], run[1], h - run[2]))
    finally:
        tp.close()
    return [d for d in rules if d.w >= 4 * max(d.h, 0.5) and d.weight >= MIN_WEIGHT]


def merge(ds: list[Drawing]) -> list[Drawing]:
    """Pieces of one rule a writer draws in segments, same colour on one
    row and touching, are one drawing. Thin rules also join across a word
    space, since Typst underlines word by word where Word draws one line."""
    ds = sorted(ds, key=lambda d: (d.page, d.kind, d.colour or (), round(d.y0, 0), round(d.y1, 0), d.x0))
    out: list[Drawing] = []
    for d in ds:
        p = out[-1] if out else None
        if (
            p is not None
            and d.kind == "vector"
            and p.kind == "vector"
            and (p.page, p.colour) == (d.page, d.colour)
            and abs(p.y0 - d.y0) <= 0.5
            and abs(p.y1 - d.y1) <= 0.5
            and -0.5 <= d.x0 - p.x1 <= (UNDERLINE_GAP_PT if max(p.h, d.h) <= THIN_PT and not (p.edge or d.edge) else 1.0)
        ):
            p.x1 = max(p.x1, d.x1)
            continue
        out.append(Drawing(d.page, d.kind, d.colour, d.x0, d.y0, d.x1, d.y1, d.edge, d.graded, d.dashed, d.rounded))
    return _gradients(_seamless(_stack(out)))


def _seamless(ds: list[Drawing]) -> list[Drawing]:
    """Fills of one colour that share one span and overlap or abut along the
    other way read as one box, as Word paints a shaded table's rows as
    overlapping row-height pieces."""
    out = list(ds)

    def fill(d: Drawing) -> bool:
        return d.kind == "vector" and not d.edge and not d.graded and bool(d.colour) and min(d.w, d.h) > RULE_MAX_PT

    merged = True
    while merged:
        merged = False
        a = 0
        while a < len(out):
            d = out[a]
            b = a + 1
            while fill(d) and b < len(out):
                e = out[b]
                columns = abs(d.x0 - e.x0) <= SEAM_PT and abs(d.x1 - e.x1) <= SEAM_PT
                rows = abs(d.y0 - e.y0) <= SEAM_PT and abs(d.y1 - e.y1) <= SEAM_PT
                if fill(e) and e.page == d.page and e.colour == d.colour and (
                        (columns and e.y0 <= d.y1 + SEAM_PT and d.y0 <= e.y1 + SEAM_PT)
                        or (rows and e.x0 <= d.x1 + SEAM_PT and d.x0 <= e.x1 + SEAM_PT)):
                    d = out[a] = Drawing(d.page, "vector", d.colour, min(d.x0, e.x0), min(d.y0, e.y0),
                                         max(d.x1, e.x1), max(d.y1, e.y1),
                                         rounded=d.rounded if d.rounded == e.rounded else None)
                    del out[b]
                    merged = True
                    b = a + 1
                    continue
                b += 1
            a += 1
    return out


def _gradients(ds: list[Drawing]) -> list[Drawing]:
    """A gradient a writer prints as bands, or as several shadings, is one
    drawing: fills sharing one span across that overlap or abut down the
    page (or one span down that run across it), each within a small step of
    colour from the last, either three or more of them shading one way or
    one of them a shading itself. Its colour is the bands' mean."""
    out = list(ds)
    for across in (True, False):
        def span(d: Drawing):
            return (d.x0, d.x1) if across else (d.y0, d.y1)

        def run(d: Drawing):
            return (d.y0, d.y1) if across else (d.x0, d.x1)

        fills = sorted((d for d in out if d.kind == "vector" and d.colour and d.w > THIN_PT and d.h > THIN_PT),
                       key=lambda d: (d.page, round(span(d)[0]), round(span(d)[1]), run(d)[0]))
        groups: list[list[Drawing]] = []
        for d in fills:
            g = groups[-1] if groups else None
            if (g and g[-1].page == d.page and all(abs(a - b) <= 1.0 for a, b in zip(span(g[-1]), span(d)))
                    and run(d)[0] <= max(run(m)[1] for m in g) + 1.0
                    and all(abs(a - b) <= GRADIENT_STEP for a, b in zip(g[-1].colour, d.colour))):
                g.append(d)
            else:
                groups.append([d])
        for g in groups:
            if len(g) < 2 or not (any(m.graded for m in g) or (len(g) >= GRADIENT_MIN and _one_way(g))):
                continue
            ids = {id(m) for m in g}
            colour = tuple(round(sum(m.colour[c] for m in g) / len(g)) for c in range(3))
            merged = Drawing(g[0].page, "vector", colour, min(m.x0 for m in g), min(m.y0 for m in g),
                             max(m.x1 for m in g), max(m.y1 for m in g), graded=True)
            out = [d for d in out if id(d) not in ids] + [merged]
    return out


def _one_way(g: list[Drawing]) -> bool:
    lum = [sum(m.colour) for m in g]
    steps = [b - a for a, b in zip(lum, lum[1:])]
    return lum[0] != lum[-1] and (all(s >= 0 for s in steps) or all(s <= 0 for s in steps))


def _stack(ds: list[Drawing]) -> list[Drawing]:
    """Word shades a box one paragraph or row at a time and draws its side
    borders one line box at a time: same-colour vectors stacked edge to edge,
    of one width class and mostly one span across, are one drawing; uprights
    also across the 2 pt a crossing rule covers, as Word breaks a table's
    column rules at each row. Only
    slabs (much wider than tall) and thin uprights stack, so the pieces of a
    logo or glyph stay apart."""

    def piece(d: Drawing) -> bool:
        return d.kind == "vector" and (d.w <= THIN_PT < d.h or (d.h > THIN_PT and d.w >= SLAB_RATIO * d.h))

    ds = sorted(ds, key=lambda d: (d.page, d.kind, d.colour or (), d.y0, d.x0))
    out: list[Drawing] = []
    grown: set[int] = set()
    for d in ds:
        target = None
        for p in reversed(out) if piece(d) else ():
            if (p.page, p.kind, p.colour) != (d.page, d.kind, d.colour):
                break
            if (
                (piece(p) or id(p) in grown)
                and (p.w <= THIN_PT) == (d.w <= THIN_PT)
                and (p.h <= THIN_PT) == (d.h <= THIN_PT)
                and -0.5 <= d.y0 - p.y1 <= (STACK_GAP_PT if d.w > THIN_PT else RULE_GAP_PT)
                and min(p.x1, d.x1) - max(p.x0, d.x0) >= STACK_SHARE * min(p.w, d.w)
            ):
                target = p
                break
        if target is None:
            out.append(d)
            continue
        target.x0, target.x1, target.y1 = min(target.x0, d.x0), max(target.x1, d.x1), max(target.y1, d.y1)
        target.edge = target.edge or d.edge
        grown.add(id(target))
    return out


def _ratio(a: float, b: float) -> float:
    a, b = max(a, SIZE_MIN_PT), max(b, SIZE_MIN_PT)
    return min(a, b) / max(a, b)


def credit(ref: Drawing, out: Drawing) -> float:
    """How much of `ref` the converted drawing `out` gives back, 0 to 1."""
    if abs(ref.page - out.page) > 1:
        return 0.0
    rw, rh = _ratio(ref.w, out.w), _ratio(ref.h, out.h)
    if min(rw, rh) < MIN_SIZE_RATIO:
        return 0.0
    size = 1.0 if min(rw, rh) >= 1 - SIZE_SHARE else rw * rh
    if ref.kind != out.kind:
        return size * RASTERIZED_CREDIT
    if ref.colour and out.colour and any(abs(x - y) > COLOUR_TOLERANCE for x, y in zip(ref.colour, out.colour)):
        return 0.0
    thin_r, thin_o = min(ref.w, ref.h) <= RULE_MAX_PT, min(out.w, out.h) <= RULE_MAX_PT
    corners = out.rounded if out.rounded is not None or not thin_o else False
    if ref.rounded is not None and corners is not None and ref.rounded != corners:
        size *= CORNER_CREDIT
    tr, to = min(ref.w, ref.h), min(out.w, out.h)
    if thin_r and thin_o and _ratio_thin(tr, to) < STROKE_RATIO and abs(tr - to) >= STROKE_GAP_PT:
        size *= STROKE_CREDIT
    return size


def _how(d: Drawing, o: Drawing) -> str:
    """What a partial match changed, in words."""
    notes = []
    if min(_ratio(d.w, o.w), _ratio(d.h, o.h)) < 1 - SIZE_SHARE:
        notes.append(f"resized to {o.w:.0f}×{o.h:.0f}")
    corners = o.rounded if o.rounded is not None or min(o.w, o.h) > RULE_MAX_PT else False
    if d.rounded is not None and corners is not None and d.rounded != corners:
        notes.append("with square corners" if d.rounded else "with rounded corners")
    tr, to = min(d.w, d.h), min(o.w, o.h)
    if tr <= RULE_MAX_PT and to <= RULE_MAX_PT and _ratio_thin(tr, to) < STROKE_RATIO and abs(tr - to) >= STROKE_GAP_PT:
        notes.append(f"stroked {to:.2g} pt, not {tr:.2g} pt")
    return ", ".join(notes) or f"resized to {o.w:.0f}×{o.h:.0f}"


def _ratio_thin(a: float, b: float) -> float:
    a, b = max(a, THIN_MIN_PT), max(b, THIN_MIN_PT)
    return min(a, b) / max(a, b)


def _inside(d: Drawing, box: Drawing) -> bool:
    t = max(RASTER_SLACK_PT, RASTER_SLACK_SHARE * max(box.w, box.h))
    return (d.page == box.page and d.x0 >= box.x0 - t and d.y0 >= box.y0 - t
            and d.x1 <= box.x1 + t and d.y1 <= box.y1 + t)


def _clusters(ref: list[Drawing], skip: set[int]) -> list[list[int]]:
    """Reference vectors that touch or overlap on one page, as groups: the
    pieces of one logo or chart."""
    idx = [i for i, d in enumerate(ref) if d.kind == "vector" and i not in skip]
    parent = {i: i for i in idx}

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    t = RASTER_SLACK_PT
    for a in idx:
        for b in idx:
            if a < b and ref[a].page == ref[b].page:
                da, db = ref[a], ref[b]
                if da.x0 - t <= db.x1 and db.x0 - t <= da.x1 and da.y0 - t <= db.y1 and db.y0 - t <= da.y1:
                    parent[find(a)] = find(b)
    groups: dict[int, list[int]] = {}
    for i in idx:
        groups.setdefault(find(i), []).append(i)
    return [g for g in groups.values() if len(g) >= 2]


def _moved_rasters(ref, out, skip: set[int], used: set[int]):
    """Groups of reference vectors that reflow carried to another place or
    page, where the export has one picture they fit in: nearest picture first."""
    found = []
    for g in sorted(_clusters(ref, skip), key=lambda g: -sum(ref[i].weight for i in g)):
        x0, y0 = min(ref[i].x0 for i in g), min(ref[i].y0 for i in g)
        x1, y1 = max(ref[i].x1 for i in g), max(ref[i].y1 for i in g)
        page = ref[g[0]].page
        best, key = None, None
        for k, o in enumerate(out):
            if k in used or o.kind != "picture" or abs(o.page - page) > 1:
                continue
            w, h = x1 - x0, y1 - y0
            t = max(RASTER_SLACK_PT, RASTER_SLACK_SHARE * max(o.w, o.h))
            if w > o.w + t or h > o.h + t or max(w / o.w, h / o.h) < RASTER_FILL:
                continue
            e = (abs(o.page - page), abs(o.x0 - x0) + abs(o.y0 - y0))
            if key is None or e < key:
                best, key = k, e
        if best is not None:
            used.add(best)
            found.append((best, g))
    for k, _ in found:
        used.discard(k)
    return found


def _fills(ref: list[Drawing], group: list[int], o: Drawing) -> bool:
    """Whether a group of reference vectors spans at least half a picture
    one way: a few stray vectors where a moved figure's picture now lies do
    not make that picture theirs."""
    w = max(ref[i].x1 for i in group) - min(ref[i].x0 for i in group)
    h = max(ref[i].y1 for i in group) - min(ref[i].y0 for i in group)
    return max(w / max(o.w, 1e-6), h / max(o.h, 1e-6)) >= RASTER_FILL


def _most_of_clusters(group: list[int], cluster_of: dict[int, list[int]]) -> bool:
    """Whether the group holds most of each touching cluster it draws from:
    two axis lines of a chart that moved do not make a picture theirs."""
    seen = {id(cluster_of[i]): cluster_of[i] for i in group if i in cluster_of}
    inside = set(group)
    return all(sum(1 for i in c if i in inside) * 2 > len(c) for c in seen.values())


class _Ink:
    """A PDF's pages as printed, rendered on first use."""

    def __init__(self, pdf: Path):
        self.pdf, self.pages = pdf, {}

    def crop(self, page: int, box: tuple):
        """The pixels of `box` on `page`, 2-D, or None."""
        import numpy as np

        if page not in self.pages:
            with PDFIUM:
                doc = pdfium.PdfDocument(str(self.pdf))
                try:
                    pixels = None
                    if page < len(doc):
                        pixels = np.asarray(doc[page].render(scale=INK_SCALE).to_pil().convert("RGB"), dtype=float)
                finally:
                    doc.close()
            self.pages[page] = pixels
        pixels = self.pages[page]
        if pixels is None:
            return None
        h, w = pixels.shape[:2]
        x0, y0 = max(0, round(box[0] * INK_SCALE)), max(0, round(box[1] * INK_SCALE))
        x1, y1 = min(w, max(x0 + 1, round(box[2] * INK_SCALE))), min(h, max(y0 + 1, round(box[3] * INK_SCALE)))
        return pixels[y0:y1, x0:x1] if x1 > x0 and y1 > y0 else None


def _contrast(ink: _Ink, d: Drawing):
    """The mean colour inside a drawing's box, and how far it stands from
    the mean of a ring around the box."""
    import numpy as np

    t = INK_RING_PT
    outer = ink.crop(d.page, (d.x0 - t, d.y0 - t, d.x1 + t, d.y1 + t))
    if outer is None:
        return None, 0.0
    ox0, oy0 = max(0, round((d.x0 - t) * INK_SCALE)), max(0, round((d.y0 - t) * INK_SCALE))
    ix0, iy0 = max(0, round(d.x0 * INK_SCALE)) - ox0, max(0, round(d.y0 * INK_SCALE)) - oy0
    ix1 = max(ix0 + 1, round(d.x1 * INK_SCALE) - ox0)
    iy1 = max(iy0 + 1, round(d.y1 * INK_SCALE) - oy0)
    mask = np.zeros(outer.shape[:2], dtype=bool)
    mask[iy0:iy1, ix0:ix1] = True
    inner, ring = outer[mask], outer[~mask]
    if not len(inner):
        return None, 0.0
    mean = inner.mean(axis=0)
    return mean, (float(abs(mean - ring.mean(axis=0)).max()) if len(ring) else 0.0)


def _shows(ref_ink: _Ink, out_ink: _Ink, d: Drawing) -> bool:
    """Whether the export prints a reference vector where it stood: the box
    stands out from its surroundings in the export at least half as much as
    in the reference, in much the same colour. A picture laid over a
    vector's place does not stand for it unless it shows it; a vector the
    reference itself barely shows cannot be judged and passes."""
    ref_mean, ref_contrast = _contrast(ref_ink, d)
    if ref_mean is None or ref_contrast < INK_CONTRAST_MIN:
        return True
    out_mean, out_contrast = _contrast(out_ink, d)
    if out_mean is None:
        return False
    return out_contrast >= INK_SHARE * ref_contrast and float(abs(out_mean - ref_mean).max()) <= 2 * COLOUR_TOLERANCE


def _hue_gap(d: Drawing, o: Drawing) -> int:
    if not d.colour or not o.colour:
        return 0
    return max(abs(x - y) for x, y in zip(d.colour, o.colour))


def _cx(d: Drawing) -> float:
    return (d.x0 + d.x1) / 2


def _cy(d: Drawing) -> float:
    return (d.y0 + d.y1) / 2


def _union(ref: list[Drawing], group: list[int]) -> Drawing:
    return Drawing(ref[group[0]].page, "vector", ref[group[0]].colour, min(ref[i].x0 for i in group),
                   min(ref[i].y0 for i in group), max(ref[i].x1 for i in group), max(ref[i].y1 for i in group))


def _pieces_of(ref, out, lost: list[int], used: set[int]):
    """Reference vectors drawn as one path apiece that the export draws as
    one path of many subpaths, as Word draws a word of outlined letters:
    two or more lost ones of one colour inside one unmatched drawing, or
    near it and together its size, when the export moved the word."""
    taken: set[int] = set()
    found = []
    for k, o in sorted(enumerate(out), key=lambda kv: -kv[1].weight):
        if k in used or o.kind != "vector":
            continue
        alike = [i for i in lost if i not in taken and ref[i].kind == "vector" and ref[i].page == o.page
                 and ref[i].colour and o.colour
                 and all(abs(x - y) <= COLOUR_TOLERANCE for x, y in zip(ref[i].colour, o.colour))]
        group = [i for i in alike if _inside(ref[i], o)]
        near = [i for i in alike if abs(_cx(ref[i]) - _cx(o)) <= o.w and abs(_cy(ref[i]) - _cy(o)) <= o.h]
        if len(near) > len(group) and credit(_union(ref, near), o) >= 1:
            group = near
        if len(group) >= 2:
            taken.update(group)
            found.append((k, group))
    return found


def score(ref_pdf: Path, out_pdf: Path) -> dict:
    ref, out = merge(read(ref_pdf)), merge(read(out_pdf))
    used: set[int] = set()
    found = total = 0.0
    changed: list[str] = []
    rasterized: set[int] = set()
    ref_ink, out_ink = _Ink(ref_pdf), _Ink(out_pdf)
    cluster_of = {i: g for g in _clusters(ref, set()) for i in g}
    drawn = {i for i, d in enumerate(ref) if d.kind == "vector" and any(
        o.kind == "vector" and o.page == d.page and abs(o.x0 - d.x0) + abs(o.y0 - d.y0) <= NEAR_PT
        and credit(d, o) >= 1 for o in out)}
    for k, o in enumerate(out):
        if o.kind != "picture":
            continue
        group = [i for i, d in enumerate(ref) if d.kind == "vector" and i not in rasterized and i not in drawn
                 and _inside(d, o)
                 and _shows(ref_ink, out_ink, d)]
        if len(group) >= 2 and _fills(ref, group, o) and _most_of_clusters(group, cluster_of):
            rasterized.update(group)
            used.add(k)
            changed.append(f"{len(group)} vectors {_describe(o).replace('picture ', '')} rasterized as one picture")
    got_of: dict[int, float] = {}
    for i in rasterized:
        total += ref[i].weight
        found += ref[i].weight * RASTERIZED_CREDIT
        got_of[i] = RASTERIZED_CREDIT
    exact: dict[int, int] = {}
    candidates = sorted(
        (abs(o.x0 - d.x0) + abs(o.y0 - d.y0), _hue_gap(d, o), i, k)
        for i, d in enumerate(ref) if i not in rasterized
        for k, o in enumerate(out)
        if k not in used and o.page == d.page and abs(o.x0 - d.x0) + abs(o.y0 - d.y0) <= NEAR_PT and credit(d, o) >= 1
    )
    taken: set[int] = set()
    for _, _, i, k in candidates:
        if i not in exact and k not in taken:
            exact[i] = k
            taken.add(k)
    near: list[tuple[float, int, int, float]] = []
    for i, d in enumerate(ref):
        if i in rasterized:
            continue
        total += d.weight
        if i in exact:
            used.add(exact[i])
            found += d.weight
            got_of[i] = 1.0
            continue
        for k, o in enumerate(out):
            if k in taken:
                continue
            c = credit(d, o)
            if c > 0:
                near.append((-c + abs(o.page - d.page) + (abs(o.x0 - d.x0) + abs(o.y0 - d.y0)) / NEAR_PT, i, k, c))
    near.sort(key=lambda t: (t[3] < 1, t[0], _hue_gap(ref[t[1]], out[t[2]]), -ref[t[1]].weight))
    paired: set[int] = set(exact)
    for _, i, k, got in near:
        if i in paired or k in used:
            continue
        paired.add(i)
        used.add(k)
        d = ref[i]
        found += d.weight * got
        got_of[i] = got
        if got < 1:
            o = out[k]
            how = "rasterized" if o.kind != d.kind else _how(d, o)
            changed.append(f"{_describe(d)} {how}")
    lost = [i for i in range(len(ref)) if i not in rasterized and i not in paired]
    moved = _moved_rasters(ref, out, set(range(len(ref))) - set(lost), used)
    for k, group in moved:
        used.add(k)
        found += sum(ref[i].weight for i in group) * RASTERIZED_CREDIT
        got_of.update((i, RASTERIZED_CREDIT) for i in group)
        lost = [i for i in lost if i not in group]
        changed.append(f"{len(group)} vectors rasterized as one picture, moved to {_describe(out[k]).replace('picture ', '')}")
    for k, group in _pieces_of(ref, out, lost, used):
        used.add(k)
        o = out[k]
        union = _union(ref, group)
        found += sum(ref[i].weight for i in group) * credit(union, o)
        got_of.update((i, credit(union, o)) for i in group)
        lost = [i for i in lost if i not in group]
    for i, got in _dotted_as_leaders(ref, lost, out_pdf):
        found += ref[i].weight * got
        got_of[i] = got
        lost.remove(i)
    lost = [ref[i] for i in lost]
    extra = [o for k, o in enumerate(out) if k not in used]
    return {
        "shapes": None if total == 0 else round(
            100.0 * ((1 - COUNT_SHARE) * found / total + COUNT_SHARE * sum(got_of.values()) / len(ref)), 2),
        "shapes_by_size": None if total == 0 else round(100.0 * found / total, 2),
        "shapes_by_count": None if not ref else round(100.0 * sum(got_of.values()) / len(ref), 2),
        "drawings_ref": len(ref),
        "drawings_out": len(out),
        "lost": [_describe(d) for d in lost[:12]],
        "changed": changed[:12],
        "extra": [_describe(d) for d in sorted(extra, key=lambda d: -d.weight)[:12]],
    }


def _describe(d: Drawing) -> str:
    colour = "" if d.colour is None else "#%02x%02x%02x " % d.colour
    return f"p{d.page + 1} {d.kind} {colour}{d.w:.0f}×{d.h:.0f} at ({d.x0:.0f}, {d.y0:.0f})"
