#import "../theme.typ": *

#slide[Résultat : niveau 1][
  #grid(columns: (1.3fr, 1fr), gutter: 0.6cm,
    fig("learning_curve.png", width: 100%),
    [
      #v(0.6cm)
      - 20 000 pas d'interaction, *≈ 1 min 30 sur CPU*.
      - Agent aléatoire : < 1 nourriture / épisode.
      - DQN : *≈ 14 nourritures* / épisode de 50 pas.
      #v(0.3cm)
      #boxed(color: green)[En travaux dirigés : vous ferez la même chose, puis vous attaquerez les niveaux avec des fourmis rouges.]
    ])
]
