#import "../theme.typ": *

#slide[Trajectoire][
  Interaction répétée :
  1. l'environnement dans l'état $s$ fournit $o$ ; l'agent tire $a tilde pi(dot | o)$ ;
  2. l'environnement tire $(s', o', r) tilde p(dot | s, a)$.
  $ tau = (s_1, o_1, a_1, r_1, s_2, o_2, a_2, r_2, ..., s_T, o_T, a_T, r_T) $
  *Structure récursive* :
  $ Pr_pi (tau | s_1, o_1) = pi(a_1 | o_1) thin p(s_2, o_2, r_1 | s_1, a_1) thin Pr_pi (tau_(2:) | s_2, o_2) $
  - *Épisode* : trajectoire qui part d'un état initial et finit dans un état terminal.
  - $S_t, O_t, A_t, R_t$ sont des *variables aléatoires* ; $EE_pi$ = espérance sur les trajectoires.
]
