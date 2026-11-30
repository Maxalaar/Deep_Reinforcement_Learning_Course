#import "../theme.typ": *

#slide[Ce que voit la fourmi][
  #columns(
    widths: (1, 1, 1.2),
    media("observation_grid.png", caption: [Le monde (état $s$)]),
    media("observation_codes.png", caption: [Ce que voit la fourmi (observation $o$)]),
    [
      - Une grille de $7 times 7$ codes centrée sur la fourmi : hors grille, vide, nourriture, mur, fourmi rouge, trace.
      - Elle ne voit *pas tout* : c'est l'observabilité partielle.
      - La politique n'a pas de mémoire. La *trace de phéromone*, comme chez les vraies fourmis, est une *mémoire écrite dans l'environnement* : elle lui dit où elle est déjà allée.
    ],
  )
]
