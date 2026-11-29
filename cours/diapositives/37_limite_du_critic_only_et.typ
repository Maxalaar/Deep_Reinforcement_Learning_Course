#import "../theme.typ": *

#slide[Limite du critic-only et acteur-critique][
  Critic-only : il faut évaluer *toutes* les actions pour trouver le $max$. Impossible si $cal(A)$ est grand ou *continu* (couple moteur d'un robot).
  #v(0.2cm)
  #grid(columns: (1fr, 1fr), gutter: 0.8cm,
    boxed[*Acteur* $pi_theta (a | o)$ \ politique avec *ses propres paramètres*, qui sort directement une distribution sur les actions.],
    boxed(color: green)[*Critique* $hat(v)_phi (s, o)$ \ prédit le retour espéré, appris par régression sur $g_t$. Peut voir $s$ car il ne sert qu'à l'entraînement.],
  )
  *Avantage* : l'action a-t-elle fait mieux que d'habitude ?
  $ hat(A)_t = g_t - hat(v)_phi (s_t, o_t) $
  $hat(A)_t > 0$ → augmenter $pi_theta (a_t | o_t)$ ; $hat(A)_t < 0$ → la diminuer.
]
