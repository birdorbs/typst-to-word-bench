"""Structure: what the reference PDF's tags say the document holds, against
what the Word file holds as Word's own.

The reference counts come from the tagged PDF's structure tree, which Typst
writes from the document's own elements, so no converter's reading of the
page decides them."""

from __future__ import annotations

import re
import zipfile
from collections import Counter
from pathlib import Path

import pikepdf
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
NS = {
    "w": W,
    "m": M,
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
    "wps": "http://schemas.microsoft.com/office/word/2010/wordprocessingShape",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "v": "urn:schemas-microsoft-com:vml",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
}
KINDS = ("headings", "list_items", "tables", "equations", "links", "footnotes")
FIELD = re.compile(r"^\s*([A-Z]+)")


def pdf_tags(pdf: Path) -> Counter | None:
    """Counts of the structure types in a tagged PDF, or None when it carries
    no structure tree."""
    with pikepdf.open(pdf) as p:
        root = p.Root.get("/StructTreeRoot")
        if root is None:
            return None
        role_map = {}
        if "/RoleMap" in root:
            role_map = {str(k)[1:]: str(v)[1:] for k, v in root.RoleMap.items()}
        counts: Counter = Counter()
        stack = [(root.get("/K"), None, False)]
        seen = set()
        while stack:
            node, parent, in_heading = stack.pop()
            if node is None:
                continue
            if isinstance(node, pikepdf.Array):
                stack.extend((n, parent, in_heading) for n in node)
                continue
            if not isinstance(node, pikepdf.Dictionary):
                continue
            if node.is_indirect:
                key = node.objgen
                if key in seen:
                    continue
                seen.add(key)
            name = parent
            s = node.get("/S")
            if s is not None:
                name = role_map.get(str(s)[1:], str(s)[1:])
                counts[name] += 1
                if name == "Link" and parent == "Lbl":
                    counts["LblLink"] += 1
                if re.fullmatch(r"H\d*", name):
                    if in_heading:
                        counts["InnerH"] += 1
                    in_heading = True
            k = node.get("/K")
            if k is not None:
                stack.append((k, name, in_heading))
        return counts


def reference(pdf: Path) -> dict | None:
    """What the reference's tags hold. Typst tags its bibliography as a list
    whose labels link back; Word has no such list, so bibliography entries
    and label links are not counted. A heading a show rule wraps in another
    heading is tagged twice, once inside the other, and counts once."""
    tags = pdf_tags(pdf)
    if tags is None:
        return None
    headings = sum(v for k, v in tags.items() if re.fullmatch(r"H\d*", k)) - tags["InnerH"]
    return {
        "headings": headings,
        "list_items": tags["LI"] - tags["BibEntry"],
        "tables": tags["Table"],
        "equations": tags["Formula"],
        "links": tags["Link"] - tags["LblLink"],
        "footnotes": tags["FENote"] + tags["Note"],
        "figures": tags["Figure"],
    }


def _styles(z: zipfile.ZipFile) -> dict[str, dict]:
    if "word/styles.xml" not in z.namelist():
        return {}
    root = etree.fromstring(z.read("word/styles.xml"))
    styles = {}
    for s in root.iterfind("w:style", NS):
        sid = s.get(f"{{{W}}}styleId")
        name = s.find("w:name", NS)
        based = s.find("w:basedOn", NS)
        outline = s.find("w:pPr/w:outlineLvl", NS)
        num = s.find("w:pPr/w:numPr", NS)
        styles[sid] = {
            "name": (name.get(f"{{{W}}}val") if name is not None else sid or "").lower(),
            "based": based.get(f"{{{W}}}val") if based is not None else None,
            "outline": outline is not None,
            "num": num is not None,
        }
    return styles


def _style_has(styles: dict, sid: str | None, key: str) -> bool:
    """Whether a style or one it is based on has `key`. An Unlisted Heading
    style is a heading too: Quillmark gives it no outline level so that
    Word's table of contents leaves it out."""
    depth = 0
    while sid and sid in styles and depth < 20:
        st = styles[sid]
        if st[key] or (key == "outline" and re.fullmatch(r"(unlisted )?heading \d", st["name"])):
            return True
        sid = st["based"]
        depth += 1
    return False


def converted(docx: Path) -> dict:
    with zipfile.ZipFile(docx) as z:
        styles = _styles(z)
        parts = [
            n
            for n in z.namelist()
            if re.fullmatch(r"word/(document|header\d*|footer\d*|footnotes|endnotes)\.xml", n)
        ]
        trees = {n: etree.fromstring(z.read(n)) for n in parts}
    body = trees.get("word/document.xml")
    out = Counter()
    fields = Counter()
    for name, root in trees.items():
        for instr in root.iterfind(".//w:instrText", NS):
            m = FIELD.match(instr.text or "")
            if m:
                fields[m.group(1)] += 1
        for f in root.iterfind(".//w:fldSimple", NS):
            m = FIELD.match(f.get(f"{{{W}}}instr") or "")
            if m:
                fields[m.group(1)] += 1
        for el in root.iter(f"{{{W}}}t", f"{{{NS['pic']}}}pic", f"{{{NS['wps']}}}wsp", f"{{{NS['v']}}}shape"):
            pass
    if body is not None:
        for p in body.iterfind(".//w:p", NS):
            if _in_fallback(p):
                continue
            ppr = p.find("w:pPr", NS)
            sid = None
            if ppr is not None:
                ps = ppr.find("w:pStyle", NS)
                sid = ps.get(f"{{{W}}}val") if ps is not None else None
                if ppr.find("w:outlineLvl", NS) is not None or _style_has(styles, sid, "outline"):
                    if _has_text(p):
                        out["headings"] += 1
                if ppr.find("w:numPr", NS) is not None or _style_has(styles, sid, "num"):
                    out["list_items"] += 1
            out["paragraphs"] += 1
        out["tables"] = sum(1 for t in body.iterfind(".//w:tbl", NS) if not _in_fallback(t))
        out["equations"] = sum(
            1
            for e in body.iter(f"{{{M}}}oMath")
            if not _in_fallback(e)
        )
        out["links"] = sum(1 for _ in body.iterfind(".//w:hyperlink", NS))
        out["footnotes"] = sum(1 for _ in body.iterfind(".//w:footnoteReference", NS))
        out["line_breaks"] = sum(
            1
            for br in body.iterfind(".//w:br", NS)
            if br.get(f"{{{W}}}type") in (None, "textWrapping")
        )
    pictures = shapes = textboxes = 0
    for root in trees.values():
        pictures += sum(1 for e in root.iter(f"{{{NS['pic']}}}pic") if not _in_fallback(e))
        shapes += sum(1 for e in root.iter(f"{{{NS['wps']}}}wsp") if not _in_fallback(e))
        textboxes += sum(1 for e in root.iter(f"{{{W}}}txbxContent") if not _in_fallback(e))
    out["pictures"], out["shapes"], out["text_boxes"] = pictures, shapes, textboxes
    out["anchors_in_text_boxes"] = sum(
        1 for root in trees.values() for box in root.iter(f"{{{W}}}txbxContent") if not _in_fallback(box)
        for _ in box.iter(f"{{{NS['wp']}}}anchor")
    )
    out["fields"] = dict(fields)
    return dict(out)


def _in_fallback(el) -> bool:
    """Inside an `mc:Fallback`, which a reader that knows the choice skips."""
    for a in el.iterancestors():
        if a.tag == f"{{{NS['mc']}}}Fallback":
            return True
    return False


def _has_text(p) -> bool:
    return any((t.text or "").strip() for t in p.iterfind(".//w:t", NS))


def score(ref_pdf: Path, docx: Path) -> dict:
    ref = reference(ref_pdf)
    out = converted(docx)
    result = {"reference": ref, "converted": out, "structure": None, "kinds": {}}
    if ref is None:
        return result
    parts = []
    for k in KINDS:
        a, b = ref.get(k, 0), out.get(k, 0)
        if a == 0:
            continue
        s = round(100.0 * min(a, b) / a, 2)
        result["kinds"][k] = s
        parts.append(s)
    result["structure"] = round(sum(parts) / len(parts), 2) if parts else None
    return result
