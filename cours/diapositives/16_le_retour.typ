#import "../theme.typ": *

#slide[Le retour][
  #columns(
    widths: (3, 2),
    [
      $ G_t = R_t + gamma R_(t+1) + gamma^2 R_(t+2) + dots.c = sum_(k=t)^T gamma^(k-t) R_k, quad gamma in [0, 1] $
      - $gamma$ proche de 0 : agent *myope*. Proche de 1 : agent *prévoyant*.
      - Il se calcule en partant de la fin : $G_T = R_T$, puis $G_t = R_t + gamma G_(t+1)$.
      #boxed(color: "green")[*Exercice.* La fourmi mange au pas 4, sa seule récompense. Avec $gamma = 0.9$, que valent $G_4$, $G_3$, $G_1$ ?]
    ],
    media("rewards_and_returns.gif", caption: [La récompense « remonte » dans le temps, atténuée par $gamma$]),
  )
]
