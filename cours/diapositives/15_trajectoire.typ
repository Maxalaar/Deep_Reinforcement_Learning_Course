#import "../theme.typ": *

#slide[La trajectoire][
  #columns(
    widths: (3, 2),
    [
      L'agent et l'environnement interagissent pas à pas :
      + l'environnement, dans l'état $s$, fournit l'observation $o$, et l'agent tire $a tilde pi(dot | o)$ ;
      + l'environnement tire $(s', o', r) tilde p(dot | s, a)$.
      $ tau = (s_1, o_1, a_1, r_1, s_2, o_2, a_2, r_2, ..., s_T, o_T, a_T, r_T) $
      - Un *épisode* va du début à la fin de la partie.
      - $S_t, O_t, A_t, R_t$ sont des *variables aléatoires*.
    ],
    media("episode.gif", size: "52vh", caption: [Trois épisodes de la politique aléatoire]),
  )
]
