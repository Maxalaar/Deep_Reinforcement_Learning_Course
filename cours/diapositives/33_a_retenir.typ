#import "../theme.typ": *

#slide[À retenir][
  + L'apprentissage par renforcement apprend une *politique* par *interaction*, guidé seulement par une *récompense*.
  + Le problème se formalise par un *processus de décision markovien* ; l'agent ne voit souvent qu'une *observation* partielle.
  + Le *retour* mesure la récompense à venir ; les *fonctions de valeur* en donnent la moyenne.
  + *Critic-only* : apprendre $#q$, agir en $arg max$, explorer en ε-greedy.
  + Un *tableau* ne généralise pas ; un *réseau de neurones* si.
  + Le *DQN* : Q-learning, réseau de neurones, replay buffer et réseau cible.
]
