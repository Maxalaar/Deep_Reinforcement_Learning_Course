#import "../theme.typ": *

#slide[De Monte-Carlo aux différences temporelles][
  Monte-Carlo attend *la fin de l'épisode* pour connaître $g_t$. Bellman suggère mieux :
  $ q_pi (s, a) = EE[R_t + gamma thin v_pi (S_(t+1)) | s, a] $
  *Q-learning* (Watkins, 1989) : cible *bootstrappée*, mise à jour *à chaque pas* :
  $ y_t = r_t + gamma max_(a') #q (o_(t+1), a') #h(1cm) #q (o_t, a_t) <- #q (o_t, a_t) + alpha (y_t - #q (o_t, a_t)) $
  - On estime une valeur à partir d'une autre estimation (*bootstrapping*).
  - Variance plus faible, apprentissage *en ligne*, *hors politique* (off-policy).
  - Converge en tabulaire et en observabilité totale... mais *pas* garanti avec un réseau de neurones.
]
