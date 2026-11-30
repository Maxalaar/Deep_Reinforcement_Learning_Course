#import "../theme.typ": *

#slide[Trois façons d'apprendre][
  #table(
    columns: 4,
    table.header([], [Supervisé], [Non supervisé], [Par renforcement]),
    [*Données*], [exemples $(x, y)$ étiquetés], [$x$ seuls], [produites par l'agent en *agissant*],
    [*Signal*], [la bonne réponse], [aucun], [une *récompense*, souvent tardive],
    [*But*], [prédire $y$], [structurer $x$], [*maximiser la récompense cumulée*],
    [*Exemple*], [classer des images], [regrouper des clients], [jouer, piloter, dialoguer],
  )
  #boxed[Personne ne dit à l'agent *quelle* action était la bonne. Il ne reçoit qu'un *score*, et doit découvrir lui-même quelles décisions, parfois prises bien avant, ont mené à ce score.]
]
