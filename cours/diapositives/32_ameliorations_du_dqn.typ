#import "../theme.typ": *

#slide[Les améliorations du DQN (Rainbow, 2017)][
  - *Double DQN* : le $max$ surestime les valeurs ; on choisit $a'$ avec un réseau et on l'évalue avec l'autre.
  - *Dueling* : séparer la valeur de l'état $v(o)$ et l'avantage de chaque action.
  - *Prioritized replay* : rejouer plus souvent les transitions surprenantes.
  - *Retours sur plusieurs pas* : $r_t + gamma r_(t+1) + dots.c + gamma^n max #q$.
  - *Valeurs distributionnelles*, *réseaux bruités* pour l'exploration.
  #boxed[Toutes visent la même chose : *stabiliser* la boucle d'apprentissage.]
]
