#import "../theme.typ": *

#slide[Le Deep Q-Network (Mnih et al., 2015)][
  Le DQN a appris à jouer à 49 jeux Atari à partir des pixels, avec le même réseau et les mêmes réglages. Par rapport à ce que l'on vient de voir :
  - *une cible qui n'attend pas la fin de l'épisode* (Q-learning) : au lieu du retour observé $g$, on vise
    $ y = r + gamma max_(a') #q _(phi^-)(o', a') $
  - un *replay buffer* : la mémoire des transitions, comme notre mémoire de triplets ;
  - un *réseau cible* $#q _(phi^-)$, une copie figée de $#q _phi$, mise à jour de temps en temps, pour stabiliser la cible ;
  - *4 images empilées* en entrée, pour voir le mouvement.
  #boxed[Notre méthode en est la version *Monte-Carlo* : plus simple, et sans les instabilités de la cible $y$.]
]
