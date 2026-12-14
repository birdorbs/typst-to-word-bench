#set page(paper: "a4", margin: 2cm)
#set text(size: 10pt)
#grid(columns: (1fr, 1fr), gutter: 12pt,
  block(fill: luma(235), inset: 10pt, radius: 4pt, width: 100%)[
    #text(weight: "bold")[Bill to] \
    Morgan Ellis \
    14 Quarry Lane \
    Hollow Ridge, 40221
  ],
  block(inset: 10pt)[
    #text(weight: "bold")[Invoice] \
    No. 2026-118 \
    Issued 3 March 2026 \
    Due in 30 days
  ],
)
#v(12pt)
#table(columns: (1fr, auto, auto), align: (left, right, right),
  [*Item*], [*Hours*], [*Amount*],
  [Site survey], [6], [540.00],
  [Drawings, first issue], [14], [1,260.00],
  [Revisions], [3], [270.00],
)
#align(right)[*Total due: 2,070.00*]
