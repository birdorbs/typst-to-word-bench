#set page(paper: "a4", margin: 2.5cm)
#set par(justify: true)
#show raw.where(block: false): it => [#h(0.4em)#box(fill: luma(230), inset: (x: 3pt), outset: (y: 3pt), radius: 2pt, it)#h(0.4em)]
Set the `timeout` property before the first call, and leave `retries` at its default unless the network is known to drop requests. A client that sets `keepalive` must also set `idle`, or the connection is closed after the first response. The `level` of logging can be raised for a single run with the `verbose` flag, which writes each request and response to the log in full. #lorem(30)
