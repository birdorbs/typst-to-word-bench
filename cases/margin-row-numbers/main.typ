#set page(paper: "a4", margin: 2.5cm)
= Agenda
#table(columns: (auto, 1fr, auto), stroke: none, inset: 6pt,
  ..range(1, 6).map(i => (
    [#place(left, dx: -1.6em, text(fill: gray)[#i |])#text(weight: "bold")[Item #i]],
    [Discussion of point #i, with a decision recorded where one is reached.],
    [#(i * 10) min],
  )).flatten()
)
