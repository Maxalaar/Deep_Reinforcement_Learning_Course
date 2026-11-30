#import "../theme.typ": *

#slide[Apprendre avec les retours observés][
  #algorithm[
    Répéter :
    + *Jouer* des épisodes avec la politique ε-greedy.
    + *Calculer* le retour observé $g_t$ de chaque pas, en partant de la fin.
    + *Apprendre* : rapprocher $#q (o_t, a_t)$ de $g_t$ pour chaque triplet $(o_t, a_t, g_t)$.
  ]
  - On apprend à partir de *retours réellement observés* : c'est la méthode de *Monte-Carlo*.
  - Comme $#q$ change, la politique change aussi, et donc les retours qu'elle obtient.
  #boxed(color: "red")[*Instabilité* : $#q$ apprend les retours de l'ancienne politique, alors que c'est la nouvelle qui joue. Petits pas : stable mais lent. Grands pas : rapide mais instable.]
]
