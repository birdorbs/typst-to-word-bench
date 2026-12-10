"""Show what a metric change does to a scored run before it is merged.

python scripts/stability.py BASE_SRC RUN_DIR [--min 0.5] >> "$GITHUB_STEP_SUMMARY"

BASE_SRC is a checkout of the bench at the commit to compare against. Two
copies of RUN_DIR are rescored from the same PDFs, edits included, one with
this checkout's metrics and one with BASE_SRC's, so every difference is the
metrics' and none is the export's or the renderer's.
"""
import argparse
import json
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

LAYERS = ("content", "placement", "spacing", "breaks", "strict", "structure", "shapes", "paint", "follow", "gaps")
RESCORE = (
    "import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); "
    "from bench import run; run.rescore(Path(sys.argv[2]), progress=lambda *a, **k: None)"
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("base_src")
    ap.add_argument("run_dir")
    ap.add_argument("--min", type=float, default=0.5, help="smallest move listed")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        scored = {}
        for name, src in (("head", Path(__file__).resolve().parent.parent), ("base", Path(a.base_src).resolve())):
            copy = Path(tmp) / name
            shutil.copytree(a.run_dir, copy)
            subprocess.run([sys.executable, "-c", RESCORE, str(src), str(copy)],
                           check=True, cwd=src, stdout=subprocess.DEVNULL)
            scored[name] = json.load(open(copy / "results.json"))
    head, base = scored["head"], scored["base"]
    hv, bv = head["meta"].get("metrics_version"), base["meta"].get("metrics_version")
    print(f"## Metric stability\n\nThe same PDFs scored by metrics v{bv} (base) and v{hv} (this commit).\n")
    moves, by_layer = [], {k: [] for k in LAYERS}
    for cid, h in sorted(head["cases"].items()):
        b = base["cases"].get(cid)
        if not b or h.get("status") != "ok" or b.get("status") != "ok":
            continue
        for k in LAYERS:
            x, y = b["scores"].get(k), h["scores"].get(k)
            if x is None or y is None:
                if (x is None) != (y is None):
                    moves.append((cid, k, x, y, float("inf")))
                continue
            by_layer[k].append(y - x)
            if abs(y - x) >= a.min:
                moves.append((cid, k, x, y, abs(y - x)))
    if not moves:
        print("No case moves on any layer.")
        return
    print("| Layer | Cases moved | Mean change |\n|---|---|---|")
    for k, ds in by_layer.items():
        moved = sum(1 for d in ds if abs(d) >= a.min)
        if moved:
            print(f"| {k} | {moved} | {statistics.mean(ds):+.2f} |")
    print(f"\n| Template | Layer | Base | This commit |\n|---|---|---|---|")
    for cid, k, x, y, _ in sorted(moves, key=lambda m: -m[4]):
        print(f"| {cid} | {k} | {'–' if x is None else f'{x:.2f}'} | {'–' if y is None else f'{y:.2f}'} |")


if __name__ == "__main__":
    main()
