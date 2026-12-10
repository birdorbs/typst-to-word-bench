#let grain = tiling(size: (12pt, 12pt))[
  #place(rect(width: 12pt, height: 12pt, fill: rgb("#f4ebdd")))
  #place(dx: 3pt, dy: 4pt, circle(radius: 0.6pt, fill: rgb("#d8c9ae")))
  #place(dx: 8pt, dy: 9pt, circle(radius: 0.4pt, fill: rgb("#cdbb9c")))
]
#set page(paper: "a4", margin: 64pt, background: {
  place(rect(width: 100%, height: 100%, fill: grain))
  place(rect(width: 100%, height: 100%, fill: gradient.radial(white.transparentize(100%), black.transparentize(85%))))
})
#set par(justify: true)
= A memo on paper

#lorem(120)

#lorem(160)

#lorem(160)
