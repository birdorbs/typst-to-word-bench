#set page(paper: "a4", margin: 2.5cm)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => block(below: 1.5em)[
  #text(fill: rgb("#8a1c1c"), size: 13pt)[Chapter #counter(heading).display()]

  #text(size: 22pt, it.body)
]
#outline()
= Introduction
#lorem(60)
== Background
#lorem(50)
= Results
#lorem(60)
