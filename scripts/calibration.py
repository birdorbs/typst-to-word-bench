"""Pick page pairs across the score range of a run for people to rate.

python scripts/calibration.py RUN_DIR OUT_DIR [--n 50]
writes OUT_DIR/pairs.json (scores kept, for correlating ratings later)
and OUT_DIR/img/<id>-{ref,out}.png.
"""
import argparse
import json
import random
import shutil
import statistics
from pathlib import Path

LAYERS = ("content", "placement", "spacing", "breaks", "strict", "structure", "shapes", "paint", "follow", "gaps")


def composite(scores: dict) -> float:
    vals = [scores[k] for k in LAYERS if scores.get(k) is not None]
    return round(statistics.mean(vals), 2) if vals else 0.0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--per-case", type=int, default=3)
    a = ap.parse_args()
    run, out = Path(a.run), Path(a.out)
    cases = json.load(open(run / "results.json"))["cases"]
    pages = []
    for cid, c in cases.items():
        if c.get("status") != "ok":
            continue
        d = run / "cases" / cid / "pages"
        for ref in sorted(d.glob("clean-ref-*.png")):
            n = ref.stem.split("-")[-1]
            o = d / f"clean-out-{n}.png"
            if o.exists():
                pages.append({"case": cid, "page": int(n), "split": c.get("split"),
                              "composite": composite(c["scores"]), "scores": c["scores"], "ref": ref, "out": o})
    pages.sort(key=lambda p: (p["composite"], p["case"], p["page"]))
    picked, per = [], {}
    step = max(1, len(pages) / a.n)
    i = 0.0
    while len(picked) < a.n and int(i) < len(pages):
        p = pages[int(i)]
        if per.get(p["case"], 0) < a.per_case:
            picked.append(p)
            per[p["case"]] = per.get(p["case"], 0) + 1
        i += step
    for p in pages:
        if len(picked) >= a.n:
            break
        if p not in picked and per.get(p["case"], 0) < a.per_case:
            picked.append(p)
            per[p["case"]] = per.get(p["case"], 0) + 1
    random.Random("t2w-calibration").shuffle(picked)
    (out / "img").mkdir(parents=True, exist_ok=True)
    rows = []
    for p in picked:
        pid = f"{p['case']}-p{p['page']}"
        shutil.copy(p["ref"], out / "img" / f"{pid}-ref.png")
        shutil.copy(p["out"], out / "img" / f"{pid}-out.png")
        rows.append({"id": pid, "case": p["case"], "page": p["page"], "split": p["split"],
                     "composite": p["composite"], "scores": p["scores"]})
    json.dump(rows, open(out / "pairs.json", "w"), indent=1)
    print(len(rows), "pairs, composite", min(r["composite"] for r in rows), "to", max(r["composite"] for r in rows))


if __name__ == "__main__":
    main()
