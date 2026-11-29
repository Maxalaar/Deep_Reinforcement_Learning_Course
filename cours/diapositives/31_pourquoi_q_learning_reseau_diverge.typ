#import "../theme.typ": *

#slide[Pourquoi Q-learning + réseau diverge][
  Trois problèmes quand $#q$ est un réseau :
  1. *Données corrélées* : les transitions successives se ressemblent → la descente de gradient stochastique suppose des données i.i.d.
  2. *Cible mouvante* : $y = r + gamma max #q _phi (o', a')$ dépend des mêmes $phi$ qu'on met à jour → on court après sa propre queue.
  3. *Distribution qui dérive* : la politique change, donc les données aussi.
  #v(0.3cm)
  #grid(columns: (1fr, 1fr), gutter: 0.8cm,
    boxed[*Replay buffer* \ stocker les transitions $(o, a, r, o', d)$, réentraîner sur des *mini-batchs tirés au hasard*.],
    boxed(color: green)[*Réseau cible* $#q _(phi^-)$ \ copie figée de $#q _phi$, mise à jour tous les $C$ pas.],
  )
]
