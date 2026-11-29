#import "../theme.typ": *

#slide[Critic-only : la politique gloutonne][
  On apprend $#q _phi : cal(O) times cal(A) -> RR$ (un réseau de neurones de paramètres $phi$).
  - $#q$ n'a accès qu'à $o$ (comme l'agent), pas à $s$.
  $ pi(a | o) = cases(1 & "si" a = arg max_(a') #q (o, a'), 0 & "sinon") $
  #boxed[La politique n'est *pas représentée explicitement* : elle *émerge* d'une recherche de l'action de valeur maximale. D'où le nom _critic-only_.]
  #v(0.2cm)
  En pratique, le réseau prend $o$ et sort *un vecteur* $(#q (o, a_1), ..., #q (o, a_(|cal(A)|)))$ : un seul passage pour toutes les actions.
]
