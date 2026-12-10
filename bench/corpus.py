"""The corpus: cases read from corpus/corpus.toml, with Universe versions
pinned by corpus/corpus.lock.toml, and each case laid out as a Typst project
in the work directory."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import threading
import time
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus" / "corpus.toml"
LOCK = ROOT / "corpus" / "corpus.lock.toml"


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


def load(select: str | None = None) -> list[Case]:
    cases = [Case(**c) for c in tomllib.loads(CORPUS.read_text())["case"]]
    lock = tomllib.loads(LOCK.read_text()).get("version", {}) if LOCK.exists() else {}
    for c in cases:
        if c.source == "universe" and not c.version:
            c.version = lock.get(c.id) or None
    return filter_cases(cases, select)


def filter_cases(cases: list[Case], select: str | None) -> list[Case]:
    """`select` is a comma list of split names, source names, case ids, or
    `all`; the default is the tuning split."""
    if not select:
        select = "tuning"
    if select == "all":
        return [c for c in cases if c.excluded is None]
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


ADOPT = threading.Lock()
"""npx installs its package on first use, and two installs at once break each
other, so adopt runs one at a time."""


def quillmark_cli() -> list[str]:
    """The `quillmark` npm CLI that adopts a Universe template, pinned.
    BENCH_QUILLMARK_CMD names an installed one instead."""
    cmd = os.environ.get("BENCH_QUILLMARK_CMD")
    if cmd:
        return cmd.split()
    return ["npx", "-y", f"quillmark@{os.environ.get('BENCH_QUILLMARK_NPM', '0.201.0')}"]


ADOPT_TRIES = 3


class InfraError(RuntimeError):
    """The tooling around the case failed (fetching, npm), not the export
    under test; compare leaves such a case out instead of scoring it 0."""


def _adopt(case_id: str, args: list[str], **kw) -> subprocess.CompletedProcess:
    for attempt in range(ADOPT_TRIES):
        if attempt:
            time.sleep(5 * 3**attempt)
        with ADOPT:
            proc = subprocess.run([*quillmark_cli(), "adopt", *args], capture_output=True, text=True, **kw)
        if proc.returncode == 0:
            return proc
    raise InfraError(f"{case_id}: adopt failed {ADOPT_TRIES} times: {proc.stderr.strip()[-400:]}")


def prepare(case: Case, work: Path, quillmark_repo: Path | None) -> Path:
    """The case's project as a quill directory, laid out once under `work`."""
    dest = work / "cases" / case.id / (case.version or "fixture")
    marker = dest / ".ready"
    if marker.exists():
        return dest / "quill"
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    quill = dest / "quill"
    if case.source == "universe":
        if not case.version:
            raise RuntimeError(f"{case.id}: no pinned version; run `bench lock` first")
        proc = _adopt(case.id, [case.spec, "-o", str(quill), "--json"])
        (dest / "adopt.json").write_text(proc.stdout)
        (dest / "adopt.stderr").write_text(proc.stderr)
    elif case.source == "local":
        shutil.copytree(ROOT / case.path, quill)
        proc = _adopt(case.id, ["main.typ", "--json"], cwd=quill)
        (dest / "adopt.json").write_text(proc.stdout)
    elif case.source == "quillmark-fixture":
        if quillmark_repo is None:
            raise RuntimeError(f"{case.id}: needs --quillmark-repo")
        src = quillmark_repo / "crates" / "fixtures" / "resources" / "quills" / case.path
        shutil.copytree(src, quill)
    else:
        raise RuntimeError(f"{case.id}: unknown source {case.source}")
    marker.write_text("")
    return quill


def lock(work: Path) -> dict:
    """Resolves each unpinned Universe case to the version `adopt` lays out
    today, and writes corpus.lock.toml. Cases that do not adopt are listed,
    not pinned."""
    cases = [Case(**c) for c in tomllib.loads(CORPUS.read_text())["case"]]
    old = tomllib.loads(LOCK.read_text()).get("version", {}) if LOCK.exists() else {}
    pinned, failed = dict(old), {}
    for c in cases:
        if c.source != "universe" or c.version or c.id in pinned or c.excluded:
            continue
        tmp = work / "lock" / c.id
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.parent.mkdir(parents=True, exist_ok=True)
        try:
            proc = _adopt(c.id, [c.spec, "-o", str(tmp), "--json"])
        except InfraError as e:
            failed[c.id] = str(e)[-300:]
            continue
        version = _version_from(tmp, proc.stdout, c.package)
        if version:
            pinned[c.id] = version
        else:
            failed[c.id] = (proc.stderr or proc.stdout).strip()[-300:]
    lines = [
        "# Written by `bench lock`: the version each unpinned Universe case was resolved to.",
        "[version]",
        *(f'{k} = "{v}"' for k, v in sorted(pinned.items())),
        "",
    ]
    LOCK.write_text("\n".join(lines))
    return {"pinned": pinned, "failed": failed}


def _version_from(quill: Path, report: str, name: str) -> str | None:
    """The template version `adopt` laid out: named in its report, else the
    package directory it vendored."""
    m = re.search(rf"@preview/{re.escape(name)}:(\d+\.\d+\.\d+)", report)
    if m:
        return m.group(1)
    versions = sorted(
        (p.name for p in (quill / "packages" / "preview" / name).glob("*") if p.is_dir()),
        key=lambda v: tuple(int(x) for x in v.split(".") if x.isdigit()),
    )
    return versions[-1] if versions else None
