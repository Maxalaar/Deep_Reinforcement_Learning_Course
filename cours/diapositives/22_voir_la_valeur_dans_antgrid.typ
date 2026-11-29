#import "../theme.typ": *

#slide[Voir la valeur dans AntGrid][
  #grid(columns: (1fr, 1.1fr), gutter: 0.8cm,
    align(center, fig("value_map.png", height: 10cm)),
    [
      #v(0.5cm)
      Niveau 1, nourriture fixée en ★. Pour chaque case de la #ant :
      - *couleur* : $max_a #q (o, a)$ appris par DQN
      - *flèche* : action gloutonne $arg max_a #q (o, a)$
      #v(0.3cm)
      La valeur *décroît avec la distance* à la nourriture : c'est $gamma^"distance"$ qui apparaît, plus la valeur des nourritures suivantes.
      #v(0.3cm)
      Les flèches dessinent un *plus court chemin*, alors qu'on n'a jamais programmé de recherche de chemin.
    ])
]
