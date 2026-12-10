#let items = ("Welcome", "Minutes", "Budget")
#set enum(numbering: n => text(fill: luma(170))[#n |])
#table(columns: (1fr, 3cm), ..items.enumerate().map(((i, it)) => (enum.item(i+1)[#it], [10 min])).flatten())
#grid(columns: (1cm, 1fr), column-gutter: -1cm, ..items.enumerate().map(((i,it)) => (text(fill: luma(170))[#(i+1) |], table(columns: 1, it))).flatten())
