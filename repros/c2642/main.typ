#set heading(numbering: "1")
#show heading.where(level: 1): it => block[
  #text(red)[Chapter #counter(heading).display()]

  #it.body
]
#outline()
= Introduction
#lorem(20)
== Background
#lorem(20)
