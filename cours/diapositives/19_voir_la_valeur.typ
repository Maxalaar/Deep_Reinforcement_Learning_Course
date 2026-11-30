#import "../theme.typ": *

#slide[Voir la valeur dans AntGrid][
  #columns(
    widths: (1, 1),
    media("value_map.png", height: "60vh"),
    [
      Grille vide, nourriture en ★. Pour chaque case de la fourmi bleue :
      - *couleur* : $max_a #q (o, a)$, appris par un réseau de neurones ;
      - *flèche* : l'action choisie, $arg max_a #q (o, a)$.
      La valeur *diminue avec la distance* à la nourriture, comme $gamma^"distance"$.
      Les flèches dessinent un *plus court chemin*, alors que personne n'a programmé de recherche de chemin.
    ],
  )
]
