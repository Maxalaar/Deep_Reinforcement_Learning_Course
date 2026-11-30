#import "../theme.typ": *

#slide[Ce que voit la fourmi][
  #columns(
    widths: (1, 1, 1.1),
    media("observation_grid.png", size: "40vh", caption: [Le monde (état $s$)]),
    media("observation_codes.png", size: "40vh", caption: [Ce que voit la fourmi (observation $o$)]),
    [
      - Une grille de $7 times 7$ codes centrée sur la fourmi : hors grille, vide, nourriture, mur, fourmi rouge, trace.
      - Elle ne voit *pas tout* : c'est l'observabilité partielle.
      - La *trace de phéromone*, comme chez les vraies fourmis, est une *mémoire écrite dans l'environnement* : elle lui dit où elle est déjà allée.
    ],
  )
]
