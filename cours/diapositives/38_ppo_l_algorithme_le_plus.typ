#import "../theme.typ": *

#slide[PPO, l'algorithme le plus utilisé][
  - *Proximal Policy Optimization* (Schulman et al., 2017), de la famille acteur-critique.
  - Empêche la politique de trop changer à chaque mise à jour (ratio *clippé*) → stabilité.
  - Actions *discrètes et continues*, très robuste aux hyperparamètres.
  - Utilisé en robotique, jeux (Dota 2) et pour l'*alignement* des modèles de langage.
  #v(0.4cm)
  #table(columns: (1fr, 1fr, 1fr), stroke: 0.5pt + gray, inset: 9pt,
    [], [*DQN*], [*PPO*],
    [Famille], [critic-only], [actor-critic],
    [Actions], [discrètes], [discrètes / continues],
    [Données], [off-policy (replay)], [on-policy],
    [Efficacité échantillons], [bonne], [moyenne],
  )
]
