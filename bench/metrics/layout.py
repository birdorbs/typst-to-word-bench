"""Content and geometry: the reference PDF's words aligned in reading order
against the converted document's, then measured where they land.

Every score is a percentage. Each one holds a single kind of difference, so a
reflow that moves every word below it costs `drift` and `breaks` and leaves
`placement` and `spacing` alone."""

from __future__ import annotations

import math
import statistics
from collections import Counter
from difflib import SequenceMatcher

from bench.extract import Doc, Word

STRICT_DIAGONAL = 0.03
MOVED_RUN = 2
START_TOLERANCE_PT = 6.0
GAP_TOLERANCE_EM = 0.5
SPACING_TOLERANCE_PT = 2.0
SPACING_TOLERANCE_SHARE = 0.15
SPACING_MIN_PAIRS = 3
TOP_GAPS = 3
FIRST_LINE_MAX_PT = 10.0


def _lcs(a: list[int], b: list[int]) -> list[tuple[int, int]]:
    sm = SequenceMatcher(None, a, b, autojunk=False)
    return [(blk.a + k, blk.b + k) for blk in sm.get_matching_blocks() for k in range(blk.size)]


def align_passes(ref: Doc, out: Doc) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    """The reference words matched in reading order, then those matched among
    the rest: a block such as a header, footer or text box that the two
    documents read in another order is found, but not in order. A word found
    out of order counts when it is one of a run of two or more, or appears
    once in each document."""
    ids: dict[str, int] = {}
    a = [ids.setdefault(w.token, len(ids)) for w in ref.words]
    b = [ids.setdefault(w.token, len(ids)) for w in out.words]
    first = _lcs(a, b)
    ri = sorted(set(range(len(a))) - {i for i, _ in first})
    oj = sorted(set(range(len(b))) - {j for _, j in first})
    rest = _lcs([a[i] for i in ri], [b[j] for j in oj])
    once_a = {t for t, n in Counter(a).items() if n == 1}
    once_b = {t for t, n in Counter(b).items() if n == 1}
    second, run = [], []
    for x, y in rest + [(-2, -2)]:
        if run and (x, y) == (run[-1][0] + 1, run[-1][1] + 1):
            run.append((x, y))
            continue
        if len(run) >= MOVED_RUN or (
            len(run) == 1 and a[ri[run[0][0]]] in once_a and b[oj[run[0][1]]] in once_b
        ):
            second.extend((ri[u], oj[v]) for u, v in run)
        run = [(x, y)]
    return first, second


def align(ref: Doc, out: Doc) -> list[tuple[int, int]]:
    """Pairs (i, j) of a reference word and the converted word it is."""
    first, second = align_passes(ref, out)
    return sorted(first + second)


def pct(n: float, d: float) -> float | None:
    return None if d == 0 else round(100.0 * n / d, 2)


def score(ref: Doc, out: Doc) -> dict:
    first, second = align_passes(ref, out)
    pairs = sorted(first + second)
    matched = len(pairs)
    n_ref, n_out = len(ref.words), len(out.words)
    recall = pct(matched, n_ref)
    precision = pct(matched, n_out)
    f1 = (
        None
        if not recall or not precision
        else round(2 * recall * precision / (recall + precision), 2)
    )
    result = {
        "words_ref": n_ref,
        "words_out": n_out,
        "words_matched": matched,
        "pages_ref": len(ref.pages),
        "pages_out": len(out.pages),
        "content": f1,
        "order": pct(len(first), matched),
        "recall": recall,
        "precision": precision,
        "strict": _strict(ref, out, pairs),
        "placement": _placement(ref, out, pairs),
        "spacing": _spacing(ref, out, pairs),
        "breaks": _breaks(ref, out, pairs),
        "drift_pt": _drift(ref, out, pairs),
        "first_line_offset_pt": _first_line_offset(ref, out, pairs),
    }
    result["page_ratio"] = (
        None if not ref.pages else round(len(out.pages) / len(ref.pages), 3)
    )
    return result


def _strict(ref: Doc, out: Doc, pairs) -> float | None:
    """The share of reference words found in order, on the same page, within
    3% of the page diagonal of where the reference sets them."""
    ok = 0
    for i, j in pairs:
        r, o = ref.words[i], out.words[j]
        if r.page != o.page:
            continue
        page = ref.pages[r.page]
        if math.dist((r.cx, r.cy), (o.cx, o.cy)) <= STRICT_DIAGONAL * math.hypot(
            page.width, page.height
        ):
            ok += 1
    return pct(ok, len(ref.words))


def _first_in_line(doc: Doc) -> set[int]:
    seen, first = set(), set()
    for k, w in enumerate(doc.words):
        if w.line not in seen:
            seen.add(w.line)
            first.add(k)
    return first


def _placement(ref: Doc, out: Doc, pairs) -> float | None:
    """Horizontal placement, free of reflow. A word that starts a line in both
    is placed right when the line's left edge, right edge or centre is within
    6 pt of the reference's; a word after the same matched word on the same
    line in both is placed right when the gap before it is within half an em
    of the reference's. A gap filled by a leader (dots, underscores) is the
    writer's tab, not a placement, and is not scored."""
    r_first, o_first = _first_in_line(ref), _first_in_line(out)
    index = dict(pairs)
    ok = total = 0
    for i, j in pairs:
        r, o = ref.words[i], out.words[j]
        if i in r_first and j in o_first:
            rl, ol = ref.lines[r.line], out.lines[o.line]
            total += 1
            if (
                abs(rl.x0 - ol.x0) <= START_TOLERANCE_PT
                or abs(rl.x1 - ol.x1) <= START_TOLERANCE_PT
                or abs((rl.x0 + rl.x1) - (ol.x0 + ol.x1)) / 2 <= START_TOLERANCE_PT
            ):
                ok += 1
        elif (
            i not in r_first
            and j not in o_first
            and not (r.after_leader or o.after_leader)
            and index.get(i - 1) == j - 1
            and ref.words[i - 1].line == r.line
            and out.words[j - 1].line == o.line
        ):
            total += 1
            gap_r = r.x0 - ref.words[i - 1].x1
            gap_o = o.x0 - out.words[j - 1].x1
            if abs(gap_r - gap_o) <= GAP_TOLERANCE_EM * max(r.height, 1.0):
                ok += 1
    return pct(ok, total)


def _line_heads(doc: Doc) -> dict[int, int]:
    heads: dict[int, int] = {}
    for k, w in enumerate(doc.words):
        heads.setdefault(w.line, k)
    return heads


def _spacing(ref: Doc, out: Doc, pairs) -> float | None:
    """Vertical rhythm, free of drift: for two lines next to each other on a
    reference page whose first words are next-to-each-other lines on one page
    of the converted document too, the distance between them agrees within
    2 pt or 15%, with credit falling linearly to none at twice that, so one
    pair just over the line moves the score a little, not a whole pair.
    The gap below a page's first converted line is left out, since
    `first_line_offset_pt` reports where that line sits. A word processor
    that sets the first line low takes the deficit back from whichever gaps
    follow, so the second and third gaps of a page also earn the credit of
    the page's first three gaps taken as one span, with up to that offset
    (at most 10 pt) of its miss forgiven, where that is higher. Fewer than
    three pairs score nothing."""
    index = dict(pairs)
    heads = _line_heads(ref)
    order = sorted(heads)
    slack = min(abs(_first_line_offset(ref, out, pairs) or 0.0), FIRST_LINE_MAX_PT)
    ok = total = 0.0
    top: dict[int, list[float]] = {}
    for a, b in zip(order, order[1:]):
        la, lb = ref.lines[a], ref.lines[b]
        if la.page != lb.page or lb.index != la.index + 1:
            continue
        ja, jb = index.get(heads[a]), index.get(heads[b])
        if ja is None or jb is None:
            continue
        oa, ob = out.words[ja], out.words[jb]
        if oa.page != ob.page:
            continue
        loa, lob = out.lines[oa.line], out.lines[ob.line]
        if lob.index != loa.index + 1:
            continue
        gap_r = ref.words[heads[b]].base - ref.words[heads[a]].base
        gap_o = ob.base - oa.base
        if loa.index < TOP_GAPS:
            t = top.setdefault(oa.page, [0.0, 0.0, []])
            t[0], t[1] = t[0] + gap_r, t[1] + gap_o
            if loa.index > 0:
                t[2].append(_gap_credit(gap_r, gap_o))
            continue
        total += 1
        ok += _gap_credit(gap_r, gap_o)
    for gap_r, gap_o, credits in top.values():
        span = _gap_credit(gap_r, gap_r + max(0.0, abs(gap_o - gap_r) - slack))
        total += len(credits)
        ok += sum(max(c, span) for c in credits)
    return None if total < SPACING_MIN_PAIRS else pct(ok, total)


def _gap_credit(gap_r: float, gap_o: float) -> float:
    tol = max(SPACING_TOLERANCE_PT, SPACING_TOLERANCE_SHARE * abs(gap_r))
    return min(1.0, max(0.0, 2.0 - abs(gap_r - gap_o) / tol))


def _breaks(ref: Doc, out: Doc, pairs) -> float | None:
    """Line and page break agreement: of the word pairs next to each other in
    both documents, the share where both set them on one line, or both break
    between them."""
    ok = total = 0
    for (i, j), (i2, j2) in zip(pairs, pairs[1:]):
        if i2 != i + 1 or j2 != j + 1:
            continue
        total += 1
        same_r = ref.words[i].line == ref.words[i2].line
        same_o = out.words[j].line == out.words[j2].line
        ok += same_r == same_o
    return pct(ok, total)


def _drift(ref: Doc, out: Doc, pairs) -> dict | None:
    """How far down the flow, in points, matched words land from where the
    reference sets them, pages laid end to end."""
    if not pairs:
        return None

    def flow(doc: Doc, w: Word) -> float:
        return sum(p.height for p in doc.pages[: w.page]) + w.cy

    d = sorted(abs(flow(out, out.words[j]) - flow(ref, ref.words[i])) for i, j in pairs)
    return {
        "median": round(statistics.median(d), 1),
        "p90": round(d[int(0.9 * (len(d) - 1))], 1),
    }


def _first_line_offset(ref: Doc, out: Doc, pairs) -> float | None:
    """How far below the reference's the converted document sets the first
    line of each page, in points (median over pages whose first line's first
    word lands on the same page): the offset a word processor adds above the
    first baseline, which every line below inherits."""
    index = dict(pairs)
    heads = _line_heads(ref)
    seen, offsets = set(), []
    for line_no in sorted(heads):
        page = ref.lines[line_no].page
        if page in seen:
            continue
        seen.add(page)
        j = index.get(heads[line_no])
        if j is None or out.words[j].page != page:
            continue
        offsets.append(out.words[j].base - ref.words[heads[line_no]].base)
    return round(statistics.median(offsets), 1) if offsets else None
