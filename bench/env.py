"""The environment every converter and renderer runs in, the same for each:
one date for `datetime.today()`, the corpus's packages where Typst looks for
them, and the corpus's fonts where Typst and fontconfig look for them."""

from __future__ import annotations

import datetime as dt
import os
from pathlib import Path

from bench import corpus

TODAY = dt.date(2026, 1, 1)
EPOCH = int(dt.datetime(TODAY.year, TODAY.month, TODAY.day, tzinfo=dt.timezone.utc).timestamp())
FONT_SUFFIXES = (".ttf", ".otf", ".ttc", ".otc")


def font_dirs(project: Path | None) -> list[Path]:
    """The corpus's shared fonts, then each directory holding a font file in
    the project or in a package it imports: a template that ships its fonts
    expects them installed."""
    dirs = [corpus.FONTS] if corpus.FONTS.exists() else []
    if project is not None:
        roots = [project, *_packages(project)]
        dirs += sorted({p.parent for r in roots for p in r.rglob("*") if p.suffix.lower() in FONT_SUFFIXES})
    return dirs


def _packages(root: Path, seen: set | None = None) -> list[Path]:
    seen = set() if seen is None else seen
    out = []
    for f in root.rglob("*.typ"):
        for name, version in corpus.IMPORT.findall(f.read_text(errors="replace")):
            pkg = corpus.PACKAGES / "preview" / name / version
            if pkg in seen or not pkg.exists():
                continue
            seen.add(pkg)
            out += [pkg, *_packages(pkg, seen)]
    return out


def build(project: Path | None, scratch: Path) -> dict[str, str]:
    """Environment variables for a tool run on `project`, with Typst's data and
    cache directories under `scratch` pointing at corpus/packages."""
    scratch.mkdir(parents=True, exist_ok=True)
    for base in ("data", "cache"):
        typst = scratch / base / "typst"
        typst.mkdir(parents=True, exist_ok=True)
        link = typst / "packages"
        if not link.exists():
            link.symlink_to(corpus.PACKAGES.resolve(), target_is_directory=True)
    fonts = font_dirs(project)
    conf = scratch / "fonts.conf"
    body = "\n".join(f"  <dir>{d.resolve()}</dir>" for d in fonts)
    conf.write_text(
        '<?xml version="1.0"?>\n<!DOCTYPE fontconfig SYSTEM "fonts.dtd">\n<fontconfig>\n'
        '  <include ignore_missing="yes">/etc/fonts/fonts.conf</include>\n'
        f"{body}\n  <cachedir>{(scratch / 'fccache').resolve()}</cachedir>\n</fontconfig>\n"
    )
    env = dict(os.environ)
    env |= {
        "SOURCE_DATE_EPOCH": str(EPOCH),
        "XDG_DATA_HOME": str((scratch / "data").resolve()),
        "XDG_CACHE_HOME": str((scratch / "cache").resolve()),
        "TYPST_PACKAGE_PATH": str(corpus.PACKAGES.resolve()),
        "TYPST_PACKAGE_CACHE_PATH": str(corpus.PACKAGES.resolve()),
        "TYPST_FONT_PATHS": os.pathsep.join(str(d.resolve()) for d in fonts),
        "FONTCONFIG_FILE": str(conf.resolve()),
    }
    return env
