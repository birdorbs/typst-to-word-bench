"""The vision judge: Claude compares each reference page with the same page
of the Word PDF against a fixed rubric. It sees what no measured layer
does, such as a rule on the wrong side of a heading, and it is never the
gate: its score is reported beside the measured layers, with the issues it
names.

Needs the `anthropic` package (`uv pip install -e '.[judge]'`) and
credentials: `ant auth login`, or ANTHROPIC_API_KEY."""

from __future__ import annotations

import base64
import io
import json
from pathlib import Path

from bench.extract import PDFIUM

MODEL = "claude-opus-5-5"
DPI = 100
RUBRIC_VERSION = 1

RUBRIC = """You compare two renderings of one page of a document. Image A is the
reference: the page as Typst typesets it. Image B is the same page after the
document was converted to Word and printed to PDF by a word processor.

The word processor decides its own line and page breaks, so text that wraps
at other words, or a page that ends a few lines earlier or later, is
expected and costs nothing on its own. Judge what a reader of B would call
wrong or missing against A:

- lost: text, numbers, symbols, pictures, rules or fills in A missing from B
- misplaced: elements in another place, alignment, column or order
- styling: changed weight, italics, small caps, case, size, colour or font family
- spacing: gaps between blocks or lines clearly unlike A's
- structure: lists, tables or equations broken apart or merged
- extra: anything in B that A does not have

Score 100 when a reader would accept B as the same page, 0 when B is
unusable as that page. List each problem you see once, most serious first."""

SCHEMA = {
    "type": "object",
    "properties": {
        "score": {"type": "integer"},
        "issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "kind": {
                        "type": "string",
                        "enum": ["lost", "misplaced", "styling", "spacing", "structure", "extra"],
                    },
                    "severity": {"type": "string", "enum": ["minor", "major", "critical"]},
                    "description": {"type": "string"},
                },
                "required": ["kind", "severity", "description"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["score", "issues"],
    "additionalProperties": False,
}


def _page_png(pdf: Path, index: int) -> str | None:
    import pypdfium2 as pdfium

    with PDFIUM:
        doc = pdfium.PdfDocument(str(pdf))
        try:
            if index >= len(doc):
                return None
            img = doc[index].render(scale=DPI / 72).to_pil().convert("RGB")
        finally:
            doc.close()
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return base64.standard_b64encode(buf.getvalue()).decode()


def judge_page(client, ref_pdf: Path, out_pdf: Path, index: int) -> dict:
    a = _page_png(ref_pdf, index)
    b = _page_png(out_pdf, index)
    if a is None:
        return {"page": index + 1, "score": None, "issues": []}
    if b is None:
        return {
            "page": index + 1,
            "score": 0,
            "issues": [{"kind": "lost", "severity": "critical", "description": "B has no such page"}],
        }
    content = [
        {"type": "text", "text": "Image A (reference):"},
        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": a}},
        {"type": "text", "text": "Image B (converted):"},
        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": b}},
    ]
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=8000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=RUBRIC,
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}},
        messages=[{"role": "user", "content": content}],
    )
    if response.stop_reason == "refusal":
        return {"page": index + 1, "score": None, "issues": [], "error": "refused"}
    text = next((blk.text for blk in response.content if blk.type == "text"), "{}")
    data = json.loads(text)
    data["page"] = index + 1
    data["score"] = max(0, min(100, int(data.get("score", 0))))
    return data


def judge_run(run_dir: Path, case_ids: list[str] | None, pages: int, progress=print) -> dict:
    import anthropic

    client = anthropic.Anthropic()
    results_path = run_dir / "results.json"
    doc = json.loads(results_path.read_text())
    for cid, res in doc["cases"].items():
        if case_ids and cid not in case_ids:
            continue
        if res.get("status") != "ok":
            continue
        d = run_dir / "cases" / cid
        n = min(pages, res["layout"]["pages_ref"])
        verdicts = []
        for i in range(n):
            try:
                verdicts.append(judge_page(client, d / "ref.pdf", d / "out.pdf", i))
            except anthropic.APIStatusError as e:
                verdicts.append({"page": i + 1, "score": None, "issues": [], "error": str(e)[:200]})
        scored = [v["score"] for v in verdicts if v.get("score") is not None]
        res["judge"] = {"model": MODEL, "rubric": RUBRIC_VERSION, "pages": verdicts}
        res["scores"]["judge"] = round(sum(scored) / len(scored), 1) if scored else None
        (d / "judge.json").write_text(json.dumps(res["judge"], indent=1))
        progress(f"{cid:32} judge={res['scores']['judge']}")
    results_path.write_text(json.dumps(doc, indent=1))
    return doc
