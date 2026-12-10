#show heading.where(level: 2): it => it.body
#let entry(title, loc, date, desc) = block(sticky: true, above: 1em)[
  #pad[
    #grid(columns: (1fr, auto), 
      [== #title], box(width: 1fr, align(right, text(size: 9pt, style: "italic", fill: gray, smallcaps(loc)))),
      text(size: 10pt, desc), align(right, text(size: 9pt, fill: gray, smallcaps(date))))
  ]
]
#entry("Software Engineer", "Berlin, Germany", "2020 - Present", "Acme Corp")
#entry("Intern", "Paris, France", "2019", "Beta Ltd")
#block(sticky: true)[#pad(top: 2pt)[== Title  #box(width: 1fr)[#align(right)[#smallcaps[Location]]]]]
