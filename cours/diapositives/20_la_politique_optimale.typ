#import "../theme.typ": *

#slide[La politique optimale][
  Le but de l'apprentissage par renforcement : trouver $pi^*$, la politique qui maximise le retour moyen.
  - Si l'on connaissait $q_(pi^*)$, il suffirait de choisir à chaque pas l'action de plus grande valeur : $pi^* (o) = arg max_a q_(pi^*)(s, a)$.
  - Si l'on connaissait la dynamique $p$ et que le monde était petit, on pourrait calculer ces valeurs exactement.
  #boxed(color: "red")[En pratique, $p$ est *inconnue* et les états sont *innombrables* : dans AntGrid, toutes les grilles, positions et traces possibles. On apprend donc *par interaction*, en améliorant la politique petit à petit.]
]
