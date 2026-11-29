#import "../theme.typ": *

#slide[Qu'est-ce qu'un agent ?][
  #boxed[_« An agent is anything that can be viewed as perceiving its environment through sensors and acting upon that environment through actuators. »_ \ #h(1fr) — Russell & Norvig]
  #v(0.3cm)
  #align(center, diagram(spacing: (3.2cm, 1.4cm), node-stroke: 1.2pt, node-corner-radius: 6pt, node-inset: 14pt,
    node((0, 0), [*Agent* \ politique $pi$], fill: blue.lighten(85%), stroke: blue, name: <a>),
    node((2, 0), [*Environnement* \ dynamique $p$], fill: green.lighten(85%), stroke: green, name: <e>),
    edge(<a>, <e>, "-|>", bend: 35deg, [action $a$]),
    edge(<e>, <a>, "-|>", bend: 35deg, [observation $o$, récompense $r$]),
  ))
  - La *politique* transforme une observation en (distribution sur les) actions.
  - Objectif : *maximiser la récompense cumulée*.
]
