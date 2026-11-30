#import "../theme.typ": *

#slide[La valeur d'une action][
  « À quel point est-il bon de faire l'action $a$ ici, puis de suivre $pi$ ? »
  $ q_pi (s, a) = EE_pi [G_t | S_t = s, A_t = a] $
  La valeur d'un état est la moyenne des valeurs des actions, pondérée par la politique :
  $ v_pi (s, o) = sum_a pi(a | o) thin q_pi (s, a) $
  #boxed[Avec $q$, *comparer les actions* devient simple : on prend celle de plus grande valeur.]
]
