#let items = ("Welcome", "Minutes", "Budget")
#table(columns: (1fr, 3cm), ..items.enumerate().map(((i, it)) => ([#place(dx: -1.2cm, text(fill: luma(170))[#(i + 1) |])#it], [10 min])).flatten())
