#set page(paper: "a5", margin: 2cm)
#set text(size: 10pt)
Before the table.
#table(columns: (auto, 1fr, auto), inset: 6pt, align: (left, left, right),
  table.header([*Name*], [*Description*], [*Qty*]),
  [Apples], [Red fruit that grows on trees in orchards across the world.], [12],
  [Bananas], [Yellow.], [7],
  [Cherries], [Small, round and usually dark red.], [140],
)
After the table, a paragraph of text that wraps onto a second line to show spacing.
#table(columns: 3, stroke: none, inset: (x: 4pt, y: 2pt),
  table.hline(), [A], [B], [C], table.hline(stroke: 0.5pt), [1], [2], [3], [4], [5], [6], table.hline())
Closing text.
