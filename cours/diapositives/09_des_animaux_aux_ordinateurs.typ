#import "../theme.typ": *

#slide[Des animaux aux ordinateurs][
  #set text(size: 17pt)
  #table(columns: (auto, 1fr), stroke: none, inset: 8pt, align: (right + top, left + top),
    text(fill: blue, weight: "bold")[1900–1950], [*Fondations comportementales.* Thorndike et la _loi de l'effet_ (1911) : les actions suivies d'une satisfaction sont renforcées. Pavlov, Skinner : conditionnement.],
    text(fill: blue, weight: "bold")[1950–1970], [*Décision séquentielle.* Bellman (1957) : programmation dynamique et équation de Bellman. Processus de décision markoviens (Howard, 1960).],
    text(fill: blue, weight: "bold")[1970–2000], [*Naissance de l'apprentissage par renforcement.* Sutton & Barto : différences temporelles (1988). Watkins : Q-learning (1989). TD-Gammon (Tesauro, 1992) joue au backgammon au niveau des experts.],
    text(fill: blue, weight: "bold")[2000–2012], [*Consolidation.* Gradients de politique (REINFORCE, théorème du gradient de politique), acteur-critique, approximation de fonctions.],
    text(fill: blue, weight: "bold")[2013–...], [*Apprentissage par renforcement profond.* DQN joue à Atari depuis les pixels (2013/2015). AlphaGo (2016). PPO (2017). retour humain pour les grands modèles de langage (2022). renforcement pour le raisonnement (2024–).],
  )
]
