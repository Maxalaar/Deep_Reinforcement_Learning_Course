#import "../theme.typ": *

#slide[L'architecture du réseau][
  #drawing(diagram(
    spacing: 1.1cm,
    node-stroke: 1pt,
    node-corner-radius: 4pt,
    node-inset: 10pt,
    node((0, 0), [observation \ $7 times 7$ codes]),
    node((1, 0), [one-hot \ $7 times 7 times 6 = 294$], fill: blue.lighten(85%)),
    node((2, 0), [32 neurones \ ReLU], fill: blue.lighten(85%)),
    node((3, 0), [32 neurones \ ReLU], fill: blue.lighten(85%)),
    node((4, 0), [$#q (o, dot)$ \ 8 valeurs], fill: green.lighten(85%)),
    edge((0, 0), (1, 0), "-|>"),
    edge((1, 0), (2, 0), "-|>"),
    edge((2, 0), (3, 0), "-|>"),
    edge((3, 0), (4, 0), "-|>"),
  ))
  - Un petit réseau dense : environ 10 000 paramètres.
  - Une seule passe donne la valeur des 8 actions : le $arg max$ est immédiat.
]
