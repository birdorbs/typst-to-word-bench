#set page(paper: "a4", margin: (left: 200pt, rest: 48pt),
  background: place(left + top, rect(width: 170pt, height: 100%,
    fill: gradient.linear(rgb("#15233b"), rgb("#2c4a7a"), angle: 90deg))))
#set par(justify: true)
#place(left + top, dx: -176pt, dy: 0pt, block(width: 140pt)[
  #set text(fill: white)
  #box(width: 40pt, height: 40pt, fill: rgb("#b8892b"), radius: 4pt, align(center + horizon, text(22pt)[A]))
  #v(12pt)
  *Ledger Rail Co.* \
  12 Harbour Street \
  #v(8pt)
  #line(length: 120pt, stroke: 0.6pt + rgb("#d9b45c"))
  #v(8pt)
  #for i in range(4) [#box(width: 6pt, height: 6pt, fill: rgb("#d9b45c"), radius: 3pt) #h(4pt) Item #(i + 1) \ ]
])
= Statement of account

#lorem(60)

#lorem(80)
