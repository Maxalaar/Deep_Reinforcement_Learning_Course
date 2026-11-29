#import "../theme.typ": *

#slide[Trois façons d'apprendre][
  #table(columns: (auto, 1fr, 1fr, 1fr), stroke: 0.5pt + gray, inset: 10pt, align: left + horizon,
    [], [*Supervisé*], [*Non supervisé*], [*Par renforcement*],
    [Données], [$(x, y)$ étiquetées], [$x$ seuls], [générées par l'agent en *agissant*],
    [Signal], [la bonne réponse], [aucun], [une *récompense*, souvent tardive],
    [But], [prédire $y$], [structurer $x$], [*maximiser la récompense cumulée*],
    [Exemple], [classer des images], [regrouper des clients], [jouer, piloter, dialoguer],
  )
  #v(0.5cm)
  #boxed[Personne ne dit à l'agent *quelle* action était la bonne. Il ne reçoit qu'un *score*, et doit découvrir lui-même quelles décisions, parfois très en amont, ont mené à ce score.]
]
