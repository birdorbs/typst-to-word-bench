"""Rank a run's worst templates with the likely cause of each low layer.

python scripts/worst.py RUN_DIR [--n 20] > worst.md
"""
import argparse
import json
import statistics
from pathlib import Path

LAYERS = ("content", "placement", "spacing", "breaks", "strict", "structure", "shapes", "paint", "follow", "gaps")
LOW = 80.0


def _v(s: dict, k: str) -> float:
    return 100.0 if s.get(k) is None else s[k]


def causes(c: dict) -> list[str]:
    fo = c.get("fonts") or {}
    font = []
    if fo and not fo.get("ok", True):
        bits = []
        if fo.get("substituted"):
            bits.append("substituted " + ", ".join(fo["substituted"]))
        if fo.get("synthesized"):
            bits.append("synthesized " + ", ".join(fo["synthesized"]))
        font = ["FONTS: " + "; ".join(bits) + " (layout layers likely affected)"]
    if c.get("status") != "ok":
        return [f"failed at {c.get('failed_at')}: {str(c.get('error', ''))[:160]}"]
    out_font = font
    s, lay = c["scores"], c.get("layout") or {}
    out = list(out_font)
    pr, pages = lay.get("page_ratio"), (lay.get("pages_ref"), lay.get("pages_out"))
    if pr and (pr > 1.15 or pr < 0.87):
        out.append(f"pages {pages[0]} → {pages[1]}")
    if _v(s, "content") < LOW:
        rec, prec = lay.get("recall", 100), lay.get("precision", 100)
        if rec < prec - 10:
            out.append(f"{100 - rec:.0f}% of the words are lost")
        elif prec < rec - 10:
            out.append(f"{100 - prec:.0f}% of Word's words are extra (repeated or shown twice)")
        else:
            out.append(f"words lost {100 - rec:.0f}%, extra {100 - prec:.0f}%")
    if _v(s, "strict") < LOW and lay.get("drift_pt"):
        d = lay["drift_pt"]
        out.append(f"text reflows (drift median {d['median']:.0f}pt, p90 {d['p90']:.0f}pt)")
    if _v(s, "spacing") < 60:
        out.append("line spacing differs")
    if _v(s, "breaks") < LOW:
        out.append("lines break at other words")
    st = c.get("structure") or {}
    weak = [f"{k} {v:.0f}%" for k, v in (st.get("kinds") or {}).items() if v < LOW]
    if weak:
        out.append("structure lost: " + ", ".join(weak))
    dr = c.get("drawings") or {}
    if _v(s, "shapes") < LOW:
        gone = dr.get("lost", []) + dr.get("changed", [])
        if gone:
            out.append("drawings: " + "; ".join(gone[:2]) + (f" (+{len(gone) - 2})" if len(gone) > 2 else ""))
    vis = c.get("visual") or {}
    if _v(s, "paint") < LOW:
        out.append(f"fills lost ({vis.get('painted_cells_ref')} painted cells in Typst, {vis.get('painted_cells_out')} in Word)")
    ed = c.get("editability") or {}
    if _v(s, "follow") < LOW:
        out.append(f"drawings stay put when text above them grows ({ed.get('drawings')} drawings)")
    if _v(s, "gaps") < LOW:
        out.append(f"inline gaps break on edit (ragged lines {ed.get('ragged_before')} → {ed.get('ragged_after')}; verify by eye, the ragged count is coarse)")
    return out


def load(path: str) -> dict:
    p = Path(path)
    doc = json.load(open(p / "results.json" if p.is_dir() else p))
    for cid, c in doc["cases"].items():
        res = p / "cases" / cid / "result.json" if p.is_dir() else None
        if res and res.exists() and "layout" not in c:
            doc["cases"][cid] = json.load(open(res))
    return doc


def row(cid: str, c: dict) -> dict:
    s = c["scores"]
    vals = {k: s[k] for k in LAYERS if s.get(k) is not None}
    failed = c.get("status") != "ok"
    worst = min(vals, key=vals.get) if vals else None
    return {
        "id": cid, "split": c.get("split"), "issues": c.get("issues") or [], "failed": failed,
        "mean": statistics.mean(vals.values()) if vals else 0.0, "low": 0.0 if failed or not vals else vals[worst],
        "weak": ["failed"] if failed else [f"{k} {v:.0f}" for k, v in sorted(vals.items(), key=lambda kv: kv[1]) if v < LOW],
        "causes": causes(c),
        "warnings": [k.split("::")[1] for k in (c.get("warnings") or {}) if k.startswith("docx::")],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", help="run dir or results.json; ranks by this one")
    ap.add_argument("--beside", action="append", default=[],
                    help="another run (results.json or dir) shown beside it; repeat for more")
    ap.add_argument("--label", action="append", default=[], help="column label for each --beside, in order")
    ap.add_argument("--n", type=int, default=25)
    a = ap.parse_args()
    doc = load(a.run)
    others = [load(b) for b in a.beside]
    labels = [a.label[k] if k < len(a.label) else (o.get("meta", {}).get("renderer") or "other")
              for k, o in enumerate(others)]
    rows = sorted((row(cid, c) for cid, c in doc["cases"].items()), key=lambda r: (r["low"], r["mean"]))
    meta = doc.get("meta", {})
    print(f"# Worst templates\n\nRanked by the lowest layer under {meta.get('renderer_version') or meta.get('renderer')} "
          f"(metrics v{meta.get('metrics_version')}, Quillmark {str(meta.get('quillmark_commit', ''))[:7]}), then mean, "
          f"over {len(rows)} cases. Layers below {LOW:.0f} are listed.")
    for lab, o in zip(labels, others):
        om = o.get("meta", {})
        print(f"The {lab} column is the same case under {om.get('renderer_version') or om.get('renderer')} "
              f"(metrics v{om.get('metrics_version')}, Quillmark {str(om.get('quillmark_commit', ''))[:7]}).")
    print()
    print("| # | Template | Weak layers | Likely cause | Issues | Quillmark warnings |" + "".join(f" {lab} |" for lab in labels))
    print("|---" * (6 + len(others)) + "|")
    for k, r in enumerate(rows[: a.n], 1):
        line = (f"| {k} | {r['id']} ({r['split']}) | {', '.join(r['weak']) or '—'} | {'; '.join(r['causes']) or '—'} | "
                f"{', '.join('#' + str(i) for i in r['issues']) or '—'} | {', '.join(r['warnings']) or '—'} |")
        for o in others:
            oc = o["cases"].get(r["id"])
            line += f" {(', '.join(row(r['id'], oc)['weak']) or '—') if oc else 'not run'} |"
        print(line)
    print("\n## Lowest per layer\n")
    print("| Layer | Lowest three |" + "".join(f" {lab} |" for lab in labels))
    print("|---|---|" + "---|" * len(others))
    for layer in LAYERS:
        cells = []
        for d in [doc] + others:
            got = sorted((c["scores"][layer], cid) for cid, c in d["cases"].items()
                         if c.get("status") == "ok" and c["scores"].get(layer) is not None)
            cells.append(", ".join(f"{cid} {v:.0f}" for v, cid in got[:3]))
        print(f"| {layer} | " + " | ".join(cells) + " |")
    for lab, o in zip(labels, others):
        moves = []
        for cid, c in doc["cases"].items():
            oc = o["cases"].get(cid)
            if not oc or c.get("status") != "ok" or oc.get("status") != "ok":
                continue
            for layer in LAYERS:
                v, w = c["scores"].get(layer), oc["scores"].get(layer)
                if v is not None and w is not None and abs(w - v) >= 10:
                    moves.append((w - v, cid, layer, v, w))
        if moves:
            print(f"\n## Largest moves, {lab} against the ranked run\n")
            print("| Template | Layer | From | To |\n|---|---|---|---|")
            for dv, cid, layer, v, w in sorted(moves, key=lambda m: -abs(m[0]))[:20]:
                print(f"| {cid} | {layer} | {v:.0f} | {w:.0f} |")


if __name__ == "__main__":
    main()
