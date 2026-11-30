#import "../theme.typ": *

#slide[La politique Q tabulaire][
  Le plus simple : un *tableau*, avec une valeur $#q (o, a)$ par observation et par action.
  $ #q (o, a) <- #q (o, a) + alpha (g - #q (o, a)) $
  - $alpha$ : le *taux d'apprentissage*, qui fixe la taille du pas vers le retour observé.
  - Une observation jamais rencontrée garde sa valeur de départ, 0.
  #boxed(color: "green")[Sur la grille vide, le tableau apprend très bien : il y a peu d'observations différentes, et l'apprentissage les rencontre presque toutes.]
]
