#!/usr/bin/env python3
"""Render .docx files to PDF through Microsoft Word for Mac, unattended.

    renderers/word_mac.py [options] INPUT... --out DIR

INPUT is a .docx file or a folder (its *.docx files, not recursive). For each
input NAME.docx this writes DIR/NAME.pdf, and it always writes
DIR/word-manifest.json with the Word and macOS versions and, under "files",
one record per input file name (NAME.docx): status (ok / failed), page count,
seconds, and the error or the text of any dialog Word raised. This is the
batch contract `bench run --renderer word` uses (see bench/tools.py).

Needs macOS, Microsoft Word, and Automation permission for whatever runs it
(Terminal, an IDE, an agent) to control Word and System Events; macOS asks
once. poppler's pdfinfo is used for page counts when present.

How it works, and why:
  * Word for Mac is sandboxed. It can read a file handed to it by
    LaunchServices (`open -a`), anywhere, but it can only write into folders it
    was granted. So every PDF is saved into one fixed STAGE folder (--stage,
    $WORD_STAGE_DIR, or .word-stage at the repo root) and moved to DIR. If
    Word ever asks to grant access to that folder, grant it once.
  * Each input is copied to a private temp name before opening, so the
    document name is unique and never clashes with a document of yours.
  * Every AppleScript call has a hard timeout. While waiting, Word's windows
    are checked for dialogs (repair prompts, Grant File Access, conversion
    prompts). A dialog is recorded in the manifest and dismissed with
    Cancel/No/OK, and that file is reported as failed.
  * If Word stops answering, it is force-quit and relaunched, but only when it
    had no documents open before the run (or with --allow-restart), so a run
    never throws away a document someone is editing.
  * A lock file serializes runs, so several callers can share one Word.
  * Word is restarted before each case (--no-restart-per-case turns this
    off). Word for Mac keeps the fonts of earlier documents for the rest of a
    session, so a later document that embeds the same family is printed with
    the earlier document's glyphs and widths. A case is the part of the file
    name before "~", so CASE.docx, CASE~edited.docx and CASE~inline.docx share
    one session. Like the hang restart, this happens only when Word had no
    documents open before the run (or with --allow-restart).

Exit status: 0 when every file rendered, 1 when any failed, 2 on bad usage or
when Word cannot be driven at all.
"""
import argparse
import datetime as dt
import fcntl
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

WORD = "Microsoft Word"
DEFAULT_STAGE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".word-stage")
LOCK_PATH = os.path.join(tempfile.gettempdir(), "word-render.lock")


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def osa(script, args=(), timeout=30):
    """Run AppleScript; return (ok, stdout-or-error). Never raises on timeout."""
    try:
        p = subprocess.run(["osascript", "-"] + list(args), input=script,
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, "osascript timed out after %ss" % timeout
    if p.returncode != 0:
        return False, (p.stderr or p.stdout).strip()
    return True, p.stdout.strip()


def word_tell(body, args=(), timeout=30):
    script = ('on run argv\ntell application "%s"\nwith timeout of %d seconds\n%s\n'
              'end timeout\nend tell\nend run\n') % (WORD, max(5, timeout - 2), body)
    return osa(script, args, timeout)


def word_running():
    p = subprocess.run(["pgrep", "-x", WORD], capture_output=True)
    return p.returncode == 0


def word_responsive():
    ok, _ = word_tell('return version', timeout=15)
    return ok


def word_doc_names():
    ok, out = word_tell('set out to ""\nrepeat with d in documents\n'
                        'set out to out & (name of d) & linefeed\nend repeat\nreturn out',
                        timeout=20)
    if not ok:
        return None
    return [l for l in out.splitlines() if l]


_DIALOG_SCRIPT = r'''
on run argv
  set doClick to (item 1 of argv) is "click"
  set safe to {"Cancel", "No", "Don't Save", "Close", "OK"}
  set out to ""
  tell application "System Events"
    if not (exists process "%s") then return ""
    tell process "%s"
      repeat with i from 1 to (count of windows)
        set w to window i
        set sr to ""
        try
          set sr to subrole of w
        end try
        set tgt to missing value
        if sr is "AXDialog" or sr is "AXSystemDialog" then
          set tgt to w
        else if (count of sheets of w) > 0 then
          set tgt to sheet 1 of w
        end if
        if tgt is not missing value then
          set t to ""
          repeat with j from 1 to (count of static texts of tgt)
            try
              set t to t & (value of static text j of tgt) & " "
            end try
          end repeat
          set bs to {}
          try
            set bs to name of every button of tgt
          end try
          set btxt to ""
          repeat with b in bs
            set btxt to btxt & b & "/"
          end repeat
          set clicked to ""
          if doClick then
            repeat with s in safe
              if bs contains (s as text) then
                try
                  click (first button of tgt whose name is (s as text))
                  set clicked to s as text
                end try
                exit repeat
              end if
            end repeat
            if clicked is "" then
              try
                perform action "AXRaise" of w
                key code 53
                set clicked to "Escape"
              end try
            end if
          end if
          set out to out & t & "[buttons: " & btxt & "]" & " [clicked: " & clicked & "]" & (ASCII character 30)
        end if
      end repeat
    end tell
  end tell
  return out
end run''' % (WORD, WORD)


def _dialog_pass(click):
    ok, out = osa(_DIALOG_SCRIPT, ["click" if click else "look"], timeout=20)
    if not ok:
        return []
    return [" ".join(x.split()) for x in out.split("\x1e") if x.strip()]


def dialogs():
    """Text of each open Word dialog or sheet (via System Events)."""
    return _dialog_pass(False)


def dismiss_dialogs():
    """Dismiss every Word dialog with the safest button; return what was seen."""
    seen = []
    for _ in range(5):
        found = _dialog_pass(True)
        if not found:
            break
        seen += [d for d in found if d not in seen]
        time.sleep(1)
    return seen


def restart_word(reason):
    log("restarting Word: %s" % reason)
    subprocess.run(["pkill", "-9", "-x", WORD])
    for _ in range(20):
        if not word_running():
            break
        time.sleep(0.5)
    subprocess.run(["open", "-g", "-j", "-a", WORD])
    for _ in range(60):
        if word_responsive():
            dismiss_dialogs()  # e.g. a document-recovery prompt
            return True
        time.sleep(1)
    return False


def page_count(pdf):
    try:
        p = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True, timeout=30)
        m = re.search(r"^Pages:\s+(\d+)", p.stdout, re.M)
        return int(m.group(1)) if m else None
    except (OSError, subprocess.TimeoutExpired):
        # Without poppler, count page objects; good enough for Quartz PDFs.
        try:
            with open(pdf, "rb") as f:
                return len(re.findall(rb"/Type\s*/Page[^s]", f.read())) or None
        except OSError:
            return None


def preflight(stage):
    """Save a blank document into the stage folder once, so a missing sandbox
    grant fails the run in seconds instead of hanging every file. macOS draws
    Word's "Grant File Access" panel in a separate process that System Events
    cannot see, so the only sign of it is a save that never returns."""
    probe = os.path.join(stage, ".preflight-%d.pdf" % os.getpid())
    ok, err = word_tell('set d to make new document\n'
                        'save as d file name (item 1 of argv) file format format PDF\n'
                        'close d saving no', [probe], timeout=30)
    written = os.path.exists(probe)
    if written:
        os.remove(probe)
    if ok and written:
        return None
    return ("Word could not save into the stage folder %s (%s). Word for Mac is "
            "sandboxed: if a 'Grant File Access' window is on screen, click Grant once "
            "(or set --stage / $WORD_STAGE_DIR to a folder Word can already write to), "
            "then run again." % (stage, err if not ok else "no file written"))


def render_one(src, out_dir, stage, work, tag, timeout, can_restart):
    stem = os.path.splitext(os.path.basename(src))[0]
    rec = {"input": src, "name": stem, "status": "failed", "pdf": None,
           "pages": None, "seconds": None, "error": None, "dialogs": []}
    t0 = time.time()
    doc = "%s-%s.docx" % (tag, re.sub(r"[^A-Za-z0-9._-]", "_", stem))
    local = os.path.join(work, doc)
    shutil.copyfile(src, local)
    staged = os.path.join(stage, ".%s.pdf" % os.path.splitext(doc)[0])
    final = os.path.join(out_dir, stem + ".pdf")
    for p in (staged, final):
        if os.path.exists(p):
            os.remove(p)

    def fail(msg):
        rec["error"] = msg
        rec["dialogs"] += dismiss_dialogs()
        word_tell('if exists document (item 1 of argv) then close document '
                  '(item 1 of argv) saving no', [doc], timeout=20)
        if not word_responsive() and can_restart:
            restart_word("unresponsive after %s" % stem)
        rec["seconds"] = round(time.time() - t0, 1)
        return rec

    subprocess.run(["open", "-g", "-j", "-a", WORD, local])
    deadline = time.time() + timeout
    opened = False
    while time.time() < deadline:
        ok, out = word_tell('return (exists document (item 1 of argv)) as text',
                            [doc], timeout=15)
        if ok and out == "true":
            opened = True
            break
        ds = dialogs()
        if ds:
            return fail("Word raised a dialog while opening")
        time.sleep(0.5)
    if not opened:
        return fail("Word did not open the file within %ss" % timeout)

    left = max(20, int(deadline - time.time()) + 30)
    ok, err = word_tell('save as document (item 1 of argv) file name (item 2 of argv) '
                        'file format format PDF', [doc, staged], timeout=left)
    if not ok and "(-1708)" in err:
        # Seen when Word's PDF export rejects the document itself (the same
        # document still saves as .docx); a retry after layout settles rarely
        # helps, but costs little.
        time.sleep(3)
        ok, err = word_tell('save as document (item 1 of argv) file name (item 2 of argv) '
                            'file format format PDF', [doc, staged], timeout=left)
        if not ok:
            return fail("Word's PDF export rejected the document (AppleScript -1708; "
                        "the file opens, but Save As PDF fails): %s" % err)
    if not ok:
        return fail("save as PDF failed: %s" % err)
    for _ in range(60):  # Quartz may finish writing just after the call returns
        if os.path.exists(staged) and page_count(staged):
            break
        time.sleep(0.5)
    word_tell('close document (item 1 of argv) saving no', [doc], timeout=30)
    if not os.path.exists(staged):
        return fail("Word reported success but wrote no PDF (is the stage folder granted?)")
    shutil.move(staged, final)
    rec.update(status="ok", pdf=final, pages=page_count(final),
               seconds=round(time.time() - t0, 1))
    rec["dialogs"] += dismiss_dialogs()
    return rec


def word_version():
    try:
        p = subprocess.run(["defaults", "read",
                            "/Applications/Microsoft Word.app/Contents/Info",
                            "CFBundleShortVersionString"], capture_output=True, text=True)
        v = p.stdout.strip()
        b = subprocess.run(["defaults", "read",
                            "/Applications/Microsoft Word.app/Contents/Info",
                            "CFBundleVersion"], capture_output=True, text=True).stdout.strip()
        return v + (" (%s)" % b if b else "")
    except OSError:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("inputs", nargs="+", help=".docx files or folders of them")
    ap.add_argument("--out", required=True, help="folder for NAME.pdf and word-manifest.json")
    ap.add_argument("--stage", default=os.environ.get("WORD_STAGE_DIR", DEFAULT_STAGE),
                    help="folder Word may write to (default $WORD_STAGE_DIR or %s)" % DEFAULT_STAGE)
    ap.add_argument("--timeout", type=int, default=120, help="seconds per file (default 120)")
    ap.add_argument("--allow-restart", action="store_true",
                    help="force-quit a hung Word even if it had documents open before the run")
    ap.add_argument("--no-restart-per-case", dest="restart_per_case", action="store_false",
                    help="print every file in one Word session (by default Word is restarted "
                         "before each case, since it carries embedded fonts from one document "
                         "to the next)")
    a = ap.parse_args()

    files = []
    for i in a.inputs:
        if os.path.isdir(i):
            files += sorted(os.path.join(i, f) for f in os.listdir(i)
                            if f.lower().endswith(".docx") and not f.startswith(("~$", ".")))
        elif os.path.isfile(i):
            files.append(i)
        else:
            log("no such file or folder: %s" % i)
            return 2
    files = [os.path.abspath(f) for f in files]
    if not files:
        log("no .docx inputs")
        return 2
    os.makedirs(a.stage, exist_ok=True)
    os.makedirs(a.out, exist_ok=True)
    out_dir = os.path.abspath(a.out)

    # Keep the Mac awake (idle sleep) for as long as this process runs.
    try:
        subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
    except OSError:
        pass

    lock = open(LOCK_PATH, "w")
    log("waiting for the Word lock (%s)..." % LOCK_PATH)
    fcntl.flock(lock, fcntl.LOCK_EX)

    if not word_running():
        subprocess.run(["open", "-g", "-j", "-a", WORD])
    for _ in range(60):
        if word_responsive():
            break
        time.sleep(1)
    else:
        log("Word does not answer AppleScript (is Automation allowed for this app?)")
        return 2
    dismiss_dialogs()
    before = word_doc_names() or []
    err = preflight(a.stage)
    if err:
        log(err)
        return 2
    can_restart = a.allow_restart or not before
    if before:
        log("Word has %d document(s) open; it will not be force-quit if it hangs" % len(before))
    per_case = a.restart_per_case and can_restart
    if a.restart_per_case and not can_restart:
        log("Word has documents open, so it is not restarted per case; "
            "embedded fonts may carry from one document to the next")

    manifest = {
        "renderer": "word",
        "word_version": word_version(),
        "macos_version": platform.mac_ver()[0],
        "pdf_path": "quartz (AppleScript save as PDF)",
        "started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "restart_per_case": per_case,
        "files": {},
    }
    tag = "wbr%d" % os.getpid()
    work = tempfile.mkdtemp(prefix="word-render-")
    try:
        last_case = None
        for n, f in enumerate(files):
            case = os.path.splitext(os.path.basename(f))[0].split("~")[0]
            if per_case and case != last_case:
                restart_word("new session for %s" % case)
                time.sleep(2)  # a just-launched Word can open a file yet refuse to save it
            last_case = case
            if not word_responsive():
                if can_restart and restart_word("unresponsive before %s" % f):
                    pass
                else:
                    manifest["files"][os.path.basename(f)] = {
                        "input": f, "name": os.path.splitext(os.path.basename(f))[0],
                        "status": "failed", "error": "Word unresponsive", "dialogs": []}
                    continue
            rec = render_one(f, out_dir, a.stage, work, "%s-%d" % (tag, n),
                             a.timeout, can_restart)
            if per_case and rec["status"] != "ok" and "-1708" in (rec["error"] or ""):
                # Seen on the first document of a freshly launched Word; a second
                # fresh session prints it.
                restart_word("retrying %s" % rec["name"])
                time.sleep(5)
                first = rec["error"]
                rec = render_one(f, out_dir, a.stage, work, "%s-%dr" % (tag, n),
                                 a.timeout, can_restart)
                rec["retried_after"] = first
            manifest["files"][os.path.basename(f)] = rec
            log("%-6s %s%s" % (rec["status"], rec["name"],
                                ": %s pages, %ss" % (rec["pages"], rec["seconds"]) if rec["status"] == "ok"
                                else ": " + (rec["error"] or "") + ("; " + " | ".join(rec["dialogs"]) if rec["dialogs"] else "")))
    finally:
        shutil.rmtree(work, ignore_errors=True)
        manifest["finished"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        with open(os.path.join(out_dir, "word-manifest.json"), "w") as fh:
            json.dump(manifest, fh, indent=2)
        lock.close()
    return 0 if all(r["status"] == "ok" for r in manifest["files"].values()) else 1


if __name__ == "__main__":
    sys.exit(main())
