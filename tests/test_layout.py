from bench.extract import Doc, Line, Page, Word, normalize
from bench.metrics.layout import score


def doc(lines, dy=0.0, page_h=792.0):
    """lines: list of word lists; each line 14 pt below the last."""
    d = Doc(pages=[Page(612.0, page_h)])
    for li, words in enumerate(lines):
        y = 72 + 14 * li + dy
        d.lines.append(Line(0, li, 72, y, 72 + 40 * len(words), y + 10))
        for k, t in enumerate(words):
            x = 72 + 40 * k
            d.words.append(Word(t, normalize(t), 0, li, x, y, x + 30, y + 10, base=y + 8, size=10.0))
    return d


TEXT = [["alpha", "beta", "gamma"], ["delta", "epsilon", "zeta"], ["eta", "theta", "iota"], ["kappa", "lambda", "mu"],
        ["nu", "xi", "omicron"]]


def test_identical_scores_full():
    s = score(doc(TEXT), doc(TEXT))
    for k in ("content", "placement", "spacing", "breaks", "strict"):
        assert s[k] == 100.0, k


def test_lost_word_costs_content_only_there():
    out = doc([["alpha", "beta", "gamma"], ["delta", "zeta"], ["eta", "theta", "iota"], ["kappa", "lambda", "mu"]])
    s = score(doc(TEXT), out)
    assert s["recall"] < 100 and s["precision"] == 100.0


def test_drift_costs_strict_not_placement_or_spacing():
    s = score(doc(TEXT), doc(TEXT, dy=60))
    assert s["strict"] < 100
    assert s["placement"] == 100.0 and s["spacing"] == 100.0 and s["breaks"] == 100.0


def test_moved_block_is_found_out_of_order():
    out = doc([["delta", "epsilon", "zeta"], ["alpha", "beta", "gamma"], ["eta", "theta", "iota"], ["kappa", "lambda", "mu"],
               ["nu", "xi", "omicron"]])
    s = score(doc(TEXT), out)
    assert s["content"] == 100.0 and s["order"] < 100


def test_normalize_folds_case_dashes_and_ligatures():
    assert normalize("Eﬃcient—") == normalize("efficient")
    assert normalize("well-known") == "wellknown"


def test_first_line_offset():
    s = score(doc(TEXT), doc(TEXT, dy=4.5))
    assert s["first_line_offset_pt"] == 4.5


def test_merge_joins_rule_pieces():
    from bench.metrics.drawings import Drawing, merge

    parts = [Drawing(0, "vector", (0, 0, 0), x, 100, x + 50, 101) for x in (10, 60, 110)]
    merged = merge(parts)
    assert len(merged) == 1 and merged[0].x0 == 10 and merged[0].x1 == 160


def test_shape_credit():
    from bench.metrics.drawings import Drawing, credit

    ref = Drawing(0, "vector", (230, 230, 230), 0, 0, 50, 10)
    assert credit(ref, Drawing(0, "vector", (230, 230, 230), 5, 0, 54, 10)) == 1.0
    assert credit(ref, Drawing(0, "picture", None, 0, 0, 50, 10)) == 0.5
    assert credit(ref, Drawing(0, "vector", (0, 0, 0), 0, 0, 50, 10)) == 0.0
    assert 0.5 < credit(ref, Drawing(0, "vector", (230, 230, 230), 0, 0, 40, 8)) < 0.7


def test_underscore_run_is_a_rule(tmp_path):
    import shutil
    import subprocess

    import pytest

    from bench.metrics.drawings import read

    if not shutil.which("soffice"):
        pytest.skip("needs LibreOffice")
    (tmp_path / "u.txt").write_text("Name: ____________________ end\n")
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(tmp_path), str(tmp_path / "u.txt")],
                   check=True, capture_output=True, timeout=120)
    rules = read(tmp_path / "u.pdf")
    assert len(rules) == 1 and rules[0].w > 100 and rules[0].h < 2


def test_compare_leaves_out_infra_failures():
    from bench import compare

    ok = {"split": "t", "status": "ok", "scores": {"content": 100.0}}
    base = {"meta": {}, "cases": {"a": ok, "b": ok}}
    new = {"meta": {}, "cases": {"a": {"split": "t", "status": "failed", "failed_at": "infra", "error": "npm",
                                       "scores": {"content": 0.0}}, "b": ok}}
    r = compare.compare(base, new)
    assert r["regressions"] == [] and list(r["infra"]) == ["a"] and r["summary_new"]["cases"] == 1


def test_frame_edges_match_border_lines():
    from bench.metrics.drawings import Drawing, _edges, credit, merge

    frame = _edges(Drawing(0, "vector", (0, 0, 0), 50, 100, 533, 148), (0, 0, 0), 0.5)
    borders = merge([
        Drawing(0, "vector", (0, 0, 0), 50, 100, 300, 100.6), Drawing(0, "vector", (0, 0, 0), 300, 100, 533, 100.6),
        Drawing(0, "vector", (0, 0, 0), 50, 147.4, 533, 148),
        Drawing(0, "vector", (0, 0, 0), 50, 100, 50.6, 148), Drawing(0, "vector", (0, 0, 0), 532.4, 100, 533, 148),
    ])
    assert len(borders) == 4
    assert all(max(credit(e, b) for b in borders) == 1.0 for e in frame)


def test_underline_pieces_join_but_frames_do_not():
    from bench.metrics.drawings import Drawing, merge

    words = [Drawing(0, "vector", (0, 169, 51), x, 80, x + 50, 81) for x in (75, 129, 183)]
    assert len(merge(words)) == 1
    edges = [Drawing(0, "vector", (0, 0, 0), x, 80, x + 47, 81, True) for x in (60, 113)]
    assert len(merge(edges)) == 2


def test_renderer_limited_layers_are_not_gated():
    import json
    from pathlib import Path

    from bench import compare

    base = json.loads(Path("results/quillmark/v40/baseline/libreoffice/results.json").read_text())
    new = json.loads(json.dumps(base))
    new["cases"]["equations"]["scores"]["shapes"] = 0.0
    assert compare.compare(base, new)["regressions"] == []
    new["meta"]["renderer"] = "word"
    assert compare.compare(base, new)["regressions"]


def test_gap_across_a_leader_is_not_placement():
    ref, out = doc(TEXT), doc(TEXT)
    out.words[2].x0 += 30
    out.words[2].x1 += 30
    assert score(ref, out)["placement"] < 100
    out.words[2].after_leader = True
    assert score(ref, out)["placement"] == 100.0


def test_leader_words_mark_the_next_word(tmp_path):
    import shutil
    import subprocess

    import pytest

    from bench.extract import read

    if not shutil.which("soffice"):
        pytest.skip("needs LibreOffice")
    (tmp_path / "l.txt").write_text("Mixture . . . . . . . . RICH\nThrottle........OPEN\n")
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(tmp_path), str(tmp_path / "l.txt")],
                   check=True, capture_output=True, timeout=120)
    words = {w.token: w for w in read(tmp_path / "l.pdf").words}
    assert words["rich"].after_leader and words["open"].after_leader and not words["mixture"].after_leader


def test_margin_line_numbers_leave_the_words(tmp_path):
    from bench.extract import Doc, Line, Page, Word, _drop_line_numbers

    d = Doc(pages=[Page(612.0, 792.0)])
    for li in range(6):
        y = 72 + 14 * li
        d.lines.append(Line(0, li, 40, y, 300, y + 10))
        d.words.append(Word(str(li + 1), str(li + 1), 0, li, 40, y, 48, y + 10))
        d.words.append(Word("text", "text", 0, li, 72, y, 300, y + 10))
    d.words.append(Word("12", "12", 0, 5, 280, 160, 300, 170))
    _drop_line_numbers(d)
    assert [w.token for w in d.words].count("text") == 6 and "1" not in [w.token for w in d.words]
    assert "12" in [w.token for w in d.words] and d.lines[0].x0 == 72


def test_right_aligned_line_numbers_above_a_page_number_leave_the_words():
    from bench.extract import Doc, Line, Page, Word, _drop_line_numbers

    d = Doc(pages=[Page(612.0, 792.0)])
    for li in range(12):
        y, n = 72 + 14 * li, str(li + 1)
        d.lines.append(Line(0, li, 40, y, 300, y + 10))
        d.words.append(Word(n, n, 0, li, 97 - 3.5 * len(n), y, 97, y + 10))
        d.words.append(Word("text", "text", 0, li, 108, y, 300, y + 10))
    d.lines.append(Line(0, 12, 93, 733, 97, 743))
    d.words.append(Word("1", "1", 0, 12, 93.5, 733, 97, 743))
    _drop_line_numbers(d)
    assert [w.token for w in d.words if w.token != "text"] == ["1"]


def test_follow_groups_touching_paths():
    from bench.metrics.editability import _group

    items = [(0, "path", (10, 10, 20, 20)), (0, "path", (20, 10, 30, 20)), (0, "image", (25, 15, 40, 30)),
             (0, "path", (100, 100, 110, 110)), (1, "path", (10, 10, 20, 20))]
    got = sorted((p, k, b) for p, k, b, _ in _group(items))
    assert len(got) == 3 and (0, "image", (10, 10, 40, 30)) in got


def test_follow_leaves_out_page_furniture():
    from bench.extract import Doc, Page, Word
    from bench.metrics.editability import _furniture

    d = Doc(pages=[Page(612.0, 792.0), Page(612.0, 792.0)])
    for p in (0, 1):
        d.words.append(Word("body", "body", p, 0, 72, 100, 540, 700))
    db = [(0, "path", (72, 85, 540, 86)), (1, "path", (72, 85, 540, 86)),
          (0, "path", (10, 10, 40, 40)), (0, "path", (0, 0, 221, 792)), (0, "path", (100, 300, 300, 301))]
    assert _furniture(db, d) == {0, 1, 2, 3}


def test_follow_furniture_edges_logos_and_footnote_separator():
    from bench.extract import Doc, Page, Word
    from bench.metrics.editability import _furniture

    d = Doc(pages=[Page(595.0, 842.0)])
    d.words += [Word("title", "title", 0, 0, 160, 280, 430, 300, size=24),
                Word("body", "body", 0, 1, 72, 320, 520, 590, size=11),
                Word("rows", "rows", 0, 2, 72, 610, 520, 700, size=11),
                Word("logo", "logo", 0, 2, 380, 80, 500, 100, size=9),
                Word("note", "note", 0, 3, 72, 730, 300, 740, size=8)]
    db = [(0, "path", (-88, -125, 212, 221)), (0, "path", (45, 0, 148, 71)),
          (0, "image", (354, 71, 524, 166)), (0, "path", (72, 720, 216, 720.5)),
          (0, "path", (72, 500, 300, 560)), (0, "path", (72, 600, 520, 600.5))]
    assert _furniture(db, d, footnotes=True) == {0, 1, 2, 3}
    assert _furniture(db, d) == {0, 1, 2}


def test_word_slabs_and_border_pieces_stack_into_one_box():
    from bench.metrics.drawings import Drawing, merge

    grey, black = (230, 230, 230), (0, 0, 0)
    out = merge([Drawing(5, "vector", grey, 113, 172, 509, 188), Drawing(5, "vector", grey, 113, 188, 488, 204),
                 Drawing(5, "vector", grey, 113, 204, 509, 220), Drawing(5, "vector", black, 113, 172, 114, 200),
                 Drawing(5, "vector", black, 113, 200, 114, 230), Drawing(5, "vector", black, 300, 50, 320, 70),
                 Drawing(5, "vector", black, 300, 70, 325, 90)])
    boxes = sorted((round(d.x0), round(d.y0), round(d.x1), round(d.y1)) for d in out)
    assert boxes == [(113, 172, 114, 230), (113, 172, 509, 220), (300, 50, 320, 70), (300, 70, 325, 90)]


def test_translucent_fill_reads_as_it_shows_on_paper():
    from bench.metrics.drawings import _on_paper

    assert _on_paper(0xFF, 0x41, 0x36, 0x33) == (0xFF, 0xD9, 0xD7)
    assert _on_paper(10, 20, 30, 255) == (10, 20, 30)


def test_libreoffice_rounded_box_is_a_frame_and_bounded_by_its_points(tmp_path):
    import pikepdf

    from bench.metrics.drawings import read

    pdf = pikepdf.new()
    pdf.add_blank_page(page_size=(595, 842))
    ops = ["1 0 0 RG 1 w 199.4 740 m 199.4 740 l 199.4 742 200.1 742.9 202.2 745 c 205.1 745.7 l",
           "390.1 745.7 l 390.1 745.7 l 393 745 395.6 742 395.9 740 c 396 732.2 l 396 732.2 l",
           "395.2 729.3 392.2 726.7 390.2 726.5 c 205.1 726.4 l 205.1 726.4 l",
           "202.2 727.2 199.6 730.2 199.4 732.2 c 199.4 740 l S"]
    pdf.pages[0].Contents = pdf.make_stream(" ".join(ops).encode())
    pdf.save(tmp_path / "box.pdf")
    edges = read(tmp_path / "box.pdf")
    assert len(edges) == 4 and all(e.edge for e in edges)
    assert min(e.y0 for e in edges) > 95 and max(e.y1 for e in edges) < 117


def test_outlined_letters_drawn_as_one_word_path_are_found():
    from bench.metrics.drawings import Drawing, _pieces_of

    green, purple = (0, 128, 2), (128, 0, 128)
    ref = [Drawing(8, "vector", green, 84, 169, 132, 211), Drawing(8, "vector", green, 115, 140, 157, 183),
           Drawing(8, "vector", purple, 120, 150, 157, 179), Drawing(8, "vector", green, 400, 400, 440, 440)]
    out = [Drawing(8, "vector", green, 83, 87, 219, 210), Drawing(8, "vector", purple, 99, 126, 268, 272)]
    assert _pieces_of(ref, out, [0, 1, 2, 3], set()) == [(0, [0, 1])]


def test_forced_break_lines_left_alone_are_not_newly_ragged():
    from bench.extract import Doc, Line, Page, Word
    from bench.metrics.editability import gaps

    def roster(first: float, third: float) -> Doc:
        d = Doc(pages=[Page(612.0, 792.0)])
        widths = [first, 200.0, third, 120.0, 90.0]
        for li, w in enumerate(widths):
            y = 72 + 14 * li
            d.lines.append(Line(0, li, 72, y, 72 + w, y + 10, 0))
            names = [f"name{li}", f"role{li}"]
            d.words.append(Word(names[0], names[0], 0, li, 72, y, 72 + w / 3, y + 10, size=10))
            d.words.append(Word(names[1], names[1], 0, li, 72 + w / 2, y, 72 + w, y + 10, size=10))
        return d

    assert gaps(roster(200, 200), roster(400, 200))["gaps"] == 100.0
    assert gaps(roster(200, 200), roster(200, 100))["gaps"] == 100.0
    jumped = roster(200, 100)
    role = next(w for w in jumped.words if w.token == "role2")
    role.line, role.x0, role.x1, role.y0, role.y1 = 3, 72, 120, 114, 124
    jumped.lines[2].x1 = 72 + 100 / 3
    jumped.words.sort(key=lambda w: (w.line, w.x0))
    assert gaps(roster(200, 200), jumped)["gaps"] == 75.0


def test_gradient_bands_and_shadings_are_one_drawing():
    from bench.metrics.drawings import Drawing, merge

    bands = [Drawing(0, "vector", (0x15 + k, 0x23 + 2 * k, 0x3b + 3 * k), 0, 28 * k, 177, 842) for k in range(20)]
    assert [(round(d.y0), round(d.y1)) for d in merge(bands)] == [(0, 842)]
    shadings = [Drawing(0, "vector", (20 + 10 * k, 35, 60), 0, 281 * k, 177, 281 * (k + 1), graded=True)
                for k in range(3)]
    assert len(merge(shadings)) == 1
    zebra = [Drawing(0, "vector", (245, 245, 245) if k % 2 else (235, 235, 235), 72, 100 + 14 * k, 540, 114 + 14 * k)
             for k in range(6)]
    assert len(merge(zebra)) == 6


def test_a_picture_stands_for_the_vectors_it_shows_only(tmp_path):
    import zlib

    import pikepdf

    from bench.metrics.drawings import score

    def page(ops: str, image: bool = False):
        pdf = pikepdf.new()
        pdf.add_blank_page(page_size=(595, 842))
        pg = pdf.pages[0]
        if image:
            navy = bytes([0x15, 0x23, 0x3B]) * (16 * 16)
            pg.Resources = pikepdf.Dictionary(XObject=pikepdf.Dictionary(Im0=pikepdf.Stream(pdf, zlib.compress(navy), {
                "/Type": pikepdf.Name.XObject, "/Subtype": pikepdf.Name.Image, "/Width": 16, "/Height": 16,
                "/ColorSpace": pikepdf.Name.DeviceRGB, "/BitsPerComponent": 8, "/Filter": pikepdf.Name.FlateDecode})))
        pg.Contents = pdf.make_stream(ops.encode())
        return pdf

    sidebar = "0.082 0.137 0.231 rg 0 0 177 842 re f "
    gold = ("0.722 0.537 0.169 rg 20 700 38 38 re f 20 600 135 2 re f 20 560 135 2 re f "
            "0.957 0.918 0.824 rg 20 400 135 1 re f 0.89 0.78 0.52 rg 30 300 5 5 re f")
    page(sidebar + gold).save(tmp_path / "ref.pdf")
    page("q 177 0 0 842 0 0 cm /Im0 Do Q", image=True).save(tmp_path / "out.pdf")
    r = score(tmp_path / "ref.pdf", tmp_path / "out.pdf")
    assert len(r["lost"]) == 5 and r["changed"] == ["p1 vector #15233b 177×842 at (0, 0) rasterized"]


def test_rules_pair_with_their_own_length_before_a_resize(tmp_path):
    import pikepdf

    from bench.metrics.drawings import score

    def page(ops: str, name: str):
        pdf = pikepdf.new()
        pdf.add_blank_page(page_size=(595, 842))
        pdf.pages[0].Contents = pdf.make_stream(ops.encode())
        pdf.save(tmp_path / name)

    page("0 g 221 742 171 1 re f 221 658 122 1 re f", "ref.pdf")
    page("0 g 221 742 122 1 re f 221 600 171 1 re f", "out.pdf")
    r = score(tmp_path / "ref.pdf", tmp_path / "out.pdf")
    assert r["changed"] == [] and r["lost"] == []


def test_tiling_pattern_fill_takes_its_tile_colour_and_grain_is_left_out(tmp_path):
    import pikepdf

    from bench.metrics.drawings import score

    def page(ops: str, name: str, pattern: bool = False, speck: float = 8):
        pdf = pikepdf.new()
        pdf.add_blank_page(page_size=(595, 842))
        pg = pdf.pages[0]
        if pattern:
            tile = pdf.make_stream(f"0.8 0.7 0.5 rg 0 0 {speck} {speck} re f".encode())
            for k, v in dict(Type=pikepdf.Name.Pattern, PatternType=1, PaintType=1, TilingType=1,
                             BBox=[0, 0, 8, 8], XStep=8, YStep=8, Resources=pikepdf.Dictionary()).items():
                tile[f"/{k}"] = v
            pg.Resources = pikepdf.Dictionary(Pattern=pikepdf.Dictionary(P0=tile))
        pg.Contents = pdf.make_stream(ops.encode())
        pdf.save(tmp_path / name)

    page("0.8 0.7 0.5 rg 0 0 595 842 re f", "ref.pdf")
    page("/Pattern cs /P0 scn 0 0 595 842 re f", "out.pdf", pattern=True)
    r = score(tmp_path / "ref.pdf", tmp_path / "out.pdf")
    assert r["lost"] == [] and r["extra"] == []
    page("", "ref.pdf")
    page("/Pattern cs /P0 scn 0 0 595 842 re f", "out.pdf", pattern=True, speck=0.5)
    assert score(tmp_path / "ref.pdf", tmp_path / "out.pdf")["extra"] == []


def test_border_segments_in_one_path_are_separate_rules(tmp_path):
    import pikepdf

    from bench.metrics.drawings import score
    from bench.metrics.editability import _objects

    def page(ops: str, name: str):
        pdf = pikepdf.new()
        pdf.add_blank_page(page_size=(595, 842))
        pdf.pages[0].Contents = pdf.make_stream(ops.encode())
        pdf.save(tmp_path / name)

    rules = [(111.8, 252.0), (255.8, 396.0), (399.8, 540.0)]
    page(" ".join(f"0 G 1 w {a} 100 m {b} 100 l S" for a, b in rules), "ref.pdf")
    page("0 G 1 w " + " ".join(f"{a} 100 m {b} 100 l" for a, b in rules) + " S", "out.pdf")
    r = score(tmp_path / "ref.pdf", tmp_path / "out.pdf")
    assert r["changed"] == [] and r["lost"] == [] and r["extra"] == []
    assert [round(b[2] - b[0]) for _, _, b in _objects(tmp_path / "out.pdf")] == [141, 141, 141]


def test_font_face_names():
    from bench.metrics.fonts import _face

    assert _face("AQIPOK+LibertinusSerif-BoldItalic") == ("libertinusserif", True, True)
    assert _face("TimesNewRomanPSMT") == ("timesnewroman", False, False)
    assert _face("NewCMMath-Book") == ("newcmmath", False, False)


def test_a_heading_wrapped_in_a_heading_counts_once(tmp_path):
    import pikepdf

    from bench.metrics.structure import reference

    pdf = pikepdf.new()
    pdf.add_blank_page(page_size=(595, 842))
    inner = pdf.make_indirect(pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H1))
    outer = pdf.make_indirect(pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H1, K=inner))
    other = pdf.make_indirect(pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H2))
    pdf.Root.StructTreeRoot = pdf.make_indirect(pikepdf.Dictionary(Type=pikepdf.Name.StructTreeRoot,
                                                                   K=pikepdf.Array([outer, other])))
    pdf.save(tmp_path / "ref.pdf")
    assert reference(tmp_path / "ref.pdf")["headings"] == 2


def test_moved_outlined_word_and_faint_fill(tmp_path):
    import pikepdf

    from bench.metrics.drawings import score

    def page(ops: str, name: str):
        pdf = pikepdf.new()
        pdf.add_blank_page(page_size=(595, 842))
        pdf.pages[0].Resources = pikepdf.Dictionary(ExtGState=pikepdf.Dictionary(
            Faint=pikepdf.Dictionary(Type=pikepdf.Name.ExtGState, ca=0.05)))
        pdf.pages[0].Contents = pdf.make_stream(ops.encode())
        pdf.save(tmp_path / name)

    letters = [(100, 18), (125, 14), (145, 18)]
    def tri(x, w, y):
        return f"{x} {y} m {x + w} {y} l {x + w / 2} {y + 20} l h"

    page(" ".join(f"0 0.5 0 RG 1 w {tri(x, w, 700)} S" for x, w in letters), "ref.pdf")
    page("0 0.5 0 RG 1 w " + " ".join(tri(x, w, 708) for x, w in letters) + " S"
         " q /Faint gs 1 0 0 rg 100 708 63 20 re f Q", "out.pdf")
    r = score(tmp_path / "ref.pdf", tmp_path / "out.pdf")
    assert r["lost"] == [] and r["extra"] == []


def test_dotted_rule_matches_leader_dots_but_a_solid_rule_does_not(tmp_path):
    import pikepdf

    from bench.metrics.drawings import score

    def page(ops: str, name: str):
        pdf = pikepdf.new()
        pdf.add_blank_page(page_size=(595, 842))
        pdf.pages[0].Resources = pikepdf.Dictionary(Font=pikepdf.Dictionary(F1=pikepdf.Dictionary(
            Type=pikepdf.Name.Font, Subtype=pikepdf.Name.Type1, BaseFont=pikepdf.Name.Helvetica)))
        pdf.pages[0].Contents = pdf.make_stream(ops.encode())
        pdf.save(tmp_path / name)

    dots = "BT /F1 10 Tf 200 700 Td (" + "." * 72 + ") Tj ET"
    page("0 G 1 w [0 2] 0 d 1 J 200 701 m 400 701 l S", "ref.pdf")
    page(dots, "out.pdf")
    assert score(tmp_path / "ref.pdf", tmp_path / "out.pdf")["lost"] == []
    page("0 G 1 w 200 701 m 400 701 l S", "ref.pdf")
    assert len(score(tmp_path / "ref.pdf", tmp_path / "out.pdf")["lost"]) == 1


def test_square_corners_and_a_thicker_stroke_cost_part_of_a_match(tmp_path):
    import pikepdf

    from bench.metrics.drawings import score

    def page(ops: str, name: str):
        pdf = pikepdf.new()
        pdf.add_blank_page(page_size=(595, 842))
        pdf.pages[0].Contents = pdf.make_stream(ops.encode())
        pdf.save(tmp_path / name)

    k = 8 * 0.552
    rounded = (f"1 0.9 0.8 rg 108 600 m 292 600 l {292 + k} 600 300 {608 - k} 300 608 c 300 692 l "
               f"300 {692 + k} {292 + k} 700 292 700 c 108 700 l {108 - k} 700 100 {692 + k} 100 692 c "
               f"100 608 l 100 {608 - k} {108 - k} 600 108 600 c f")
    page(rounded, "ref.pdf")
    page("1 0.9 0.8 rg 100 600 200 100 re f", "out.pdf")
    r = score(tmp_path / "ref.pdf", tmp_path / "out.pdf")
    assert r["shapes"] == 75 and r["changed"][0].endswith("with square corners")
    page(rounded, "out.pdf")
    assert score(tmp_path / "ref.pdf", tmp_path / "out.pdf")["shapes"] == 100
    page("0 G 0.4 w 100 500 m 400 500 l S", "ref.pdf")
    page("0 G 1.2 w 100 500 m 400 500 l S", "out.pdf")
    assert score(tmp_path / "ref.pdf", tmp_path / "out.pdf")["shapes"] == 80


def test_overlapping_row_pieces_of_one_colour_are_one_box():
    from bench.metrics.drawings import Drawing, merge

    rows = [Drawing(0, "vector", (250, 250, 250), 72, 100 + 13 * k, 540, 116 + 13 * k) for k in range(6)]
    assert [(d.y0, d.y1) for d in merge(rows)] == [(100, 181)]
    apart = [Drawing(0, "vector", (250, 250, 250), 72, 100 + 30 * k, 540, 116 + 30 * k) for k in range(3)]
    assert len(merge(apart)) == 3
