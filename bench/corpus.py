"""The corpus: cases read from corpus/corpus.toml, with Universe versions
pinned by corpus/corpus.lock.toml.

Every case a converter sees is a plain Typst project: a directory with an
entry file, the Typst Universe packages it imports under corpus/packages, and
the fonts it names under corpus/fonts. No converter's own tooling lays a case
out, so every converter starts from the same files.

`vendor` builds those projects from Typst Universe once; they are committed,
so a run needs no network."""

from __future__ import annotations

import io
import json
import re
import shutil
import tarfile
import tomllib
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus" / "corpus.toml"
LOCK = ROOT / "corpus" / "corpus.lock.toml"
PROJECTS = ROOT / "corpus" / "projects"
PACKAGES = ROOT / "corpus" / "packages"
FONTS = ROOT / "corpus" / "fonts"

UNIVERSE = "https://packages.typst.org/preview"
GOOGLE_FONTS = "https://raw.githubusercontent.com/google/fonts/main"
IMPORT = re.compile(r"@preview/([a-z0-9][a-z0-9-]*):(\d+\.\d+\.\d+)")


@dataclass
class Case:
    id: str
    source: str
    split: str
    package: str | None = None
    version: str | None = None
    path: str | None = None
    issues: list[int] = field(default_factory=list)
    excluded: str | None = None
    renderer_limited: dict[str, list[str]] = field(default_factory=dict)

    @property
    def spec(self) -> str:
        if self.source == "universe":
            return f"@preview/{self.package}:{self.version}" if self.version else f"@preview/{self.package}"
        if self.source == "local":
            return self.path
        return f"quillmark-fixture:{self.path}"

    @property
    def project(self) -> Path | None:
        """The committed Typst project; None for a Quillmark fixture, which
        lives in a Quillmark checkout."""
        if self.source == "universe":
            return PROJECTS / self.id
        if self.source == "local":
            return ROOT / self.path
        return None

    @property
    def entry(self) -> str:
        """The project's main file, relative to the project: a Universe
        template's own entrypoint, else main.typ."""
        if self.source == "universe" and self.version:
            manifest = PACKAGES / "preview" / self.package / self.version / "typst.toml"
            if manifest.exists():
                return tomllib.loads(manifest.read_text()).get("template", {}).get("entrypoint", "main.typ")
        return "main.typ"


def load(select: str | None = None) -> list[Case]:
    cases = [Case(**c) for c in tomllib.loads(CORPUS.read_text())["case"]]
    lock = tomllib.loads(LOCK.read_text()).get("version", {}) if LOCK.exists() else {}
    for c in cases:
        if c.source == "universe" and not c.version:
            c.version = lock.get(c.id) or None
    return filter_cases(cases, select)


def filter_cases(cases: list[Case], select: str | None) -> list[Case]:
    """`select` is a comma list of split names, source names, case ids, or
    `all`; the default is the tuning split. `all` leaves out the quillmark
    split, which only Quillmark's converter can run."""
    if not select:
        select = "tuning"
    if select == "all":
        return [c for c in cases if c.excluded is None and c.split != "quillmark"]
    keys = {s.strip() for s in select.split(",") if s.strip()}
    picked = [
        c
        for c in cases
        if c.id in keys
        or c.excluded is None
        and (
            c.split in keys
            or c.source in keys
            or (c.issues and any(f"#{i}" in keys for i in c.issues))
        )
    ]
    unknown = keys - {c.id for c in cases} - {c.split for c in cases} - {c.source for c in cases}
    unknown = {k for k in unknown if not k.startswith("#")}
    if unknown:
        raise SystemExit(f"unknown cases: {', '.join(sorted(unknown))}")
    return picked


class InfraError(RuntimeError):
    """The tooling around the case failed (a missing project, a fetch), not
    the export under test; compare leaves such a case out instead of scoring
    it 0."""


def prepare(case: Case, dest: Path, quillmark_repo: Path | None) -> Path:
    """A fresh copy of the case's project in `dest`, so a converter that
    writes beside its input cannot change what the next one reads."""
    if dest.exists():
        shutil.rmtree(dest)
    if case.source == "quillmark-fixture":
        if quillmark_repo is None:
            raise InfraError(f"{case.id}: needs --quillmark-repo")
        src = quillmark_repo / "crates" / "fixtures" / "resources" / "quills" / case.path
    else:
        src = case.project
        if src is None or not (src / case.entry).exists():
            raise InfraError(f"{case.id}: no project at {src}; run `bench vendor`")
    shutil.copytree(src, dest)
    return dest


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "typst-to-word-bench"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def _fetch_package(name: str, version: str) -> Path:
    dest = PACKAGES / "preview" / name / version
    if (dest / "typst.toml").exists():
        return dest
    data = _get(f"{UNIVERSE}/{name}-{version}.tar.gz")
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        tar.extractall(dest, filter="data")
    return dest


def _imports(root: Path) -> set[tuple[str, str]]:
    found = set()
    for f in root.rglob("*.typ"):
        found |= set(IMPORT.findall(f.read_text(errors="replace")))
    return found


def _vendor_imports(root: Path, seen: set[tuple[str, str]]) -> None:
    for name, version in sorted(_imports(root) - seen):
        seen.add((name, version))
        try:
            pkg = _fetch_package(name, version)
        except OSError:
            continue
        _vendor_imports(pkg, seen)


def _template_manifest(name: str, version: str) -> dict:
    return tomllib.loads((PACKAGES / "preview" / name / version / "typst.toml").read_text())


def vendor(select: str | None = None, progress=print) -> dict:
    """Lays out each selected Universe case as a project under
    corpus/projects/<id>: the template directory as `typst init` copies it,
    every package it imports under corpus/packages, and each font family the
    reference compile cannot find fetched from Google Fonts into corpus/fonts.
    A case already laid out is kept."""
    from bench import reference

    report = {"vendored": [], "kept": [], "failed": {}, "fonts": {}, "missing_fonts": {}}
    for case in load(select or "all"):
        if case.source != "universe":
            continue
        if not case.version:
            report["failed"][case.id] = "no pinned version; run `bench lock`"
            continue
        dest = PROJECTS / case.id
        try:
            if (dest / case.entry).exists():
                report["kept"].append(case.id)
            else:
                pkg = _fetch_package(case.package, case.version)
                tmpl = _template_manifest(case.package, case.version).get("template")
                if not tmpl:
                    raise InfraError(f"{case.spec} is not a template")
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(pkg / tmpl.get("path", "template"), dest)
                report["vendored"].append(case.id)
            _vendor_imports(dest, set())
            missing = reference.missing_fonts(case)
            for family in missing:
                got = _fetch_google_font(family)
                if got:
                    report["fonts"][family] = got
                else:
                    report["missing_fonts"].setdefault(family, []).append(case.id)
        except Exception as e:  # noqa: BLE001
            report["failed"][case.id] = str(e)[-300:]
        progress(f"{case.id:32} {'failed' if case.id in report['failed'] else 'ok'}")
    return report


def _fetch_google_font(family: str) -> list[str] | None:
    """The family's files from the Google Fonts repository, or None when it
    has no such family."""
    slug = re.sub(r"[^a-z0-9]", "", family.lower())
    dest = FONTS / slug
    if dest.exists() and any(dest.iterdir()):
        return sorted(p.name for p in dest.iterdir())
    for licence in ("ofl", "apache", "ufl"):
        try:
            meta = _get(f"{GOOGLE_FONTS}/{licence}/{slug}/METADATA.pb").decode()
        except OSError:
            continue
        files = sorted(set(re.findall(r'filename: "([^"]+)"', meta)))
        dest.mkdir(parents=True, exist_ok=True)
        for f in files:
            (dest / f).write_bytes(_get(f"{GOOGLE_FONTS}/{licence}/{slug}/{f}"))
        for extra in ("OFL.txt", "LICENSE.txt"):
            try:
                (dest / extra).write_bytes(_get(f"{GOOGLE_FONTS}/{licence}/{slug}/{extra}"))
            except OSError:
                pass
        return files
    return None


def lock() -> dict:
    """Pins each unpinned Universe case to the newest version Typst Universe
    lists, and writes corpus.lock.toml."""
    cases = [Case(**c) for c in tomllib.loads(CORPUS.read_text())["case"]]
    old = tomllib.loads(LOCK.read_text()).get("version", {}) if LOCK.exists() else {}
    pinned, failed = dict(old), {}
    todo = [c for c in cases if c.source == "universe" and not c.version and c.id not in pinned and not c.excluded]
    if todo:
        index = json.loads(_get(f"{UNIVERSE}/index.json"))
        newest: dict[str, str] = {}
        for p in index:
            v = p["version"]
            if p["name"] not in newest or _vkey(v) > _vkey(newest[p["name"]]):
                newest[p["name"]] = v
        for c in todo:
            if c.package in newest:
                pinned[c.id] = newest[c.package]
            else:
                failed[c.id] = f"Typst Universe has no package named {c.package}"
    lines = [
        "# Written by `bench lock`: the version each unpinned Universe case was resolved to.",
        "[version]",
        *(f'{k} = "{v}"' for k, v in sorted(pinned.items())),
        "",
    ]
    LOCK.write_text("\n".join(lines))
    return {"pinned": pinned, "failed": failed}


def _vkey(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in v.split(".") if x.isdigit())
