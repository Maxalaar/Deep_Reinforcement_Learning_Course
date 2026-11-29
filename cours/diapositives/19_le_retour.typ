#import "../theme.typ": *

#slide[Le retour $G_t$][
  $ G_t = R_t + gamma R_(t+1) + gamma^2 R_(t+2) + dots.c = sum_(k=t)^T gamma^(k-t) R_k, #h(1cm) gamma in [0, 1] $
  - $gamma -> 0$ : agent *myope*. $gamma -> 1$ : agent *prévoyant*. En pratique $gamma approx 0.99$.
  - Forme *récursive*, au cœur de tout ce qui suit :
  $ G_t = R_t + gamma G_(t+1), #h(1cm) G_(T+1) = 0 $
  #boxed(color: green)[*Exercice.* La fourmi mange au pas 1, se fait mordre aux pas 2 et 3, mange au pas 4. Avec $gamma = 0.9$, que vaut $G_1$ ? \
  #text(size: 15pt, fill: gray)[$G_1 = 1 - 0.9 dot 0.2 - 0.81 dot 0.2 + 0.729 dot 1 approx 1.387$]]
]
