#import "../theme.typ": *

#slide[L'agent et l'algorithme d'apprentissage][
  #columns(
    boxed[*L'agent* perçoit, décide et agit. Il peut exister *sans apprendre*, avec des règles écrites à la main.],
    boxed(color: "green")[*L'algorithme d'apprentissage* observe les interactions et *modifie la politique* de l'agent.],
  )
  Dans AntGrid :
  - les fourmis rouges sont des agents *à règles fixes* : se déplacer au hasard, ou suivre le plus court chemin vers la fourmi bleue ;
  - la *fourmi bleue* est un agent dont la politique est *apprise* ;
  - du point de vue de la fourmi bleue, les fourmis rouges font *partie de l'environnement*.
]
