#import "../theme.typ": *

#slide[Exploration : $epsilon$-greedy][
  $ pi(a | o) = cases(1 - epsilon + epsilon / (|cal(A)|) & "si" a = arg max_(a') #q (o, a'), epsilon / (|cal(A)|) & "sinon") $
  - Si l'agent est toujours glouton, il ne teste jamais les actions qu'il *croit* mauvaises et ne découvre pas qu'elles sont bonnes.
  - *Dilemme exploration / exploitation*.
  - En pratique : $epsilon$ *décroît* au cours de l'apprentissage (par exemple $1 -> 0.05$).
  #boxed(color: green)[Dans AntGrid : sans exploration, la fourmi n'essaiera peut-être jamais *mordre*, et n'apprendra jamais que ça la sauve.]
]
