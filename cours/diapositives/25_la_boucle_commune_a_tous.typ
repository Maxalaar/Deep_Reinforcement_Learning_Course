#import "../theme.typ": *

#slide[La boucle commune à tous les algorithmes][
  #align(center, diagram(spacing: (2.6cm, 1.5cm), node-stroke: 1.2pt, node-corner-radius: 6pt, node-inset: 12pt,
    node((0, 0), [Politique $pi_k$], fill: blue.lighten(85%), stroke: blue, name: <p>),
    node((2, 0), [Environnement], fill: green.lighten(85%), stroke: green, name: <e>),
    node((1, 1), [Algorithme d'apprentissage], fill: red.lighten(85%), stroke: red, name: <alg>),
    edge(<p>, <e>, "<|-|>", [interactions]),
    edge(<e>, <alg>, "-|>", [trajectoires]),
    edge(<alg>, <p>, "-|>", [$pi_(k+1)$]),
  ))
  #v(0.3cm)
  Deux grandes familles :
  - *Critic-only* : apprendre $#q approx q_pi$, la politique en découle (Q-learning, *DQN*).
  - *Actor-critic* : une politique paramétrée $pi_theta$ + un critique $hat(v)$ (A2C, *PPO*).
]
