"""A run as one HTML page: the scores per case, against a baseline when one is
given, and each case's pages side by side with lost and moved words boxed."""

from __future__ import annotations

import html
import json
import os
from pathlib import Path

from bench.compare import compare, summary
from bench.run import LAYERS

STYLE = """
body{font:14px/1.45 system-ui,sans-serif;margin:24px;color:#1b1b1f;background:#fafafa}
table{border-collapse:collapse;margin:12px 0}td,th{padding:3px 8px;border-bottom:1px solid #ddd;text-align:right}
td:first-child,th:first-child{text-align:left}.bad{background:#fde2e1}.mid{background:#fff3d6}
.up{color:#1a7f37}.down{color:#cf222e;font-weight:600}.pages{display:flex;gap:6px;flex-wrap:wrap}
.pair{display:flex;gap:4px;margin:4px 0 12px}.pair img{width:300px;border:1px solid #ccc;background:#fff}
h2{margin-top:32px;font-size:18px}code{background:#eee;padding:0 3px}.muted{color:#666}
"""


def cls(v):
    if v is None:
        return ""
    return "bad" if v < 60 else "mid" if v < 85 else ""


def write(run_dir: Path, doc: dict, base: dict | None, dest: Path) -> Path:
    cmp = compare(base, doc) if base else None
    delta = {r["id"]: r["delta"] for r in cmp["rows"]} if cmp else {}
    m = doc["meta"]
    out = [f"<!doctype html><meta charset=utf-8><title>Typst to Word bench</title><style>{STYLE}</style>"]
    out.append("<h1>Typst to Word bench</h1>")
    out.append(
        f"<p class=muted>{html.escape(m.get('converter', ''))}: {html.escape(m['converter_version'])} · "
        f"renderer {html.escape(m['renderer'])} ({html.escape(m['renderer_version'])}) · "
        + (f"quillmark {html.escape(str(m['quillmark_commit'])[:10])} · " if m.get("quillmark_commit") else "")
        + f"reference {html.escape(m.get('reference', 'Typst'))} · metrics v{m['metrics_version']} · {m['started']}</p>"
    )
    out.append(
        "<p class=muted>Every score is a percentage. <b>content</b>: reference words found in order (F1). "
        "<b>placement</b>: line edges and word gaps where the reference sets them, free of reflow. "
        "<b>spacing</b>: distance between neighbouring lines. <b>breaks</b>: line breaks in the same places. "
        "<b>strict</b>: words on the same page within 3% of the diagonal (the layout headline). "
        "<b>structure</b>: headings, list items, tables, equations, links and footnotes the PDF tags hold, as Word's own. "
        "<b>shapes</b>: the reference's vector drawings and pictures found again by kind, colour and size. "
        "<b>paint</b>: page fills and tints agree. <b>follow</b>, <b>gaps</b>: drawings and gaps after a typed edit.</p>"
    )
    for split in ("tuning", "heldout"):
        s = summary(doc, split)
        if s["cases"]:
            out.append(
                f"<p><b>{split}</b>: {s['cases']} cases, {s['failed']} failed · medians "
                + ", ".join(f"{k} {s[k]}" for k in LAYERS)
                + "</p>"
            )
    if cmp and cmp["regressions"]:
        out.append("<p class=down>Regressions: " + html.escape("; ".join(cmp["regressions"])) + "</p>")
    out.append("<table><tr><th>case</th>" + "".join(f"<th>{k}</th>" for k in LAYERS) + "<th>pages</th><th>split</th></tr>")
    rows = sorted(doc["cases"].items(), key=lambda kv: _worst(kv[1]["scores"]))
    for cid, c in rows:
        s = c["scores"]
        cells = []
        for k in LAYERS:
            v = s.get(k)
            d = delta.get(cid, {}).get(k)
            dd = ""
            if d:
                dd = f" <span class={'up' if d > 0 else 'down'}>{'+' if d > 0 else ''}{d:g}</span>"
            cells.append(f"<td class={cls(v)}>{'–' if v is None else f'{v:g}'}{dd}</td>")
        pages = f"{c.get('layout', {}).get('pages_out', '?')}/{c.get('layout', {}).get('pages_ref', '?')}"
        out.append(
            f"<tr><td><a href='#{cid}'>{cid}</a>{'' if c['status'] == 'ok' else ' ✗'}</td>{''.join(cells)}"
            f"<td>{pages}</td><td>{c['split']}</td></tr>"
        )
    out.append("</table>")
    for cid, c in rows:
        out.append(f"<h2 id='{cid}'>{cid} <span class=muted>{html.escape(c['spec'])}</span></h2>")
        if c["status"] != "ok":
            out.append(f"<p class=down>Failed at {html.escape(c.get('failed_at', '?'))}: {html.escape(c.get('error', ''))}</p>")
            continue
        if c.get("issues"):
            out.append(
                "<p>Issues: "
                + ", ".join(f"<a href='https://github.com/birdorbs/quillmark/issues/{i}'>#{i}</a>" for i in c["issues"])
                + "</p>"
            )
        st = c["structure"]
        if st.get("reference"):
            out.append(
                "<p class=muted>Structure (PDF tags → Word): "
                + ", ".join(
                    f"{k} {st['reference'].get(k, 0)}→{st['converted'].get(k, 0)}"
                    for k in ("headings", "list_items", "tables", "equations", "links", "footnotes")
                )
                + f" · pictures {st['converted'].get('pictures', 0)}, shapes {st['converted'].get('shapes', 0)}, "
                f"text boxes {st['converted'].get('text_boxes', 0)}, line breaks {st['converted'].get('line_breaks', 0)}</p>"
            )
        nested = (st.get("converted") or {}).get("anchors_in_text_boxes")
        if nested:
            out.append(f"<p class=down>{nested} drawings anchored inside a text box: Word for Mac does not draw them.</p>")
        if c.get("judge"):
            items = [
                f"p{v['page']}: {v.get('score')} " + "; ".join(f"[{i['severity']} {i['kind']}] {i['description']}" for i in v.get("issues", []))
                for v in c["judge"]["pages"]
            ]
            out.append("<p>Judge: " + html.escape(" · ".join(items)) + "</p>")
        lay = c.get("layout", {})
        out.append(
            f"<p class=muted>Pages {lay.get('pages_out')}/{lay.get('pages_ref')} · first line offset "
            f"{lay.get('first_line_offset_pt')} pt · drift {lay.get('drift_pt')} · words {lay.get('words_matched')}/{lay.get('words_ref')} "
            f"matched, {lay.get('order')}% in order</p>"
        )
        fo = c.get("fonts") or {}
        if fo and not fo.get("ok", True):
            out.append(
                "<p class=down>Fonts substituted in the renderer: "
                + html.escape("; ".join(filter(None, [
                    ("substituted " + ", ".join(fo.get("substituted", []))) if fo.get("substituted") else "",
                    ("synthesized " + ", ".join(fo.get("synthesized", []))) if fo.get("synthesized") else "",
                ])))
                + ". Widths and line breaks may differ for that reason.</p>"
            )
        dr = c.get("drawings") or {}
        if dr.get("lost") or dr.get("changed") or dr.get("extra"):
            out.append(
                "<p class=muted>Drawings lost: " + html.escape("; ".join(dr.get("lost", [])) or "none")
                + " · changed: " + html.escape("; ".join(dr.get("changed", [])) or "none")
                + " · extra: " + html.escape("; ".join(dr.get("extra", [])) or "none") + "</p>"
            )
        if c.get("editability"):
            out.append("<p class=muted>Edits: " + html.escape(json.dumps(c["editability"])) + "</p>")
        if c.get("warnings"):
            out.append("<p class=muted>Warnings: " + ", ".join(f"{k}×{v}" for k, v in c["warnings"].items()) + "</p>")
        pages = run_dir / "cases" / cid / "pages"
        for i in range(1, 7):
            r, o = pages / f"ref-{i}.png", pages / f"out-{i}.png"
            if not r.exists() and not o.exists():
                break
            imgs = "".join(
                f"<img src='{html.escape(os.path.relpath(p, dest.parent))}' loading=lazy>" for p in (r, o) if p.exists()
            )
            out.append(f"<div class=pair>{imgs}</div>")
    dest.write_text("\n".join(out))
    return dest


def _worst(scores: dict) -> float:
    vals = [scores.get(k) for k in LAYERS if scores.get(k) is not None]
    return min(vals) if vals else -1
