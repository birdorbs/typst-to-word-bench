#set page(paper: "us-letter", margin: 0.75in, numbering: "1")
#set par(justify: true)
#set heading(numbering: "1.")
#place(top + center, float: true, scope: "parent", clearance: 2em)[
  #text(size: 17pt, weight: "bold")[Measuring drift in shallow tidal channels] \
  #v(4pt) Ana Ruiz#footnote[Coastal Lab, Bay Institute.] and Tomas Lind
]
#show: columns.with(2)
= Introduction
Tidal channels carry sediment in pulses that follow the spring tides @ruiz2024. #lorem(70)
= Method
We placed drifters at three stations:
+ the channel mouth,
+ the first bend, and
+ the upper flats.
Each drifter logged its position every #link("https://example.org/drifters")[ten seconds]. #lorem(60)
#figure(table(columns: 3, [Station], [Runs], [Mean speed], [Mouth], [12], [0.41], [Bend], [9], [0.33], [Flats], [7], [0.18]), caption: [Drifter runs per station.]) <runs>
= Results
@runs shows the runs. The mean speed falls with distance from the mouth, as $v prop e^(-k d)$ predicts. #lorem(80)
#bibliography("refs.bib")
