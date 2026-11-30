#import "../theme.typ": *

#slide[Le tableau contre le réseau][
  #columns(
    widths: (1, 1),
    [
      #media("learning_curves.png", height: "36vh")
      #boxed(color: "green")[Avec les 4 poteaux, sur 1000 épisodes : le tableau obtient environ $+0.37$, comme le hasard ; le réseau obtient *$+0.94$*, en 6 pas en moyenne, avec 3 fois moins d'itérations.]
    ],
    media("pillars_deep.gif", size: "52vh", caption: [La politique profonde entraînée, avec des poteaux]),
  )
]
