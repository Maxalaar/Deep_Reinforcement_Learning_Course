#import "../theme.typ": *

#slide[La politique Q profonde][
  On remplace le tableau par un *réseau de neurones* qui calcule $#q (o, dot)$, les valeurs des 8 actions, à partir de l'observation.
  - Chaque case de l'observation est codée en *one-hot* : un vecteur avec un 1 à la place de son code, car les codes sont des catégories, pas des quantités.
  - Les poids du réseau sont *partagés* par toutes les observations : ce qu'il apprend sur une situation sert aussi pour les situations voisines, même jamais vues.
  #boxed(color: "green")[C'est l'apprentissage par renforcement *profond* : le réseau *généralise*.]
]
