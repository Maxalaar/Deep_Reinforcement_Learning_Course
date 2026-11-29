#import "../theme.typ": *

#page(fill: blue, footer: none)[
  #set text(fill: white)
  #align(center + horizon)[
    #text(size: 40pt, weight: "bold")[Questions ?]
    #v(0.5cm)
    #text(size: 18pt)[Références : Sutton & Barto, _Reinforcement Learning: An Introduction_ (2018) · \ Mnih et al., _Human-level control through deep RL_, Nature (2015) · \ Schulman et al., _Proximal Policy Optimization_ (2017)]
  ]
]
