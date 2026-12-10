#set page(width: 15.5cm, height: 23.5cm, margin: 2cm)
#set heading(numbering: "1.1")
#show heading.where(level: 3): it => [#text(weight: "bold", it.body) #h(0.5em)]
#show heading.where(level: 4): it => [#text(style: "italic", it.body) #h(0.5em)]
= Section
#lorem(20)
=== Sampling Heading (Third Level)
Only two levels of headings should be numbered. Lower level headings remain unnumbered; they are formatted as run-in headings.
==== Sample Heading (Fourth Level)
The contribution should contain no more than four levels of headings.
