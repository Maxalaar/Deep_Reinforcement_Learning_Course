#import "../theme.typ": *

#slide[Notre fil rouge : AntGrid][
  #grid(columns: (1.15fr, 1fr), gutter: 0.8cm,
  [
    On contrôle la #ant sur une grille $n times n$.
    - *Actions* : ↑ ↓ ← → et *mordre*
    - *Nourriture* #text(fill: green)[●] : $+1$, réapparaît ailleurs
    - *Fourmis rouges* : patrouillent, poursuivent, mordent : $-1$ point de vie par pas collé ($-0.2$)
    - *Mordre* étourdit les fourmis rouges voisines 3 pas
    - 10 points de vie ; mort $-1$ ; épisode limité en durée
    - *Murs* pour semer les poursuivantes
  ],
  [
    #align(center, fig("level4.png", height: 9.5cm))
  ])
]
