#import "../theme.typ": *

#slide[Explorer : ε-greedy][
  $ pi(a | o) = cases(1 - epsilon + epsilon / (|cal(A)|) & "si" a = arg max_(a') #q (o, a'), epsilon / (|cal(A)|) & "sinon") $
  - Une politique toujours gloutonne ne teste jamais les actions qu'elle croit mauvaises, et ne découvre jamais qu'elles sont bonnes.
  - C'est le dilemme *exploration / exploitation*.
  - En pratique, $epsilon$ *diminue* au fil de l'apprentissage, par exemple de 1 à 0,05.
  #boxed(color: "green")[Dans AntGrid, sans exploration, la fourmi n'essaierait peut-être jamais d'*attaquer*, et n'apprendrait jamais que ça la sauve.]
]
