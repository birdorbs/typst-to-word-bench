"""bench: run the corpus, compare runs, gate on regressions, write reports."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from bench import compare as cmp
from bench import converters, corpus, report, run, table

ROOT = corpus.ROOT


def _paths(a):
    qmcli = Path(a.qmcli).resolve() if a.qmcli else None
    repo = Path(a.quillmark_repo).resolve() if a.quillmark_repo else None
    if qmcli is None and repo is not None:
        for profile in ("release", "debug"):
            p = repo / "target" / profile / "qmcli"
            if p.exists():
                qmcli = p
                break
    return qmcli, repo


def main(argv=None):
    p = argparse.ArgumentParser(prog="bench", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="convert, render and score the selected cases")
    r.add_argument("--cases", default=None, help="comma list of ids, splits (tuning, heldout), sources, #issue, or all")
    r.add_argument("--converter", default="quillmark", help="a name from `bench converters`, or cmd:<command>")
    r.add_argument("--renderer", default=os.environ.get("BENCH_RENDERER", "libreoffice"))
    r.add_argument("--qmcli", default=os.environ.get("QMCLI"))
    r.add_argument("--quillmark-repo", default=os.environ.get("QUILLMARK_REPO"))
    r.add_argument("--out", default=None, help="run directory (default runs/<converter>-<renderer>)")
    r.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    r.add_argument("--baseline", default=None, help="results.json or run dir to compare and gate against")
    r.add_argument("--threshold", type=float, default=2.0)
    r.add_argument("--no-gate", action="store_true", help="report regressions without failing")
    r.add_argument("--edit", action="store_true", help="also print the Word file after a typed edit and score `follow`")

    c = sub.add_parser("compare", help="compare two runs and gate")
    c.add_argument("base")
    c.add_argument("new")
    c.add_argument("--threshold", type=float, default=2.0)
    c.add_argument("--no-gate", action="store_true")

    h = sub.add_parser("report", help="write the HTML report of a run")
    h.add_argument("run_dir")
    h.add_argument("--baseline", default=None)

    sub.add_parser("lock", help="pin each unpinned Universe case to its newest version")

    v = sub.add_parser("vendor", help="lay out Universe cases as committed Typst projects, with packages and fonts")
    v.add_argument("--cases", default="all")

    sub.add_parser("converters", help="list the converters and their versions here")

    t = sub.add_parser("table", help="the headline table across runs of several converters")
    t.add_argument("runs", nargs="+", help="results.json files or run directories, one per converter")
    t.add_argument("--cases", default=None, help="only these cases (default: those in every run)")

    j = sub.add_parser("judge", help="ask Claude to compare each case's pages (needs credentials)")
    j.add_argument("run_dir")
    j.add_argument("--cases", default=None, help="comma list of case ids (default: all in the run)")
    j.add_argument("--pages", type=int, default=2, help="pages per case")

    rs = sub.add_parser("rescore", help="score a finished run again under the current metrics")
    rs.add_argument("run_dir")
    rs.add_argument("--edits", metavar="RENDERER", default=None,
                    help="make the edit pass again from each out.docx and print it with RENDERER (e.g. libreoffice)")

    ls = sub.add_parser("list", help="list the selected cases")
    ls.add_argument("--cases", default="all")

    a = p.parse_args(argv)

    if a.cmd == "list":
        for case in corpus.load(a.cases):
            print(f"{case.id:32} {case.split:8} {case.spec}" + (f"  issues {case.issues}" if case.issues else ""))
        return 0

    if a.cmd == "lock":
        print(json.dumps(corpus.lock(), indent=1))
        return 0

    if a.cmd == "vendor":
        res = corpus.vendor(a.cases)
        print(json.dumps(res, indent=1))
        return 1 if res["failed"] else 0

    if a.cmd == "converters":
        for name, cls in converters.REGISTRY.items():
            print(f"{name:20} {cls().version():40} {cls.description}")
        return 0

    if a.cmd == "table":
        docs = [cmp.load(Path(r)) for r in a.runs]
        print(table.markdown(docs, a.cases))
        return 0

    if a.cmd == "run":
        qmcli, repo = _paths(a)
        cases = corpus.load(a.cases)
        out = Path(a.out) if a.out else ROOT / "runs" / f"{a.converter.split(':')[0]}-{a.renderer.split(':')[0]}"
        doc = run.run(out, cases, a.converter, a.renderer, qmcli, repo, a.jobs, edit=a.edit)
        base = _baseline(a.baseline, a.converter, a.renderer)
        page = report.write(out, doc, base, out / "report.html")
        print(f"\nreport: {page}")
        if base:
            result = cmp.compare(base, doc, a.threshold)
            md = cmp.markdown(result)
            (out / "compare.md").write_text(md)
            print(md)
            if result["regressions"] and not a.no_gate:
                return 1
        return 0

    if a.cmd == "compare":
        result = cmp.compare(cmp.load(Path(a.base)), cmp.load(Path(a.new)), a.threshold)
        print(cmp.markdown(result))
        return 1 if result["regressions"] and not a.no_gate else 0

    if a.cmd == "judge":
        from bench import judge

        d = Path(a.run_dir)
        ids = [c.strip() for c in a.cases.split(",")] if a.cases else None
        doc = judge.judge_run(d, ids, a.pages)
        report.write(d, doc, None, d / "report.html")
        return 0

    if a.cmd == "rescore":
        d = Path(a.run_dir)
        doc = run.rescore(d, edits_renderer=a.edits)
        report.write(d, doc, None, d / "report.html")
        return 0

    if a.cmd == "report":
        d = Path(a.run_dir)
        base = cmp.load(Path(a.baseline)) if a.baseline else None
        print(report.write(d, cmp.load(d), base, d / "report.html"))
        return 0
    return 2


def _baseline(arg: str | None, converter: str, renderer: str) -> dict | None:
    if arg == "none":
        return None
    if arg:
        return cmp.load(Path(arg))
    default = ROOT / "results" / converter.split(":")[0] / "baseline" / renderer.split(":")[0] / "results.json"
    return cmp.load(default) if default.exists() else None


if __name__ == "__main__":
    sys.exit(main())
