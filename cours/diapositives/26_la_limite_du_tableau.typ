#import "../theme.typ": *

#slide[La limite du tableau][
  #columns(
    widths: (3, 2),
    [
      Ajoutons *4 poteaux* placés au hasard à chaque épisode.
      - Le nombre d'observations possibles *explose* : le tableau en contient plus de 140 000.
      - Pendant l'évaluation, des milliers d'observations n'ont *jamais* été vues : pour elles, la politique choisit au hasard.
      - Résultat : récompense moyenne d'environ $+0.37$, *autant qu'une politique aléatoire*, même avec 1500 itérations.
      #boxed(color: "red")[Le tableau ne *généralise* pas : savoir quoi faire dans une situation ne l'aide en rien dans une situation voisine.]
    ],
    media("pillars_tabular.gif", size: "52vh", caption: [La politique tabulaire entraînée, avec des poteaux]),
  )
]
