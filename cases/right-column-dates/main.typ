#set page(paper: "us-letter", margin: 0.7in)
#set text(size: 10pt)
#let entry(title, place, org, date) = block(breakable: false, below: 1em)[
  #pad(left: 0pt)[
    #text(weight: "bold", title) #h(1fr) #text(style: "italic", fill: gray, place) \
    #smallcaps(org) #h(1fr) #text(style: "italic", fill: gray, date)
  ]
]
= Experience
#entry([Site Engineer], [Leeds, UK], [Brook & Hale], [2022 -- present])
#entry([Graduate Engineer], [York, UK], [Northgate Civil], [2020 -- 2022])
#entry([Intern], [Hull, UK], [Coastline Works], [Summer 2019])
