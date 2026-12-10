#set page(width: 21cm, height: 29.7cm, margin: 2.5cm)
#let timestamp-margin = 10pt
#show heading: it => block(inset: (left: -100000pt - timestamp-margin), grid(columns: (100000pt, 1fr), align(right, text(size: 8pt)[10:15] + h(timestamp-margin)), it.body))
= Opening of the meeting
#lorem(40)
= Approval of the agenda
#lorem(40)
== A sub item with a longer heading text here
#lorem(60)
