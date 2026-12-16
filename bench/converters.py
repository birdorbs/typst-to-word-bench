"""Converters: each turns a case's Typst project into a .docx.

Every converter has the same contract. It gets a fresh copy of the project,
the name of its entry file and the environment from `bench.env` (the corpus's
packages and fonts, the fixed date), runs with its own default settings, and
writes one .docx. Nothing else it does is scored.

`bench converters` lists them. `cmd:<command>` runs any command, with
`{project}`, `{entry}` and `{docx}` replaced; it runs in the project."""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
from pathlib import Path

from bench import env as benv

TIMEOUT = 600


class ToolError(RuntimeError):
    pass


def run(cmd: list[str], log: Path, env: dict | None = None, cwd: Path | None = None,
        timeout: int = TIMEOUT) -> subprocess.CompletedProcess:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env, cwd=cwd)
    except subprocess.TimeoutExpired:
        with log.open("a") as f:
            f.write(f"$ {shlex.join(cmd)}\ntimed out after {timeout}s\n")
        raise ToolError(f"timed out: {Path(cmd[0]).name}")
    except FileNotFoundError:
        raise ToolError(f"{cmd[0]} is not installed")
    with log.open("a") as f:
        f.write(f"$ {shlex.join(cmd)}\n[exit {proc.returncode}]\n{proc.stdout[-20000:]}\n{proc.stderr[-20000:]}\n")
    if proc.returncode != 0:
        raise ToolError(f"{Path(cmd[0]).name} exited {proc.returncode}: {proc.stderr.strip()[-300:]}")
    return proc


def _first_line(cmd: list[str]) -> str:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return "not installed"
    text = (out.stdout or out.stderr).strip()
    return text.splitlines()[0] if text else "unknown"


def _ship_fonts(project: Path) -> None:
    """Quillmark sets a family only from the fonts a quill ships in
    assets/fonts, so the bench's fonts for this case go there: every font
    outside the project the bench gives the case whose family directory in
    corpus/fonts the sources name, Typst's defaults, and each installed
    family the sources name."""
    import re

    from bench import corpus

    def norm(t: str) -> str:
        return re.sub(r"[^a-z0-9]", "", t.lower())

    sources = [project, *benv._packages(project)]
    system = _system_fonts()
    text = norm(" ".join(f.read_text(errors="replace") for r in sources for f in r.rglob("*.typ")))
    dest = project / "assets" / "fonts"
    for d in benv.font_dirs(project):
        if d.resolve().is_relative_to(project.resolve()):
            continue
        for f in d.rglob("*"):
            if f.suffix.lower() not in benv.FONT_SUFFIXES:
                continue
            family_dir = f.parent.name if f.parent != corpus.FONTS else ""
            if d == corpus.FONTS and family_dir not in ("typst",) and norm(family_dir) not in text:
                continue
            dest.mkdir(parents=True, exist_ok=True)
            _link(f, dest / f.name)
    for family, files in system.items():
        if len(norm(family)) >= 5 and norm(family) in text:
            dest.mkdir(parents=True, exist_ok=True)
            for f in files:
                _link(f, dest / f.name)


def _font_files(d: Path) -> set[Path]:
    return {f for f in d.glob("*") if f.suffix.lower() in benv.FONT_SUFFIXES} if d.is_dir() else set()


def _family(f: Path) -> str | None:
    try:
        out = subprocess.run(["fc-scan", "--format", "%{family[0]}\n", str(f)], capture_output=True, text=True,
                             timeout=60).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.splitlines()[0].strip() if out.strip() else None


def _drop_second_builds(fonts: Path, shipped: set[Path]) -> None:
    """Removes each face `quillmark adopt` added of a family the bench already
    shipped, so the quill holds the build every other tool in the run sees.
    Two builds of one family can share their advances and differ in the
    Windows ascent and descent Word lays lines out with, and a renderer
    offered both takes either from one print to the next."""
    families = {_family(f) for f in shipped} - {None}
    for f in _font_files(fonts) - shipped:
        if _family(f) in families:
            f.unlink()


def _link(src: Path, target: Path) -> None:
    if target.exists():
        return
    try:
        os.link(src, target)
    except OSError:
        shutil.copyfile(src, target)


def _system_fonts() -> dict[str, list[Path]]:
    """The machine's installed fonts by family, as fontconfig lists them."""
    try:
        out = subprocess.run(["fc-list", "--format", "%{family[0]}\t%{file}\n"], capture_output=True,
                             text=True, timeout=60).stdout
    except (OSError, subprocess.TimeoutExpired):
        return {}
    fams: dict[str, list[Path]] = {}
    for line in out.splitlines():
        family, _, file = line.partition("\t")
        if file and Path(file).suffix.lower() in benv.FONT_SUFFIXES:
            fams.setdefault(family, []).append(Path(file))
    return fams


class Converter:
    name = ""
    description = ""

    def version(self) -> str:
        raise NotImplementedError

    def convert(self, project: Path, entry: str, docx: Path, log: Path, env: dict) -> None:
        raise NotImplementedError

    def warnings(self, docx: Path) -> dict:
        return {}


class Quillmark(Converter):
    """Quillmark's npm CLI: `quillmark adopt` makes the project a quill where it
    stands, then `quillmark render` writes Word. With a qmcli binary (a
    Quillmark branch under development), qmcli renders instead."""

    name = "quillmark"
    description = "Quillmark (quillmark-docx), through its npm CLI"

    def __init__(self, qmcli: Path | None = None):
        self.qmcli = qmcli

    @staticmethod
    def cli() -> list[str]:
        cmd = os.environ.get("BENCH_QUILLMARK_CMD")
        if cmd:
            return shlex.split(cmd)
        return ["npx", "-y", f"quillmark@{os.environ.get('BENCH_QUILLMARK_NPM', '0.202.0')}"]

    def version(self) -> str:
        if self.qmcli:
            return _first_line([str(self.qmcli), "--version"])
        return _first_line([*self.cli(), "--version"])

    def convert(self, project: Path, entry: str, docx: Path, log: Path, env: dict) -> None:
        if not (project / "Quill.yaml").exists():
            _ship_fonts(project)
            shipped = _font_files(project / "assets" / "fonts")
            run([*self.cli(), "adopt", entry, "--json"], log, env=env, cwd=project)
            _drop_second_builds(project / "assets" / "fonts", shipped)
        render = [str(self.qmcli)] if self.qmcli else [*self.cli()]
        cmd = [*render, "render", str(project), "--today", benv.TODAY.isoformat(), "-o", str(docx), "--json"]
        proc = run(cmd, log, env=env, cwd=project)
        (docx.parent / "render.json").write_text(proc.stdout)
        if not docx.exists():
            raise ToolError("quillmark wrote no .docx")

    def warnings(self, docx: Path) -> dict:
        try:
            data = json.loads((docx.parent / "render.json").read_text())
        except (OSError, json.JSONDecodeError):
            return {}
        codes: dict[str, int] = {}

        def walk(x):
            if isinstance(x, dict):
                c = x.get("code")
                if isinstance(c, str) and str(x.get("severity", "warning")).lower().startswith("warn"):
                    codes[c] = codes.get(c, 0) + 1
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)

        walk(data)
        return codes


class Qmdocx(Converter):
    """qmdocx, the command-line converter on quillmark-docx: a Typst file in,
    a .docx out, with Typst's own flags for root, fonts and packages."""

    name = "qmdocx"
    description = "qmdocx (quillmark-docx), qmdocx main.typ out.docx"

    def version(self) -> str:
        return _first_line(["qmdocx", "--version"])

    def convert(self, project: Path, entry: str, docx: Path, log: Path, env: dict) -> None:
        fonts = [a for d in benv.font_dirs(project) for a in ("--font-path", str(d))]
        run(["qmdocx", "--root", str(project), *fonts, "--package-path", env["TYPST_PACKAGE_PATH"],
             entry, str(docx)], log, env=env, cwd=project)


class Pandoc(Converter):
    """Pandoc's Typst reader, which evaluates the Typst source itself (through
    typst-hs) and writes Pandoc's own Word document."""

    name = "pandoc"
    description = "Pandoc's Typst reader (pandoc -f typst -t docx)"

    def version(self) -> str:
        return _first_line(["pandoc", "--version"])

    def convert(self, project: Path, entry: str, docx: Path, log: Path, env: dict) -> None:
        run(["pandoc", "-f", "typst", "-t", "docx", entry, "-o", str(docx)], log, env=env, cwd=project)


class TypstHtmlPandoc(Converter):
    """Typst's own HTML export, read by Pandoc's HTML reader into Word."""

    name = "typst-html-pandoc"
    description = "Typst's HTML export, then pandoc -f html -t docx"

    def version(self) -> str:
        from importlib.metadata import version as v

        return f"typst-py {v('typst')} + {_first_line(['pandoc', '--version'])}"

    def convert(self, project: Path, entry: str, docx: Path, log: Path, env: dict) -> None:
        import typst

        html = docx.with_suffix(".html")
        try:
            out = typst.compile(
                str(project / entry), root=str(project), format="html",
                font_paths=[str(d) for d in benv.font_dirs(project)],
                package_path=env["TYPST_PACKAGE_PATH"], package_cache_path=env["TYPST_PACKAGE_PATH"],
                timestamp=benv.EPOCH,
            )
        except Exception as e:  # noqa: BLE001
            with log.open("a") as f:
                f.write(f"typst html export: {e}\n")
            raise ToolError(f"typst html export failed: {str(e)[-300:]}")
        html.write_bytes(out)
        run(["pandoc", "-f", "html", "-t", "docx", str(html), "-o", str(docx)], log, env=env, cwd=project)


class Typlite(Converter):
    """Typlite, the converter in Tinymist, with its docx writer."""

    name = "typlite"
    description = "Typlite (Tinymist), typlite main.typ out.docx"

    def version(self) -> str:
        v = os.environ.get("TYPLITE_VERSION")
        return f"typlite {v}" if v else ("typlite" if shutil.which("typlite") else "not installed")

    def convert(self, project: Path, entry: str, docx: Path, log: Path, env: dict) -> None:
        fonts = [a for d in benv.font_dirs(project) for a in ("--font-path", str(d))]
        run(["typlite", "--root", str(project), *fonts, "--package-path", env["TYPST_PACKAGE_PATH"],
             entry, str(docx)], log, env=env, cwd=project)


class Typ2docx(Converter):
    """typ2docx with its bundled pdf2docx engine: the PDF's layout and Pandoc's
    reading of the source, merged."""

    name = "typ2docx"
    description = "typ2docx -e pdf2docx (layout from the PDF, structure from Pandoc)"

    def version(self) -> str:
        v = os.environ.get("TYP2DOCX_VERSION")
        return f"typ2docx {v}" if v else ("typ2docx" if shutil.which("typ2docx") else "not installed")

    def convert(self, project: Path, entry: str, docx: Path, log: Path, env: dict) -> None:
        fonts = [a for d in benv.font_dirs(project) for a in ("--font-path", str(d))]
        run(["typ2docx", entry, "-e", "pdf2docx", "-o", str(docx), "--",
             "--root", str(project), *fonts, "--package-path", env["TYPST_PACKAGE_PATH"]],
            log, env=env, cwd=project)


class Command(Converter):
    name = "cmd"
    description = "any command: {project}, {entry} and {docx} are replaced"

    def __init__(self, template: str):
        self.template = template

    def version(self) -> str:
        return self.template

    def convert(self, project: Path, entry: str, docx: Path, log: Path, env: dict) -> None:
        cmd = self.template.format(project=shlex.quote(str(project)), entry=shlex.quote(entry),
                                   docx=shlex.quote(str(docx)))
        run(["sh", "-c", cmd], log, env=env, cwd=project)


REGISTRY: dict[str, type[Converter]] = {
    c.name: c for c in (Qmdocx, Quillmark, Pandoc, TypstHtmlPandoc, Typlite, Typ2docx)
}


def converter(spec: str, qmcli: Path | None = None) -> Converter:
    if spec.startswith("cmd:"):
        return Command(spec[4:])
    if spec == "quillmark":
        return Quillmark(qmcli)
    if spec in REGISTRY:
        return REGISTRY[spec]()
    raise SystemExit(f"unknown converter {spec}; known: {', '.join(REGISTRY)}, cmd:<command>")
