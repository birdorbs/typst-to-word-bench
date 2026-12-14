"""The reference PDF: Typst's own compile of the case's project, by the Typst
release pinned in pyproject.toml, with the corpus's packages and fonts and the
bench's fixed date. Every converter is scored against this one PDF."""

from __future__ import annotations

from pathlib import Path

import typst

from bench import corpus, env


def version() -> str:
    return f"typst-py {_dist_version()}"


def _dist_version() -> str:
    from importlib.metadata import version as v

    return v("typst")


def compile_pdf(case: corpus.Case, project: Path, pdf: Path) -> list[str]:
    """Writes the reference PDF, tagged, and returns Typst's warnings."""
    out, warnings = typst.compile_with_warnings(
        str(project / case.entry),
        root=str(project),
        font_paths=[str(d) for d in env.font_dirs(project)],
        package_path=str(corpus.PACKAGES),
        package_cache_path=str(corpus.PACKAGES),
        timestamp=env.EPOCH,
        pdf_tags=True,
    )
    pdf.write_bytes(out)
    return [str(w.message if hasattr(w, "message") else w) for w in warnings]


def missing_fonts(case: corpus.Case) -> list[str]:
    """Families the case names that no font on hand provides, from Typst's
    `unknown font family` warnings."""
    try:
        _, warnings = typst.compile_with_warnings(
            str(case.project / case.entry),
            root=str(case.project),
            font_paths=[str(d) for d in env.font_dirs(case.project)],
            package_path=str(corpus.PACKAGES),
            package_cache_path=str(corpus.PACKAGES),
            timestamp=env.EPOCH,
        )
    except typst.TypstError:
        return []
    out = []
    for w in warnings:
        text = str(getattr(w, "message", w))
        if "unknown font family" in text:
            out.append(text.split(":", 1)[1].strip().strip("'\""))
    return sorted(set(out))

