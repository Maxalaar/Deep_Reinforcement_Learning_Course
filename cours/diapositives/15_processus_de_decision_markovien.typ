#import "../theme.typ": *

#slide[Processus de décision markovien : $(cal(S), cal(O), cal(A), cal(R), p)$][
  #grid(columns: (1.3fr, 1fr), gutter: 0.6cm,
  [
    - $cal(S)$ : *états*, configurations complètes du monde. États initiaux et terminaux.
    - $cal(O)$ : *observations*, ce que l'agent perçoit.
    - $cal(A)$ : *actions*.
    - $cal(R) subset RR$ : *récompenses*.
    - $p$ : *dynamique*
      $ p : cal(S) times cal(A) -> Delta(cal(S) times cal(O) times cal(R)) $
      $ (s', o', r) tilde p(dot | s, a) $
  ],
  [
    #set text(size: 16pt)
    #boxed(color: green)[
      *Dans AntGrid*
      - $s$ : positions de tout le monde, caps des rouges, étourdissements, points de vie, pas de temps
      - $o$ : 6 cartes $n times n$ (murs, nourriture, bleue, rouges actives, rouges étourdies, points de vie)
      - $cal(A) = {arrow.t, arrow.b, arrow.l, arrow.r, "mordre"}$
      - $r in {+1, -0.2, -1, ...}$
      - $p$ : stochastique (déplacements des rouges, réapparition de la nourriture)
    ]
  ])
]
