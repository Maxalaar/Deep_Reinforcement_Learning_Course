#import "../theme.typ": *

#slide[Fonction de valeur action $q_pi$][
  « À quel point est-il bon de faire $a$ ici, puis de suivre $pi$ ? »
  $ q_pi (s, a) = EE_pi [G_t | S_t = s, A_t = a] = sum_(s', o', r) p(s', o', r | s, a) [r + gamma thin v_pi (s', o')] $
  *Relation entre les deux* :
  $ v_pi (s, o) = sum_a pi(a | o) thin q_pi (s, a) $
  #boxed[La valeur d'un état = moyenne des valeurs des actions, pondérée par la politique. \
  Avec $q$, *comparer les actions* devient trivial : on prend celle de plus grande valeur.]
]
