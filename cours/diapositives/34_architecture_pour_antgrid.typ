#import "../theme.typ": *

#slide[Architecture pour AntGrid][
  #align(center, diagram(spacing: 1.2cm, node-stroke: 1pt, node-corner-radius: 4pt, node-inset: 10pt,
    node((0, 0), [$o$ \ $(4 dot 6) times n times n$], name: <o>),
    node((1, 0), [Conv $3 times 3$ \ 32, ReLU], fill: blue.lighten(85%)),
    node((2, 0), [Conv $3 times 3$ \ 64, ReLU], fill: blue.lighten(85%)),
    node((3, 0), [Linéaire \ 256, ReLU], fill: blue.lighten(85%)),
    node((4, 0), [$#q (o, dot)$ \ 5 valeurs], fill: green.lighten(85%)),
    edge((0, 0), (1, 0), "-|>"), edge((1, 0), (2, 0), "-|>"), edge((2, 0), (3, 0), "-|>"), edge((3, 0), (4, 0), "-|>"),
  ))
  #v(0.4cm)
  - Entrée : 4 images empilées × 6 canaux binaires.
  - Convolutions : exploitent la structure *spatiale* de la grille.
  - Sortie : une valeur par action → $arg max$ immédiat.
]
