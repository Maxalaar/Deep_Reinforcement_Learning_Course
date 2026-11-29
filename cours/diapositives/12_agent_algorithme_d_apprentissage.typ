#import "../theme.typ": *

#slide[Agent ≠ algorithme d'apprentissage][
  #grid(columns: (1fr, 1fr), gutter: 1cm,
    boxed[*L'agent* \ perçoit, décide, agit. \ Il peut exister *sans apprendre* (règles codées à la main).],
    boxed(color: green)[*L'algorithme d'apprentissage* \ observe les interactions et *modifie la politique* de l'agent.],
  )
  #v(0.5cm)
  Dans AntGrid :
  - les fourmis rouges sont des agents *à règles fixes* (« si la bleue est à moins de 4 cases, fonce vers elle ») ;
  - la #ant est un agent dont la politique est *apprise* par DQN ;
  - du point de vue de la bleue, les rouges font *partie de l'environnement*.
]
