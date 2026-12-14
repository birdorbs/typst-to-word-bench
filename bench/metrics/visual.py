"""Visual: what text extraction cannot see. Each page is printed at low
resolution and cut into cells; a cell's paper is the colour of its brightest
tenth, which text set on it does not reach, so a tint, a filled card, a
shaded cell or a picture shows while the words over it do not.

`paint` is the share of cells, over the pages both documents have, whose
paper agrees within 16 levels on every channel."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pypdfium2 as pdfium

from bench.extract import PDFIUM

DPI = 36
CELL_PT = 24
TOLERANCE = 16


def papers(pdf: Path, out_png_dir: Path | None = None, prefix: str = "") -> list[np.ndarray]:
    with PDFIUM:
        return _papers(pdf, out_png_dir, prefix)


def _papers(pdf: Path, out_png_dir: Path | None, prefix: str) -> list[np.ndarray]:
    doc = pdfium.PdfDocument(str(pdf))
    maps = []
    try:
        for i in range(len(doc)):
            page = doc[i]
            bitmap = page.render(scale=DPI / 72)
            img = bitmap.to_pil().convert("RGB")
            if out_png_dir is not None and i < 12:
                img.save(out_png_dir / f"{prefix}{i + 1}.png")
            arr = np.asarray(img, dtype=np.int16)
            cell = max(1, int(CELL_PT * DPI / 72))
            h, w, _ = arr.shape
            rows, cols = h // cell, w // cell
            if rows == 0 or cols == 0:
                maps.append(np.zeros((0, 0, 3)))
                continue
            a = arr[: rows * cell, : cols * cell].reshape(rows, cell, cols, cell, 3)
            a = a.transpose(0, 2, 1, 3, 4).reshape(rows, cols, cell * cell, 3)
            brightness = a.sum(axis=3)
            k = int(0.9 * (cell * cell - 1))
            idx = np.argpartition(brightness, k, axis=2)[:, :, k]
            paper = np.take_along_axis(a, idx[:, :, None, None], axis=2)[:, :, 0, :]
            maps.append(paper)
    finally:
        doc.close()
    return maps


def score(ref_pdf: Path, out_pdf: Path, png_dir: Path | None = None) -> dict:
    ref = papers(ref_pdf, png_dir, "ref-")
    out = papers(out_pdf, png_dir, "out-")
    agree = total = 0
    tinted_ref = tinted_out = 0
    for r, o in zip(ref, out):
        rows, cols = min(r.shape[0], o.shape[0]), min(r.shape[1], o.shape[1])
        if rows == 0 or cols == 0:
            continue
        r, o = r[:rows, :cols], o[:rows, :cols]
        same = (np.abs(r - o) <= TOLERANCE).all(axis=2)
        agree += int(same.sum())
        total += rows * cols
        tinted_ref += int((r < 255 - TOLERANCE).any(axis=2).sum())
        tinted_out += int((o < 255 - TOLERANCE).any(axis=2).sum())
    return {
        "paint": None if total == 0 else round(100.0 * agree / total, 2),
        "painted_cells_ref": tinted_ref,
        "painted_cells_out": tinted_out,
    }
