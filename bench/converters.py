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


def font_files(project: Path) -> list[Path]:
    """Every font file the bench gives a case, for a tool that takes fonts
    one file at a time rather than from a directory or fontconfig."""
    return sorted(p for d in benv.font_dirs(project) for p in d.rglob("*") if p.suffix.lower() in benv.FONT_SUFFIXES)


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
            run([*self.cli(), "adopt", entry, "--json"], log, env=env, cwd=project)
        render = [str(self.qmcli)] if self.qmcli else [*self.cli()]
        fonts = [a for f in font_files(project) for a in ("--font", str(f))]
        cmd = [*render, "render", str(project), "--today", benv.TODAY.isoformat(), "-o", str(docx), "--json", *fonts]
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
    c.name: c for c in (Quillmark, Pandoc, TypstHtmlPandoc, Typlite, Typ2docx)
}


def converter(spec: str, qmcli: Path | None = None) -> Converter:
    if spec.startswith("cmd:"):
        return Command(spec[4:])
    if spec == "quillmark":
        return Quillmark(qmcli)
    if spec in REGISTRY:
        return REGISTRY[spec]()
    raise SystemExit(f"unknown converter {spec}; known: {', '.join(REGISTRY)}, cmd:<command>")
