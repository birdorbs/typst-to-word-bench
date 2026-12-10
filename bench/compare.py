"""Two runs side by side, and the regression gate: no case may lose more
than `threshold` points on any layer, nor stop converting."""

from __future__ import annotations

import json
import statistics
from pathlib import Path

from bench import corpus
from bench.run import LAYERS


def limited_layers(renderer: str | None) -> dict[str, set[str]]:
    """Layers a case's corpus entry marks as judging the renderer rather than
    Quillmark under this renderer; the gate skips them."""
    key = (renderer or "").split(":")[0]
    return {c.id: set(c.renderer_limited.get(key, ())) for c in corpus.load("all") if c.renderer_limited.get(key)}


def load(path: Path) -> dict:
    p = path / "results.json" if path.is_dir() else path
    return json.loads(p.read_text())


def median(values):
    v = [x for x in values if x is not None]
    return round(statistics.median(v), 2) if v else None


def font_note(c: dict) -> str:
    f = c.get("fonts") or {}
    if not f or f.get("ok", True):
        return ""
    parts = []
    if f.get("substituted"):
        parts.append("substituted " + ", ".join(f["substituted"]))
    if f.get("synthesized"):
        parts.append("synthesized " + ", ".join(f["synthesized"]))
    return "; ".join(parts)


def infra(c: dict | None) -> bool:
    return c is not None and c.get("failed_at") == "infra"


def summary(doc: dict, split: str | None = None, skip: set[str] = frozenset()) -> dict:
    cases = [c for cid, c in doc["cases"].items() if cid not in skip and (split is None or c["split"] == split)]
    return {
        "cases": len(cases),
        "failed": sum(c["status"] != "ok" for c in cases),
        "unprintable": sum(c.get("failed_at") == "render" for c in cases),
        **{k: median(c["scores"].get(k) for c in cases) for k in LAYERS},
    }


def compare(base: dict, new: dict, threshold: float = 2.0) -> dict:
    rows, regressions, infra_failed = [], [], {}
    limited = limited_layers(new["meta"].get("renderer"))
    for cid in sorted(set(base["cases"]) | set(new["cases"])):
        b, n = base["cases"].get(cid), new["cases"].get(cid)
        if infra(b) or infra(n):
            infra_failed[cid] = (n if infra(n) else b).get("error", "")
            continue
        if b is None or n is None:
            continue
        deltas = {}
        for k in LAYERS:
            vb, vn = b["scores"].get(k), n["scores"].get(k)
            if vb is None or vn is None:
                deltas[k] = None
                continue
            deltas[k] = round(vn - vb, 2)
            if vn - vb < -threshold and k not in limited.get(cid, ()):
                regressions.append(f"{cid}: {k} {vb} -> {vn}")
        if b["status"] == "ok" and n["status"] != "ok":
            regressions.append(f"{cid}: stopped converting ({n.get('error', '')})")
        rows.append({"id": cid, "split": n["split"], "scores": n["scores"], "delta": deltas,
                     "limited": sorted(limited.get(cid, ())), "fonts": font_note(n)})
    return {
        "base": base["meta"],
        "new": new["meta"],
        "summary_base": summary(base, skip=set(infra_failed)),
        "summary_new": summary(new, skip=set(infra_failed)),
        "rows": rows,
        "regressions": regressions,
        "infra": infra_failed,
    }


def markdown(cmp: dict) -> str:
    def fmt(v):
        return "–" if v is None else f"{v:g}"

    def dfmt(v):
        if v is None or v == 0:
            return ""
        return f" ({'+' if v > 0 else ''}{v:g})"

    lines = ["| case | " + " | ".join(LAYERS) + " | pages |", "|---" * (len(LAYERS) + 2) + "|"]
    sb, sn = cmp["summary_base"], cmp["summary_new"]
    lines.append(
        "| **median** | "
        + " | ".join(
            fmt(sn[k]) + dfmt(None if sn[k] is None or sb[k] is None else round(sn[k] - sb[k], 2)) for k in LAYERS
        )
        + " | |"
    )
    for r in cmp["rows"]:
        if not any(r["delta"].get(k) for k in LAYERS):
            continue
        lines.append(
            f"| {r['id']}{' ‡' if r.get('fonts') else ''} | "
            + " | ".join(fmt(r["scores"].get(k)) + dfmt(r["delta"].get(k)) + ("†" if k in r.get("limited", ()) else "")
                         for k in LAYERS)
            + f" | {fmt(r['scores'].get('page_ratio'))} |"
        )
    fonts = [(cid, note) for cid, note in ((r["id"], r.get("fonts")) for r in cmp["rows"]) if note]
    if fonts:
        lines += ["", f"‡ fonts substituted in the renderer ({len(fonts)} cases): widths and breaks there may differ for that reason, not the export."]
        lines += [f"- {cid}: {note}" for cid, note in fonts]
    if any(r.get("limited") for r in cmp["rows"]):
        lines += ["", "† limited by this renderer (see `renderer_limited` in corpus.toml); not gated."]
    if cmp.get("infra"):
        lines += ["", "**Infrastructure failures** (not scored, left out of medians and the gate; rerun the job)",
                  *(f"- {cid}: {err[:200]}" for cid, err in cmp["infra"].items())]
    if cmp["regressions"]:
        lines += ["", "**Regressions**", *(f"- {x}" for x in cmp["regressions"])]
    else:
        lines += ["", "No case lost more than the threshold on any layer."]
    return "\n".join(lines)
