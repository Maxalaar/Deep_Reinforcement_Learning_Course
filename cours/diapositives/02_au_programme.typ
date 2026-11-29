#import "../theme.typ": *

#slide[Au programme][
  #grid(columns: (1fr, 1fr), gutter: 1cm,
  [
    *Cours (1 h 30)*
    1. Qu'est-ce que l'apprentissage par renforcement ?
    2. Un peu d'histoire
    3. Le paradigme agent
    4. Formuler le problème : processus markovien, politique, valeurs, Bellman
    5. Apprendre : méthodes _critic-only_ et _actor-critic_
    6. Le Deep Q-Network (DQN)
  ],
  [
    *Travaux dirigés (1 h 30)*
    - Implémenter un DQN avec PyTorch
    - Sur un jeu de fourmis : *AntGrid*
    #v(0.3cm)
    #align(center, fig("level4.png", height: 7cm))
  ])
]
