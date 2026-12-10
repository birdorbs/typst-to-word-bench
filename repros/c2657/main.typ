#let items = ("Welcome", "Minutes", "Budget", "Projects", "Other")
#for (i, it) in items.enumerate() {
  place(dx: -1.2cm, text(fill: luma(170))[#(i + 1) |])
  table(columns: (1fr, 3cm), [#it], [10 min])
}
