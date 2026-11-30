#import "../theme.typ": *

#slide[La valeur d'un état][
  « À quel point est-il bon d'être ici, si je continue à suivre $pi$ ? »
  $ v_pi (s, o) = EE_pi [G_t | S_t = s, O_t = o] $
  - C'est le *retour moyen* obtenu en partant de $(s, o)$ et en suivant la politique $pi$.
  - Il dépend de la politique : une bonne politique rend les mêmes situations plus précieuses.
  #boxed[Si $v_pi (s, o) > v_pi (s', o')$, il vaut mieux être en $(s, o)$ qu'en $(s', o')$ quand on suit $pi$.]
]
