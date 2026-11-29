#import "../theme.typ": *

#slide[Une seule image suffit-elle ?][
  #grid(columns: (1fr, 1fr, 1fr, 1fr), gutter: 0.3cm,
    fig("stack0.png"), fig("stack1.png"), fig("stack2.png"), fig("stack3.png"))
  #v(0.2cm)
  - Sur *une* image : impossible de savoir *où va* la fourmi rouge (le cap est dans $s$, pas dans $o$).
  - L'observation n'est *pas markovienne* : le passé apporte de l'information.
  - Solution simple (DQN sur Atari) : *empiler les $k$ dernières images* → $o_t = (x_(t-3), x_(t-2), x_(t-1), x_t)$.
  - Solution générale : une politique *avec mémoire* (réseau récurrent, attention).
]
