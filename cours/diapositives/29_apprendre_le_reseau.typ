#import "../theme.typ": *

#slide[Apprendre le réseau][
  Pour chaque triplet $(o, a, g)$, on veut que $#q _phi (o, a)$ se rapproche de $g$ : c'est une *régression*.
  $ cal(L)(phi) = 1/N sum_(i=1)^N (#q _phi (o_i, a_i) - g_i)^2 $
  - On ne corrige que la valeur de l'*action jouée* : pour les autres, on ne connaît pas le retour.
  - Une *mémoire* garde les derniers triplets, et chaque pas de gradient utilise un *mini-lot* tiré au hasard dedans.
  #boxed[Sans la mémoire, le réseau n'apprendrait que sur les derniers épisodes, qui se ressemblent tous, et oublierait le reste.]
]
