"""One run: every selected case through a converter and a renderer, scored."""

from __future__ import annotations

import datetime as dt
import json
import subprocess
import shutil
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bench import converters, corpus, extract, overlay, reference, tools
from bench import env as benv
from bench.metrics import drawings, editability, fonts, layout, structure, visual

METRICS_VERSION = 41
LAYERS = ("content", "placement", "spacing", "breaks", "strict", "structure", "shapes", "paint", "follow", "gaps")
HEADLINES = ("text", "layout", "structure", "editability")
"""The four scores a results table shows. `text` is the content layer,
`layout` the strict layer, `structure` the structure layer, and
`editability` the mean of follow and gaps where a run has them."""
EDITS = ("edited", "inline")


def git_head(repo: Path | None) -> str | None:
    if repo is None:
        return None
    try:
        return subprocess.run(
            ["git", "-c", "safe.directory=*", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
    except (subprocess.CalledProcessError, OSError):
        return None


def run(
    out_dir: Path,
    cases: list[corpus.Case],
    converter_spec: str,
    renderer_spec: str,
    qmcli: Path | None,
    quillmark_repo: Path | None,
    jobs: int,
    progress=print,
    edit: bool = False,
) -> dict:
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    conv = converters.converter(converter_spec, qmcli)
    local = threading.local()

    def rend():
        if not hasattr(local, "r"):
            local.r = tools.renderer(renderer_spec)
        return local.r

    meta = {
        "metrics_version": METRICS_VERSION,
        "converter": converter_spec,
        "converter_version": conv.version(),
        "reference": reference.version(),
        "renderer": renderer_spec,
        "renderer_version": rend().version(),
        "today": benv.TODAY.isoformat(),
        "started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    }
    if converter_spec == "quillmark":
        meta["quillmark_commit"] = git_head(quillmark_repo)

    def convert(case: corpus.Case) -> dict:
        d = out_dir / "cases" / case.id
        d.mkdir(parents=True, exist_ok=True)
        log = d / "log.txt"
        log.write_text("")
        res: dict = {"split": case.split, "spec": case.spec, "issues": case.issues}
        try:
            project = corpus.prepare(case, d / "project", quillmark_repo)
            e = benv.build(project, d / "env")
            if case.source == "quillmark-fixture":
                if not isinstance(conv, converters.Quillmark):
                    raise corpus.InfraError(f"{case.id}: a Quillmark fixture runs only with the quillmark converter")
                _quill_reference(conv, project, d / "ref.pdf", log, e)
            else:
                res["reference_warnings"] = reference.compile_pdf(case, project, d / "ref.pdf")
            conv.convert(project, case.entry, d / "out.docx", log, e)
            if not (d / "out.docx").exists():
                raise converters.ToolError("the converter wrote no .docx")
            if edit:
                editability.insert_paragraphs(d / "out.docx", d / "edited.docx")
                editability.insert_inline(d / "out.docx", d / "inline.docx")
            res["warnings"] = conv.warnings(d / "out.docx")
            res["_fonts"] = Path(e["FONTCONFIG_FILE"])
        except Exception as e:  # noqa: BLE001
            _fail(res, e, log, "convert")
        return res

    def render(case: corpus.Case, res: dict) -> None:
        if res.get("status") == "failed":
            return
        d = out_dir / "cases" / case.id
        try:
            rend().render(case.id, d / "out.docx", d / "out.pdf", d / "log.txt", res.get("_fonts"))
            if edit:
                for kind in EDITS:
                    try:
                        rend().render(f"{case.id}~{kind}", d / f"{kind}.docx", d / f"{kind}.pdf", d / "log.txt", res.get("_fonts"))
                    except Exception as e:  # noqa: BLE001
                        res["edit_error"] = str(e)
        except Exception as e:  # noqa: BLE001
            _fail(res, e, d / "log.txt", "render")

    def score(case: corpus.Case, res: dict) -> dict:
        res.pop("_fonts", None)
        d = out_dir / "cases" / case.id
        if res.get("status") != "failed":
            try:
                ref_pdf, out_pdf = d / "ref.pdf", d / "out.pdf"
                ref_doc, out_doc = extract.read(ref_pdf), extract.read(out_pdf)
                res["layout"] = layout.score(ref_doc, out_doc)
                res["structure"] = structure.score(ref_pdf, d / "out.docx")
                res["visual"] = visual.score(ref_pdf, out_pdf)
                res["drawings"] = drawings.score(ref_pdf, out_pdf)
                res["fonts"] = fonts.compare(ref_pdf, out_pdf)
                try:
                    ed = {}
                    if (d / "edited.pdf").exists():
                        ed |= editability.score(out_pdf, d / "edited.pdf", out_doc, extract.read(d / "edited.pdf"),
                                                editability.has_footnotes(d / "out.docx"),
                                                editability.placed_apart(ref_pdf, ref_doc))
                    if (d / "inline.pdf").exists():
                        ed |= editability.gaps(out_doc, extract.read(d / "inline.pdf"))
                    if ed:
                        res["editability"] = ed
                except Exception as e:  # noqa: BLE001
                    res["edit_error"] = str(e)
                png = d / "pages"
                png.mkdir(exist_ok=True)
                overlay.draw(ref_pdf, out_pdf, ref_doc, out_doc, png)
                res["status"] = "ok"
            except Exception as e:  # noqa: BLE001
                _fail(res, e, d / "log.txt", "score")
        res["scores"] = summarize(res)
        (d / "result.json").write_text(json.dumps(res, indent=1, default=str))
        shutil.rmtree(d / "project", ignore_errors=True)
        return res

    results = {}
    batch = getattr(rend(), "batch", False)
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        converted = dict(zip([c.id for c in cases], pool.map(convert, cases)))
        if batch:
            items = [(c.id, out_dir / "cases" / c.id / "out.docx") for c in cases if converted[c.id].get("status") != "failed"]
            if edit:
                items += [
                    (f"{c.id}~{kind}", out_dir / "cases" / c.id / f"{kind}.docx")
                    for c in cases
                    if converted[c.id].get("status") != "failed"
                    for kind in EDITS
                ]
            status = rend().render_batch(items, out_dir / "render", out_dir / "render.log") if items else {}
            for cid, err in status.items():
                if "~" in cid:
                    base, kind = cid.split("~", 1)
                    if err:
                        converted[base]["edit_error"] = err
                    else:
                        shutil.copyfile(out_dir / "render" / "pdf" / f"{cid}.pdf", out_dir / "cases" / base / f"{kind}.pdf")
                    continue
                res = converted[cid]
                if err:
                    res["status"], res["error"], res["failed_at"] = "failed", err, "render"
                else:
                    shutil.copyfile(out_dir / "render" / "pdf" / f"{cid}.pdf", out_dir / "cases" / cid / "out.pdf")
        else:
            list(pool.map(lambda c: render(c, converted[c.id]), cases))
        for c, res in zip(cases, pool.map(lambda c: score(c, converted[c.id]), cases)):
            results[c.id] = res
            s = res["scores"]
            progress(
                f"{c.id:32} {res['status']:6} "
                + " ".join(f"{k}={'-' if s.get(k) is None else s[k]}" for k in LAYERS)
            )
    meta["renderer_version"] = rend().version()
    meta["finished"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    doc = {"meta": meta, "cases": {k: results[k] for k in sorted(results)}}
    (out_dir / "results.json").write_text(json.dumps(doc, indent=1))
    return doc


def _fail(res: dict, e: Exception, log: Path, stage: str) -> None:
    """A case that does not convert, or that the renderer cannot print, scores
    0 on every layer: a Word file Word cannot save as PDF is a result, not a
    gap in the data. `failed_at` says which step stopped it; `infra` marks a
    failure of the tooling around the case, which compare leaves out."""
    res["status"] = "failed"
    res["failed_at"] = "infra" if isinstance(e, corpus.InfraError) else stage
    res["error"] = str(e)
    with log.open("a") as f:
        f.write(traceback.format_exc())


def redo_edits(d: Path, case_id: str, renderer) -> str | None:
    """Makes the edited and inline copies of the case's out.docx again and has
    `renderer` print them, so a changed out.docx rescores whole."""
    fonts = d / "env" / "fonts.conf"
    try:
        editability.insert_paragraphs(d / "out.docx", d / "edited.docx")
        editability.insert_inline(d / "out.docx", d / "inline.docx")
        for kind in EDITS:
            (d / f"{kind}.pdf").unlink(missing_ok=True)
            renderer.render(f"{case_id}~{kind}", d / f"{kind}.docx", d / f"{kind}.pdf", d / "log.txt",
                            fonts if fonts.exists() else None)
    except Exception as e:  # noqa: BLE001
        return str(e)
    return None


def rescore(run_dir: Path, progress=print, edits_renderer: str | None = None) -> dict:
    """Scores a finished run again from the PDFs and Word files it kept, under
    the current metrics, so runs scored under an older version compare. With
    `edits_renderer`, the edit pass is made and printed again first."""
    path = run_dir / "results.json"
    doc = json.loads(path.read_text())
    renderer = tools.renderer(edits_renderer) if edits_renderer else None
    for cid, res in doc["cases"].items():
        d = run_dir / "cases" / cid
        if not (d / "ref.pdf").exists() or not (d / "out.pdf").exists():
            continue
        edit_error = redo_edits(d, cid, renderer) if renderer and (d / "out.docx").exists() else None
        for k in ("layout", "structure", "visual", "drawings", "fonts", "editability", "edit_error"):
            res.pop(k, None)
        if res.get("failed_at") in ("score", None):
            res["status"] = "ok"
            res.pop("error", None)
            res.pop("failed_at", None)
        try:
            ref_pdf, out_pdf = d / "ref.pdf", d / "out.pdf"
            ref_doc, out_doc = extract.read(ref_pdf), extract.read(out_pdf)
            res["layout"] = layout.score(ref_doc, out_doc)
            res["structure"] = structure.score(ref_pdf, d / "out.docx")
            res["visual"] = visual.score(ref_pdf, out_pdf)
            res["drawings"] = drawings.score(ref_pdf, out_pdf)
            res["fonts"] = fonts.compare(ref_pdf, out_pdf)
            ed = {}
            if (d / "edited.pdf").exists():
                ed |= editability.score(out_pdf, d / "edited.pdf", out_doc, extract.read(d / "edited.pdf"),
                                        editability.has_footnotes(d / "out.docx"),
                                        editability.placed_apart(ref_pdf, ref_doc))
            if (d / "inline.pdf").exists():
                ed |= editability.gaps(out_doc, extract.read(d / "inline.pdf"))
            if ed:
                res["editability"] = ed
            if edit_error:
                res["edit_error"] = edit_error
            (d / "pages").mkdir(exist_ok=True)
            overlay.draw(ref_pdf, out_pdf, ref_doc, out_doc, d / "pages")
        except Exception as e:  # noqa: BLE001
            _fail(res, e, d / "log.txt", "score")
        res["scores"] = summarize(res)
        (d / "result.json").write_text(json.dumps(res, indent=1, default=str))
        progress(f"{cid:32} rescored")
    doc["meta"]["metrics_version"] = METRICS_VERSION
    doc["meta"]["rescored"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    path.write_text(json.dumps(doc, indent=1))
    return doc


def summarize(res: dict) -> dict:
    if res.get("status") != "ok":
        return {k: 0.0 for k in LAYERS} | {"page_ratio": None, "follow": None, "gaps": None} | headlines({})
    lay = res["layout"]
    layers = {
        "content": lay["content"],
        "placement": lay["placement"],
        "spacing": lay["spacing"],
        "breaks": lay["breaks"],
        "strict": lay["strict"],
        "structure": res["structure"]["structure"],
        "paint": res["visual"]["paint"],
        "shapes": (res.get("drawings") or {}).get("shapes"),
        "follow": (res.get("editability") or {}).get("follow"),
        "gaps": (res.get("editability") or {}).get("gaps"),
        "page_ratio": lay["page_ratio"],
    }
    return layers | headlines(layers)


def headlines(layers: dict) -> dict:
    if not layers:
        return {"text": 0.0, "layout": 0.0, "editability": None}
    edit = [layers[k] for k in ("follow", "gaps") if layers.get(k) is not None]
    return {
        "text": layers["content"],
        "layout": layers["strict"],
        "editability": round(sum(edit) / len(edit), 2) if edit else None,
    }


def _quill_reference(conv, quill: Path, pdf: Path, log: Path, env: dict) -> None:
    """A Quillmark fixture's reference: its own render to PDF, which is Typst's."""
    render = [str(conv.qmcli)] if conv.qmcli else conv.cli()
    converters.run([*render, "render", str(quill), "--today", benv.TODAY.isoformat(), "-o", str(pdf)], log, env=env)
