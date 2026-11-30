#import "../theme.typ": *

#slide[Notre fil rouge : AntGrid][
  #columns(
    widths: (3, 2),
    [
      On contrôle la *fourmi bleue* sur une grille.
      - *8 actions* : se déplacer (↑ ↓ ← →) ou attaquer la case voisine (↑ ↓ ← →), ce qui tue la fourmi rouge qui s'y trouve.
      - *Nourriture* : récompense $+1$. L'épisode se termine quand tout est mangé.
      - *Fourmis rouges* : elles se déplacent au hasard, ou foncent vers la fourmi bleue. Si elles l'attrapent : $-1$ et fin de l'épisode.
      - *Champ de vision* (carré bleu) : la fourmi ne voit que les $7 times 7$ cases autour d'elle.
      - *Trace de phéromone* : elle voit les cases où elle est déjà passée.
    ],
    media("antgrid.gif", size: "56vh", caption: [Une fourmi bleue qui joue au hasard]),
  )
]
