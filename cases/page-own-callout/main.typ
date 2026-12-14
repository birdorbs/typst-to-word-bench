#set page(paper: "a4", margin: 64pt,
  header: [Field notes #h(1fr) #context counter(page).display()],
  background: context if here().page() == 2 {
    place(dx: 60pt, dy: 300pt, polygon(fill: rgb(101, 89, 76, 36),
      (0pt, 2pt), (240pt, 0pt), (476pt, 3pt), (474pt, 104pt), (230pt, 102pt), (2pt, 105pt)))
  })
#set par(justify: true)
#for i in range(14) [
  #lorem(45)

]
