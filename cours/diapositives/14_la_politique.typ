#import "../theme.typ": *

#slide[La politique][
  $ pi : cal(O) -> Delta(cal(A)) quad quad a tilde pi(dot | o) $
  - $pi(a | o)$ : la probabilité de choisir l'action $a$ quand on observe $o$.
  - La politique n'estime pas l'état caché : elle apprend directement quelle action est bonne pour une observation donnée.
  #boxed[
    *Exemples dans AntGrid* \
    Politique aléatoire : $pi(a | o) = 1 slash 8$ pour toute action $a$. \
    Politique écrite à la main : aller vers la nourriture la plus proche, ignorer les fourmis rouges.
  ]
]
