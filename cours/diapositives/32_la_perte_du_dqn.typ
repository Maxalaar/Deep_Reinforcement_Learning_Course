#import "../theme.typ": *

#slide[La perte du DQN][
  Pour un mini-batch $(o, a, r, o', d)$ tiré du buffer :
  $ y = r + gamma (1 - d) max_(a') #q _(phi^-)(o', a') $
  $ cal(L)(phi) = EE_((o, a, r, o', d) tilde cal(D)) [ ell(#q _phi (o, a) - y) ] $
  - $d = 1$ si l'épisode est *vraiment* terminé (mort) : pas de futur.
  - $d = 0$ si l'épisode est seulement *tronqué* (limite de temps) : le futur existe !
  - $ell$ : perte quadratique, ou de Huber (plus robuste aux grandes erreurs).
  - *Pas de gradient à travers $y$* (`torch.no_grad()`).
]
