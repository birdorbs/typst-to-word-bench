"""Renderers, which print a .docx to PDF the way a Word user would.

A renderer is `libreoffice`; `word`, the Word for Mac batch script in
renderers/word_mac.py; `batch:<command>`, any command with that script's
contract (see `BatchCommand`); `cmd:<command>` with `{docx}`, `{pdf}` and
`{case}` replaced, one file per call; or `pdfdir:<dir>`, which reads
`<dir>/<case id>.pdf` that something else printed."""

from __future__ import annotations

import os
import re
import shlex
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

TIMEOUT = 600


class ToolError(RuntimeError):
    pass


def _run(cmd: list[str], log: Path, timeout: int = TIMEOUT, env=None) -> None:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        log.write_text(f"$ {shlex.join(cmd)}\ntimed out after {timeout}s\n")
        raise ToolError(f"timed out: {cmd[0]}")
    with log.open("a") as f:
        f.write(f"$ {shlex.join(cmd)}\n[exit {proc.returncode}]\n{proc.stdout}\n{proc.stderr}\n")
    if proc.returncode != 0:
        raise ToolError(f"{Path(cmd[0]).name} exited {proc.returncode}: {proc.stderr.strip()[-300:]}")


class LibreOffice:
    """LibreOffice's PDF export drops the blank pages an odd- or even-page
    section break inserts unless told not to; Word prints them. Told not to,
    it also prints a blank page where a section restarts numbering at an odd
    number on an even page, which Word does not, so blank pages are kept
    only for a document with an odd- or even-page section break."""

    name = "libreoffice"
    FILTER = "pdf:writer_pdf_Export"
    KEEP_BLANKS = 'pdf:writer_pdf_Export:{"IsSkipEmptyPages":{"type":"boolean","value":"false"}}'
    PARITY_BREAK = re.compile(rb'<w:type w:val="(odd|even)Page"')
    EMBEDDED = re.compile(rb'<w:font w:name="([^"]+)">(?:(?!</w:font>).)*?<w:embed', re.S)

    def __init__(self):
        self.binary = shutil.which("soffice") or shutil.which("libreoffice")
        if not self.binary:
            raise SystemExit("the libreoffice renderer needs soffice on PATH")
        self.profile = Path(tempfile.mkdtemp(prefix="bench-lo-"))

    def version(self) -> str:
        out = subprocess.run([self.binary, "--version"], capture_output=True, text=True).stdout.strip()
        return f"{out}, blank pages kept after odd/even-page breaks, embedded faces over installed ones"

    def render(self, case_id: str, docx: Path, pdf: Path, log: Path, fonts: Path | None) -> None:
        outdir = pdf.parent / "lo"
        outdir.mkdir(exist_ok=True)
        env = dict(os.environ)
        if fonts is not None:
            env["FONTCONFIG_FILE"] = str(fonts)
        embedded = self._embedded(docx)
        if embedded:
            env["FONTCONFIG_FILE"] = str(self._hiding(embedded, fonts, outdir / f"{docx.stem}.fonts.conf"))
        _run(
            [
                self.binary,
                "--headless",
                f"-env:UserInstallation=file://{self.profile}",
                "--convert-to",
                self.KEEP_BLANKS if self._parity_breaks(docx) else self.FILTER,
                "--outdir",
                str(outdir),
                str(docx),
            ],
            log,
            env=env,
        )
        produced = outdir / (docx.stem + ".pdf")
        if not produced.exists() or produced.stat().st_size == 0:
            raise ToolError("LibreOffice did not convert the Word file")
        produced.replace(pdf)

    @classmethod
    def _embedded(cls, docx: Path) -> list[str]:
        try:
            with zipfile.ZipFile(docx) as z:
                table = z.read("word/fontTable.xml")
        except (zipfile.BadZipFile, KeyError):
            return []
        return sorted({m.decode("utf-8", "replace") for m in cls.EMBEDDED.findall(table)})

    @staticmethod
    def _hiding(families: list[str], fonts: Path | None, conf: Path) -> Path:
        """A fontconfig file over `fonts` (the system's when None) in which no
        installed face of `families` is listed."""
        from xml.sax.saxutils import escape

        base = fonts.resolve() if fonts is not None else Path(os.environ.get("FONTCONFIG_FILE", "/etc/fonts/fonts.conf"))
        rejects = "".join(
            f'    <rejectfont><pattern><patelt name="family"><string>{escape(f)}</string></patelt></pattern></rejectfont>\n'
            for f in families
        )
        conf.write_text(
            '<?xml version="1.0"?>\n<!DOCTYPE fontconfig SYSTEM "fonts.dtd">\n<fontconfig>\n'
            f'  <include ignore_missing="yes">{escape(str(base))}</include>\n'
            f"  <selectfont>\n{rejects}  </selectfont>\n</fontconfig>\n"
        )
        return conf

    def _parity_breaks(self, docx: Path) -> bool:
        try:
            with zipfile.ZipFile(docx) as z:
                return bool(self.PARITY_BREAK.search(z.read("word/document.xml")))
        except (zipfile.BadZipFile, KeyError):
            return False


class CommandRenderer:
    def __init__(self, template: str):
        self.template = template
        self.name = "cmd"

    def version(self) -> str:
        return self.template

    def render(self, case_id: str, docx: Path, pdf: Path, log: Path, fonts: Path | None) -> None:
        _run(["sh", "-c", self.template.format(docx=docx, pdf=pdf, case=case_id)], log)
        if not pdf.exists():
            raise ToolError("the renderer wrote no PDF")


class PdfDir:
    def __init__(self, directory: str):
        self.dir = Path(directory)
        self.name = "pdfdir"

    def version(self) -> str:
        return str(self.dir)

    def render(self, case_id: str, docx: Path, pdf: Path, log: Path, fonts: Path | None) -> None:
        src = self.dir / f"{case_id}.pdf"
        if not src.exists():
            raise ToolError(f"no {src}")
        shutil.copyfile(src, pdf)


class BatchCommand:
    """A renderer that prints many files in one call, as Word does best:
    `<command> FILE.docx... --out DIR` writes DIR/<stem>.pdf for each, and
    may write DIR/word-manifest.json with the renderer's version and a status
    per file. Exit 0 is all printed, 1 some, anything else none."""

    batch = True

    def __init__(self, command: list[str], name: str):
        self.command = command
        self.name = name
        self.manifest: dict = {}

    def version(self) -> str:
        v = self.manifest.get("word_version")
        return f"Word {v}" if v else self.name

    def render_batch(self, items: list[tuple[str, Path]], outdir: Path, log: Path) -> dict[str, str | None]:
        """Prints every (case id, docx) pair; the error per case id, None for
        a case that printed."""
        stage = outdir / "in"
        stage.mkdir(parents=True, exist_ok=True)
        files = []
        for cid, docx in items:
            dst = stage / f"{cid}.docx"
            shutil.copyfile(docx, dst)
            files.append(str(dst))
        pdfs = outdir / "pdf"
        pdfs.mkdir(exist_ok=True)
        proc = subprocess.run([*self.command, *files, "--out", str(pdfs)], capture_output=True, text=True)
        log.write_text(f"[exit {proc.returncode}]\n{proc.stdout}\n{proc.stderr}\n")
        mf = pdfs / "word-manifest.json"
        if mf.exists():
            import json

            self.manifest = json.loads(mf.read_text())
        if proc.returncode not in (0, 1):
            return {cid: f"renderer exited {proc.returncode}: {proc.stderr.strip()[-300:]}" for cid, _ in items}
        status = {}
        per_file = self.manifest.get("files", {}) if isinstance(self.manifest.get("files"), dict) else {}
        for cid, _ in items:
            pdf = pdfs / f"{cid}.pdf"
            if pdf.exists() and pdf.stat().st_size > 0:
                status[cid] = None
            else:
                entry = per_file.get(f"{cid}.docx") or per_file.get(cid) or {}
                status[cid] = (entry.get("error") if isinstance(entry, dict) else None) or "no PDF written"
        return status


def renderer(spec: str):
    if spec == "word":
        script = Path(__file__).resolve().parent.parent / "renderers" / "word_mac.py"
        return BatchCommand(["python3", str(script)], "word")
    if spec.startswith("batch:"):
        return BatchCommand(shlex.split(spec[6:]), "batch")
    if spec == "libreoffice":
        return LibreOffice()
    if spec.startswith("cmd:"):
        return CommandRenderer(spec[4:])
    if spec.startswith("pdfdir:"):
        return PdfDir(spec[7:])
    raise SystemExit(f"unknown renderer {spec}")
