#import "../theme.typ": *

#slide[Fonction de valeur d'état $v_pi$][
  « À quel point est-il bon d'être ici, si je continue à suivre $pi$ ? »
  $ v_pi (s, o) = EE_pi [G_t | S_t = s, O_t = o] $
  *Équation de Bellman* : on remplace $G_t$ par $R_t + gamma G_(t+1)$ :
  $ v_pi (s, o) &= EE_pi [R_t + gamma thin v_pi (S_(t+1), O_(t+1)) | S_t = s, O_t = o] \
    &= sum_a pi(a | o) sum_(s', o', r) p(s', o', r | s, a) [r + gamma thin v_pi (s', o')] $
  #boxed[La valeur d'un état s'exprime avec la valeur des *états suivants*.]
]
