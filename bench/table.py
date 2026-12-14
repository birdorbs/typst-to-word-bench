"""The results table: several converters' runs over the same cases and
renderer, side by side on the four headline scores."""

from __future__ import annotations

import statistics

from bench.run import HEADLINES

LABELS = {
    "text": "Text",
    "layout": "Layout",
    "structure": "Structure",
    "editability": "Editability",
}
QUESTIONS = {
    "text": "the reference's words found in Word's PDF",
    "layout": "words on the same page within 3% of the page diagonal of their Typst place",
    "structure": "headings, lists, tables, equations, links and footnotes kept as Word's own",
    "editability": "drawings that move with their text, and word gaps that keep their width, after typing",
}


def _score(case: dict, key: str) -> float | None:
    if case.get("status") != "ok":
        return 0.0
    return case.get("scores", {}).get(key)


def _common(docs: list[dict], select: str | None) -> list[str]:
    ids = None
    for d in docs:
        here = {k for k, c in d["cases"].items() if c.get("failed_at") != "infra"}
        ids = here if ids is None else ids & here
    ids = sorted(ids or [])
    if select:
        keep = {s.strip() for s in select.split(",")}
        ids = [i for i in ids if i in keep or docs[0]["cases"][i].get("split") in keep]
    return ids


def _fmt(v) -> str:
    return "–" if v is None else f"{v:.0f}"


def markdown(docs: list[dict], select: str | None = None) -> str:
    ids = _common(docs, select)
    names = [d["meta"]["converter"] for d in docs]
    out = []
    renderers = sorted({d["meta"].get("renderer_version", d["meta"]["renderer"]) for d in docs})
    out.append(f"{len(ids)} cases, printed by {'; '.join(renderers)}. "
               f"Medians over the cases; a case a converter could not convert scores 0.")
    out.append("")
    out.append("| Converter | Converted | " + " | ".join(LABELS[k] for k in HEADLINES) + " | Same page count |")
    out.append("|---" * (len(HEADLINES) + 3) + "|")
    for d, name in zip(docs, names):
        cases = [d["cases"][i] for i in ids]
        ok = sum(1 for c in cases if c.get("status") == "ok")
        row = [f"{name}", f"{ok}/{len(cases)}"]
        for k in HEADLINES:
            vals = [v for v in (_score(c, k) for c in cases) if v is not None]
            row.append(_fmt(statistics.median(vals)) if vals else "–")
        pages = [c["scores"].get("page_ratio") for c in cases if c.get("status") == "ok"]
        same = sum(1 for p in pages if p == 1)
        row.append(f"{same}/{len(cases)}")
        out.append("| " + " | ".join(row) + " |")
    out.append("")
    out.append("The same scores over only the cases each converter converted, so a converter that refuses what it cannot do is not drowned by its refusals. The cases differ from row to row, so read this beside the table above, not alone.")
    out.append("")
    out.append("| Converter | Cases | " + " | ".join(LABELS[k] for k in HEADLINES) + " |")
    out.append("|---" * (len(HEADLINES) + 2) + "|")
    for d, name in zip(docs, names):
        cases = [d["cases"][i] for i in ids if d["cases"][i].get("status") == "ok"]
        row = [name, str(len(cases))]
        for k in HEADLINES:
            vals = [v for v in (_score(c, k) for c in cases) if v is not None]
            row.append(_fmt(statistics.median(vals)) if vals else "–")
        out.append("| " + " | ".join(row) + " |")
    out.append("")
    out.append("| Score | What it measures |")
    out.append("|---|---|")
    for k in HEADLINES:
        out.append(f"| {LABELS[k]} | {QUESTIONS[k]} |")
    out.append("")
    out.append("Versions: " + "; ".join(f"{n} {d['meta'].get('converter_version', '')}".strip() for d, n in zip(docs, names))
               + f". Reference: {docs[0]['meta'].get('reference', 'Typst')}.")
    for k in HEADLINES:
        out.append("")
        out.append(f"### {LABELS[k]} by case")
        out.append("")
        out.append("| Case | " + " | ".join(names) + " |")
        out.append("|---" * (len(names) + 1) + "|")
        for i in ids:
            vals = [_score(d["cases"][i], k) for d in docs]
            best = max((v for v in vals if v is not None), default=None)
            cells = [(f"**{_fmt(v)}**" if v is not None and v == best and best > 0 else _fmt(v)) for v in vals]
            out.append(f"| {i} | " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"
