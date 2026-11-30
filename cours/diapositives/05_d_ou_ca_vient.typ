#import "../theme.typ": *

#slide[D'où ça vient ?][
  #timeline(table(
    columns: 2,
    [*1900–1950*], [*Fondations comportementales.* Thorndike et la _loi de l'effet_ (1911) : les actions suivies d'une satisfaction sont renforcées. Pavlov, Skinner : le conditionnement.],
    [*1950–1970*], [*Décision séquentielle.* Bellman (1957) : la programmation dynamique. Les processus de décision markoviens (Howard, 1960).],
    [*1970–2000*], [*Naissance de l'apprentissage par renforcement.* Sutton et Barto : les différences temporelles (1988). Watkins : le Q-learning (1989). TD-Gammon (1992) joue au backgammon comme un expert.],
    [*2000–2012*], [*Consolidation.* Gradients de politique, approximation de fonctions.],
    [*2013–...*], [*Apprentissage par renforcement profond.* Le DQN joue aux jeux Atari à partir des pixels (2013, 2015). AlphaGo bat un champion de go (2016). Alignement des modèles de langage (2022). Raisonnement des modèles de langage (2024–).],
  ))
]
