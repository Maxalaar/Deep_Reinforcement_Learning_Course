#import "../theme.typ": *

#slide[Améliorations du DQN (Rainbow, 2017)][
  - *Double DQN* : $max$ surestime → choisir $a'$ avec $#q _phi$, l'évaluer avec $#q _(phi^-)$.
  - *Dueling* : séparer $v(o)$ et l'avantage $A(o, a)$ dans le réseau.
  - *Prioritized replay* : rejouer plus souvent les transitions surprenantes.
  - *Multi-step returns* : $r_t + gamma r_(t+1) + dots.c + gamma^n max #q$.
  - *Valeurs distributionnelles*, *Noisy nets* pour l'exploration.
  #v(0.3cm)
  #boxed[Toutes visent la même chose : *stabiliser* la boucle d'apprentissage.]
]
