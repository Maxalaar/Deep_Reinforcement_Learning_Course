#import "../theme.typ": *

#slide[Le processus de décision markovien][
  #columns(
    widths: (5, 4),
    [
      Un processus de décision markovien est un quintuplet $(cal(S), cal(O), cal(A), cal(R), p)$ :
      - $cal(S)$ : les *états*, configurations complètes du monde ;
      - $cal(O)$ : les *observations*, ce que perçoit l'agent ;
      - $cal(A)$ : les *actions* ;
      - $cal(R) subset RR$ : les *récompenses* ;
      - $p$ : la *dynamique*, $(s', o', r) tilde p(dot | s, a)$.
    ],
    boxed(color: "green")[
      *Dans AntGrid*
      - $s$ : la grille entière, les positions de toutes les fourmis, la nourriture, la trace, le pas de temps
      - $o$ : les $7 times 7$ cases autour de la fourmi bleue
      - $cal(A)$ : 4 déplacements et 4 attaques
      - $r in {+1, -1, 0}$
      - $p$ : aléatoire (grilles tirées au hasard, fourmis rouges)
    ],
  )
]
