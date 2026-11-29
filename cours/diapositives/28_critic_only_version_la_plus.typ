#import "../theme.typ": *

#slide[Critic-only, version la plus simple (Monte-Carlo)][
  Répéter jusqu'à convergence :
  1. *Collecte* : jouer un épisode avec $pi_(phi_k)$ ($epsilon$-greedy) ; calculer pour chaque pas le retour observé $g_t$.
  2. *Mise à jour* : régression supervisée sur les triplets $(o_t, a_t, g_t)$ :
  $ cal(L)(phi) = 1/N sum_t (#q _phi (o_t, a_t) - g_t)^2 $
  3. $#q _(phi_(k+1))$ change, donc la politique $pi_(phi_(k+1))$ change aussi.
  #boxed(color: red)[*Instabilité inhérente* : $#q _(phi_(k+1))$ a appris à prédire les retours de $pi_(phi_k)$, mais c'est $pi_(phi_(k+1))$ qui joue ensuite. \ Petits pas = stable mais lent ; grands pas = rapide mais instable.]
]
