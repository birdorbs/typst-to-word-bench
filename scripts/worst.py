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
    s, lay = c["scores"], c.get("layout") or {}
    out = []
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
    if c.get("status") != "ok":
        out.append(f"failed at {c.get('failed_at')}: {str(c.get('error', ''))[:120]}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--n", type=int, default=20)
    a = ap.parse_args()
    run = Path(a.run)
    doc = json.load(open(run / "results.json"))
    rows = []
    for cid, c in doc["cases"].items():
        res = run / "cases" / cid / "result.json"
        full = json.load(open(res)) if res.exists() else c
        s = full["scores"]
        vals = {k: s[k] for k in LAYERS if s.get(k) is not None}
        if not vals:
            continue
        worst = min(vals, key=vals.get)
        rows.append({
            "id": cid, "split": full.get("split"), "issues": full.get("issues") or [],
            "mean": statistics.mean(vals.values()), "worst": worst, "low": vals[worst],
            "weak": [f"{k} {v:.0f}" for k, v in sorted(vals.items(), key=lambda kv: kv[1]) if v < LOW],
            "causes": causes(full),
            "warnings": [k for k in (full.get("warnings") or {}) if k.startswith("docx::")],
        })
    rows.sort(key=lambda r: (r["low"], r["mean"]))
    meta = doc.get("meta", {})
    print(f"# Worst templates\n\nRun: metrics v{meta.get('metrics_version')}, renderer {meta.get('renderer', '?')}, "
          f"{len(rows)} cases. Ranked by lowest layer, then mean. Layers below {LOW:.0f} are listed.\n")
    print("| # | Template | Weak layers | Likely cause | Issues | Quillmark warnings |")
    print("|---|---|---|---|---|---|")
    for k, r in enumerate(rows[: a.n], 1):
        print(f"| {k} | {r['id']} ({r['split']}) | {', '.join(r['weak']) or '—'} | {'; '.join(r['causes']) or '—'} | "
              f"{', '.join('#' + str(i) for i in r['issues']) or '—'} | {', '.join(w.split('::')[1] for w in r['warnings']) or '—'} |")
    print("\n## Lowest per layer\n")
    print("| Layer | Lowest three |")
    print("|---|---|")
    for layer in LAYERS:
        got = []
        for cid, c in doc["cases"].items():
            v = c["scores"].get(layer)
            if v is not None:
                got.append((v, cid))
        got.sort()
        print(f"| {layer} | " + ", ".join(f"{cid} {v:.0f}" for v, cid in got[:3]) + " |")


if __name__ == "__main__":
    main()
