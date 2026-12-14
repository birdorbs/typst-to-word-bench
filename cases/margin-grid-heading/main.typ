#set page(paper: "a4", margin: (left: 3.5cm, rest: 2cm))
#let stamp(time, body) = block(inset: (left: -100000pt - 1.5cm))[
  #grid(columns: (100000pt, 1fr), column-gutter: 0.5cm,
    align(right, text(fill: gray, size: 9pt, time)), body)
]
#show heading.where(level: 2): it => stamp("10:05", it.body)
= Minutes of the planning meeting
Present: the chair, the treasurer, two members and a guest from the parish council.
== Opening
The chair opened the meeting and welcomed the guest. Apologies were received from three members.
== Accounts
The treasurer reported a balance in hand and an outstanding invoice for the hall hire, to be paid this month.
== Any other business
A member raised the state of the footpath behind the hall. The guest agreed to pass it to the council.
