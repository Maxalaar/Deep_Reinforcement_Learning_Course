#import "../theme.typ": *

#slide[Le tableau contre le réseau][
  #columns(
    widths: (3, 2),
    [
      #media("learning_curves.png", height: "40vh")
      Avec les 4 poteaux, sur 1000 épisodes : tableau, environ $+0.35$ (comme le hasard) ; réseau, *$+0.98$* en 5 pas en moyenne, avec 3 fois moins d'itérations.
    ],
    media("pillars_deep.gif", caption: [La politique profonde entraînée, avec des poteaux]),
  )
]
